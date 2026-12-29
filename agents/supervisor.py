from typing import Any
from agents.llm_client import generate_with_fallback
from agents.tools import (
    search_policy_records,
    tool_create_tech_support_draft,
    tool_get_compliance_context,
    tool_get_human_support,
    tool_get_workloads,
)
from agents.specialists import (
    run_compliance_specialist,
    run_human_support_specialist,
    run_policy_specialist,
    run_tech_support_specialist,
)
from ui.cards_config import is_card_allowed
from ui.cards_config import is_card_allowed
from db.queries import append_memory, get_recent_memory


def _run_policy_agent(
    query: str, api_keys: dict[str, str | None] | None
) -> dict[str, Any]:
  matches = search_policy_records(query)
  if not matches:
    return {
        "agent": "policy_agent",
        "response": (
            "I could not find grounded policy excerpts in the indexed knowledge"
            " base (`data/vectorstore/metadata.pkl`) for that query. Please"
            " verify the policy document is uploaded and indexed or consult HR/Policy"
            " ownership."
        ),
    }

  context_block = "\n\n".join(
    f"[Source: {m['source']}]\n{m['text']}" for m in matches
)
  system_prompt = (
      "You are the Policy Guidance Agent. Answer strictly using the provided"
      " policy excerpts. Cite sources inline. If the excerpts do not contain"
      " the answer, state that clearly without inventing policy rules."
  )
  user_prompt = f"Context:\n{context_block}\n\nQuestion: {query}"
  answer, provider = generate_with_fallback(
      system_prompt, user_prompt, api_keys
  )
  return {
      "agent": "policy_agent",
      "provider": provider,
      "response": f"{answer}\n\n*Provider used: `{provider}`*",
  }


def _run_compliance_agent(
    query: str,
    user: dict[str, Any],
    api_keys: dict[str, str | None] | None,
) -> dict[str, Any]:
  projects = tool_get_compliance_context()
  workload_section = ""
  if user["role"] in {"cxo", "vp", "project_head"} and "workload" in query.lower():
    workloads = tool_get_workloads(user["role"])
    workload_section = f"\nAuthorized Workloads:\n{workloads}"

  system_prompt = (
      "You are the Compliance & Operations Agent. Summarize ISO 27001 status,"
      " open non-conformities (NCs), and actionable next steps clearly based"
      " on the provided database records."
  )
  user_prompt = (
      f"Projects & ISO 27001 Data:\n{projects}{workload_section}\n\n"
      f"User ({user['role']}) Request: {query}"
  )
  try:
    answer, provider = generate_with_fallback(
        system_prompt, user_prompt, api_keys
    )
    return {
        "agent": "compliance_agent",
        "provider": provider,
        "response": f"{answer}\n\n*Provider used: `{provider}`*",
    }
  except Exception:
    lines = ["**Project Compliance Summary (SQL Data):**"]
    for p in projects:
      lines.append(
          f"- **{p['project_code']} — {p['name']}**: ISO 27001 ="
          f" `{p['iso27001_status']}`, Open NCs = `{p['open_nc_count']}`."
          f" {p.get('nc_summary') or ''}"
      )
    return {"agent": "compliance_agent", "response": "\n".join(lines)}


def _run_tech_support_agent(
    issue: str,
    user: dict[str, Any],
    api_keys: dict[str, str | None] | None,
) -> dict[str, Any]:
  default_steps = (
      "1. Check network/VPN connectivity, DNS resolution, and device clock"
      " sync.\n"
      "2. Clear browser cache/cookies or test in an incognito/private"
      " window.\n"
      "3. Capture exact error messages, affected URL/app, and timestamp."
  )
  default_subject = f"Tech Support Request: {issue[:65]}"
  default_body = (
      "Hello Support Team,\n\n"
      f"Summary of Issue:\n{issue}\n\n"
      "Troubleshooting Steps Completed:\n"
      "- Verified network/VPN status and system clock\n"
      "- Cleared cache/cookies or tested in a private window\n"
      "- Recorded error details and timestamp\n\n"
      f"Submitted by: {user['full_name']} ({user['department']})\n"
      "Please advise on next steps."
  )

  steps = default_steps
  email_subject = default_subject
  email_body = default_body

  try:
    system_prompt = (
        "You are a Tech Support Action Agent. Provide clear, numbered"
        " troubleshooting steps and a structured email template. Never"
        " include personal contact lists or staff directories."
    )
    user_prompt = (
        f"Requester: {user['full_name']} ({user['department']})\n"
        f"Issue: {issue}\n"
        "Return two clear sections: TROUBLESHOOTING_STEPS and EMAIL_TEMPLATE."
    )
    llm_out, _ = generate_with_fallback(system_prompt, user_prompt, api_keys)
    if llm_out:
      steps = llm_out
  except Exception:
    pass

  tool_create_tech_support_draft(
      user=user,
      issue_summary=issue,
      troubleshooting_steps=steps,
      email_subject=email_subject,
      email_body=email_body,
  )
  return {
      "agent": "action_agent",
      "troubleshooting_steps": steps,
      "email_subject": email_subject,
      "email_body": email_body,
      "response": steps,
  }


def run_supervisor(
    card_key: str,
    prompt: str,
    user: dict[str, Any],
    session_id: str = "default_session",
    api_keys: dict[str, str | None] | None = None,
) -> dict[str, Any]:
  if not is_card_allowed(user["role"], card_key):
    return {
        "agent": "supervisor",
        "response": (
            f"Access denied for role `{user['role']}` on module `{card_key}`."
        ),
    }

  append_memory(
      session_id=session_id,
      user_id=user["id"],
      card_key=card_key,
      agent_name="supervisor",
      sender="user",
      message=prompt,
  )
  _ = get_recent_memory(session_id=session_id, limit=6)

  if card_key == "policy_guidance":
    result = _run_policy_agent(prompt, api_keys)
  elif card_key == "project_compliance":
    result = _run_compliance_agent(prompt, user, api_keys)
  elif card_key == "tech_support":
    result = _run_tech_support_agent(prompt, user, api_keys)
  elif card_key == "human_support":
    contacts = tool_get_human_support(prompt)
    formatted = "\n".join(
        f"- **{c['person_name']}** ({c['role_title']}, {c['department']}) —"
        f" {c['requirement_category']} via `{c['contact_channel']}`"
        for c in contacts
    )
    result = {
        "agent": "action_agent",
        "response": f"**Recommended Contacts to Approach:**\n{formatted}",
    }
  else:
    result = {
        "agent": "supervisor",
        "response": (
            f"Routed `{card_key}` request. Use the dedicated module controls"
            " for data/document actions."
        ),
    }

  append_memory(
      session_id=session_id,
      user_id=user["id"],
      card_key=card_key,
      agent_name=result.get("agent", "supervisor"),
      sender="assistant",
      message=result.get("response", ""),
  )
  return result
