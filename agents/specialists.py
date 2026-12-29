from typing import Any
from agents.llm_client import generate_with_fallback
from agents.tools import (
    search_policy_records,
    tool_create_tech_support_draft,
    tool_get_compliance_context,
    tool_get_human_support,
    tool_get_workloads,
)


def run_policy_specialist(
    query: str, api_keys: dict[str, str | None] | None
) -> dict[str, Any]:
  matches = search_policy_records(query)
  if not matches:
    return {
        "agent": "policy_agent",
        "response": (
            "No matching policy excerpts were found in"
            " `data/vectorstore/metadata.pkl` for that query. Upload or"
            " index the relevant policy document first, or check with the"
            " policy owner."
        ),
    }

  context_block = "\n\n".join(
    f"[Source: {m['source']}]\n{m['text']}" for m in matches
)
  system_prompt = (
      "You are the Policy Guidance Specialist. Answer strictly using the"
      " provided policy excerpts and cite sources inline. Do not invent"
      " policies outside the excerpts."
  )
  user_prompt = f"Policy Excerpts:\n{context_block}\n\nQuestion: {query}"
  answer, provider = generate_with_fallback(
      system_prompt, user_prompt, api_keys
  )
  return {
      "agent": "policy_agent",
      "provider": provider,
      "response": f"{answer}\n\n*Provider used: `{provider}`*",
  }


def run_compliance_specialist(
    query: str,
    user: dict[str, Any],
    api_keys: dict[str, str | None] | None,
) -> dict[str, Any]:
  projects = tool_get_compliance_context()
  workload_block = ""
  if (
      user.get("role") in {"cxo", "vp", "project_head"}
      and "workload" in query.lower()
  ):
    workloads = tool_get_workloads(user["role"])
    workload_block = f"\nAuthorized Workloads:\n{workloads}"

  system_prompt = (
      "You are the Compliance & Operations Specialist. Summarize ISO 27001"
      " status, open non-conformities (NCs), and required actions clearly"
      " using the provided records."
  )
  user_prompt = (
      f"Projects & ISO 27001 Records:\n{projects}{workload_block}\n\n"
      f"User ({user.get('role')}) Query: {query}"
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


def run_tech_support_specialist(
    issue: str,
    user: dict[str, Any],
    api_keys: dict[str, str | None] | None,
) -> dict[str, Any]:
  steps = (
      "1. Verify network connectivity, VPN/SSO state, DNS, and device system"
      " clock.\n"
      "2. Clear browser cookies/cache for the portal or test in an"
      " incognito/private window.\n"
      "3. Capture exact error messages, affected URL/app, and timestamp."
  )
  email_subject = f"Tech Support Request: {issue[:65]}"
  email_body = (
      "Hello Support Team,\n\n"
      f"Issue Summary:\n{issue}\n\n"
      "Troubleshooting Steps Completed:\n"
      "- Verified network/VPN/SSO status and system clock\n"
      "- Cleared cache/cookies or tested in an incognito window\n"
      "- Recorded error details and timestamp\n\n"
      f"Requester: {user.get('full_name')} ({user.get('department')})\n"
      "Please advise on next steps."
  )

  try:
    system_prompt = (
        "You are a Tech Support Specialist. Provide concise, numbered"
        " troubleshooting steps and a clean email template. Never output"
        " personal contact lists or staff directories."
    )
    user_prompt = (
        f"Requester: {user.get('full_name')} ({user.get('department')})\n"
        f"Issue: {issue}"
    )
    llm_steps, _ = generate_with_fallback(system_prompt, user_prompt, api_keys)
    if llm_steps:
      steps = llm_steps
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


def run_human_support_specialist(requirement: str) -> dict[str, Any]:
  contacts = tool_get_human_support(requirement)
  formatted = "\n".join(
      f"- **{c['person_name']}** ({c['role_title']}, {c['department']}) —"
      f" {c['requirement_category']} via `{c['contact_channel']}`"
      for c in contacts
  )
  return {
      "agent": "action_agent",
      "response": f"**Recommended Contacts to Approach:**\n{formatted}",
  }
