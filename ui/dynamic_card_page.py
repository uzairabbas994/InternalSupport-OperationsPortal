from typing import Any, Callable
from config.cards_rbac import CardSpec, get_cards_for_role, is_card_allowed
from db.queries import (
    create_ticket_or_draft,
    find_support_contacts,
    get_employee_workloads,
    list_projects,
    list_recent_tickets_and_drafts,
    log_document_upload,
)
import streamlit as st


def render_role_cards_grid(
    role: str, on_select_card: Callable[[str], None]
) -> None:
  cards = get_cards_for_role(role)
  st.subheader("Available Modules")
  st.caption(f"Showing cards permitted for role: `{role}`")

  if not cards:
    st.info("No cards are assigned to this role.")
    return

  cols_per_row = 3
  for start in range(0, len(cards), cols_per_row):
    row_cards = cards[start : start + cols_per_row]
    cols = st.columns(cols_per_row)
    for idx, card in enumerate(row_cards):
      with cols[idx]:
        with st.container(border=True):
          st.caption(card.badge)
          st.markdown(f"### {card.title}")
          st.write(card.subtitle)
          if st.button(
              f"Open {card.title}",
              key=f"open_card_{card.key}",
              use_container_width=True,
          ):
            on_select_card(card.key)


def render_dynamic_card_page(
    card: CardSpec,
    user: dict[str, Any],
    on_back: Callable[[], None],
    run_agent_fn: Callable[[str, str, dict[str, Any]], dict[str, Any]]
    | None = None,
) -> None:
  role = user["role"]
  if not is_card_allowed(role, card.key):
    st.error("Access Denied: Your role is not permitted to open this module.")
    if st.button("Back to Dashboard", key="denied_back_btn"):
      on_back()
    return

  top_left, top_right = st.columns([6, 1])
  with top_left:
    st.caption(f"Module: `{card.key}` • Agent: `{card.agent_target}`")
    st.title(card.title)
  with top_right:
    if st.button("← Back", key="card_back_btn", use_container_width=True):
      on_back()

  st.divider()

  if card.key == "tech_support":
    _render_tech_support_card(user, run_agent_fn)
  elif card.key == "human_support":
    _render_human_support_card(user)
  elif card.key == "project_compliance":
    _render_compliance_card(user, run_agent_fn)
  elif card.key == "upload_policy_docs":
    _render_doc_upload_card(
        user,
        doc_scope="policy",
        heading="Upload Updated Policy Documents",
    )
  elif card.key == "upload_support_docs":
    _render_doc_upload_card(
        user,
        doc_scope="support",
        heading="Upload Support Documents",
    )
  elif card.key == "employee_workload":
    _render_workload_card(role)
  else:
    _render_policy_or_general_card(card, user, run_agent_fn)


def _render_tech_support_card(
    user: dict[str, Any],
    run_agent_fn: Callable[[str, str, dict[str, Any]], dict[str, Any]]
    | None = None,
) -> None:
  st.info(
      "Provides troubleshooting steps and a ready-to-send email format—no"
      " individual staff contacts are listed here."
  )
  issue = st.text_area(
      "Describe your technical issue",
      placeholder=(
          "Example: VPN disconnects after 10 minutes or SSO login loops..."
      ),
  )

  if st.button(
      "Generate Troubleshooting Steps & Email Format",
      key="gen_tech_support_btn",
  ):
    if not issue.strip():
      st.warning("Please enter a technical issue first.")
      return

    if run_agent_fn:
      result = run_agent_fn("tech_support", issue.strip(), user)
      steps = result.get(
          "troubleshooting_steps",
          (
              "1. Check network/VPN/SSO status and clear browser session data.\n"
              "2. Reproduce the issue once and note exact timestamps/error"
              " messages.\n"
              "3. Send the structured email draft below to the support queue."
          ),
      )
      email_subject = result.get(
          "email_subject", f"Tech Support Request: {issue.strip()[:60]}"
      )
      email_body = result.get(
          "email_body",
          (
              "Hello Support Team,\n\n"
              f"Issue Summary:\n{issue.strip()}\n\n"
              "Troubleshooting Steps Completed:\n"
              "- Checked connectivity / cleared cache / noted error details\n\n"
              "Requested Assistance:\n"
              "- Please investigate and advise next steps.\n\n"
              f"Submitted by: {user['full_name']} ({user['department']})"
          ),
      )
    else:
      steps = (
          "1. Verify network connectivity, DNS/VPN state, and system clock.\n"
          "2. Clear cached session/cookies or retry in an incognito window.\n"
          "3. Capture exact error messages and timestamps before escalating."
      )
      email_subject = f"Tech Support Request: {issue.strip()[:60]}"
      email_body = (
          "Hello Support Team,\n\n"
          f"Issue:\n{issue.strip()}\n\n"
          "Steps Already Tried:\n"
          "- Verified connection and cleared session cache\n"
          "- Captured error details\n\n"
          f"Requester: {user['full_name']} ({user['department']})"
      )

    create_ticket_or_draft(
        created_by_user_id=user["id"],
        card_type="tech_support",
        title=email_subject,
        issue_or_request=issue.strip(),
        troubleshooting_steps=steps,
        email_subject=email_subject,
        email_body=email_body,
    )

    st.subheader("Troubleshooting Steps")
    st.markdown(steps)

    st.subheader("Email Format")
    st.text_input("Subject", value=email_subject, key="tech_email_subj")
    st.text_area(
        "Email Body", value=email_body, height=200, key="tech_email_body"
    )


def _render_human_support_card(user: dict[str, Any]) -> None:
  requirement = st.text_input(
      "What do you need human support or escalation for?",
      placeholder=(
          "Example: ISO 27001 NC sign-off, leave policy exception, cross-team"
          " escalation..."
      ),
  )
  contacts = find_support_contacts(requirement)
  st.subheader("Who to Approach")
  for c in contacts:
    with st.container(border=True):
      st.markdown(f"**{c['person_name']}** — {c['role_title']} (`{c['department']}`)")
      st.write(f"**Requirement Area:** {c['requirement_category']}")
      st.write(f"**Channel:** {c['contact_channel']}")
      if c.get("escalation_notes"):
        st.caption(c["escalation_notes"])


def _render_compliance_card(
    user: dict[str, Any],
    run_agent_fn: Callable[[str, str, dict[str, Any]], dict[str, Any]]
    | None = None,
) -> None:
  projects = list_projects()
  st.subheader("Projects & ISO 27001 / NC Status")
  if projects:
    st.dataframe(projects, use_container_width=True)
  else:
    st.info("No projects found in the database.")

  question = st.text_input(
      "Ask about project compliance or non-conformities (NCs)",
      placeholder="Example: Which projects have open NCs or need action?",
  )
  if st.button("Analyze Compliance", key="run_compliance_btn") and question.strip():
    if run_agent_fn:
      res = run_agent_fn("project_compliance", question.strip(), user)
      st.markdown(res.get("response", "Compliance check completed."))
    else:
      st.info(
          "Connect `compliance_agent` via `run_agent_fn` to generate AI"
          " compliance summaries."
      )


def _render_doc_upload_card(
    user: dict[str, Any], doc_scope: str, heading: str
) -> None:
  st.subheader(heading)
  title = st.text_input("Document Title", key=f"doc_title_{doc_scope}")
  version_tag = st.text_input(
      "Version / Effective Date",
      placeholder="e.g., v2.1 - Dec 2026",
      key=f"doc_ver_{doc_scope}",
  )
  uploaded_file = st.file_uploader(
      "Select Document",
      type=["pdf", "txt", "md", "docx"],
      key=f"doc_file_{doc_scope}",
  )

  if st.button(f"Record {doc_scope.title()} Document", key=f"save_doc_{doc_scope}"):
    if not title.strip() or uploaded_file is None:
      st.warning("Please provide a document title and choose a file.")
      return
    upload_id = log_document_upload(
        uploaded_by_user_id=user["id"],
        doc_scope=doc_scope,
        title=title.strip(),
        file_name=uploaded_file.name,
        version_tag=version_tag.strip() or None,
        chunks_indexed=0,
    )
    st.success(
        f"Logged {doc_scope} upload #{upload_id} (`{uploaded_file.name}`). Hook"
        " your FAISS chunking/indexing tool here next."
    )


def _render_workload_card(role: str) -> None:
  st.subheader("Employee Workload Overview")
  try:
    rows = get_employee_workloads(role)
    if rows:
      st.dataframe(rows, use_container_width=True)
    else:
      st.info("No workload records available.")
  except PermissionError as exc:
    st.error(str(exc))


def _render_policy_or_general_card(
    card: CardSpec,
    user: dict[str, Any],
    run_agent_fn: Callable[[str, str, dict[str, Any]], dict[str, Any]]
    | None = None,
) -> None:
  prompt = st.text_area(
      f"Ask {card.title}",
      placeholder=(
          "Ask a question grounded in company policies or SOP documents..."
      ),
  )
  if st.button("Submit Query", key=f"submit_{card.key}") and prompt.strip():
    if run_agent_fn:
      res = run_agent_fn(card.key, prompt.strip(), user)
      st.markdown(res.get("response", "No response returned."))
    else:
      st.info(
          f"Ready to route `{card.key}` to `{card.agent_target}` once"
          " `agents/supervisor.py` is wired."
      )

  if card.key == "tech_support":
    recent = list_recent_tickets_and_drafts(user_id=user["id"], limit=5)
    if recent:
      with st.expander("Recent Drafts"):
        st.dataframe(recent, use_container_width=True)
