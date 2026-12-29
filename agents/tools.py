from pathlib import Path
import pickle
from typing import Any
from db.queries import (
    create_ticket_or_draft,
    find_support_contacts,
    get_employee_workloads,
    list_projects,
    log_document_upload,
)

ROOT_DIR = Path(__file__).resolve().parent.parent
VECTORSTORE_DIR = ROOT_DIR / "data" / "vectorstore"
FAISS_INDEX_PATH = VECTORSTORE_DIR / "index.faiss"
METADATA_PATH = VECTORSTORE_DIR / "metadata.pkl"


def load_policy_metadata() -> list[dict[str, Any]]:
  if not METADATA_PATH.exists():
    return []
  with open(METADATA_PATH, "rb") as f:
    data = pickle.load(f)
  if isinstance(data, list):
    return data
  if isinstance(data, dict) and "items" in data:
    return data["items"]
  return []


def search_policy_records(query: str, top_k: int = 4) -> list[dict[str, Any]]:
  """Searches metadata.pkl/FAISS cleanly; returns empty list if artifacts aren't built yet."""
  items = load_policy_metadata()
  if not items:
    return []

  terms = [t.strip().lower() for t in query.split() if len(t.strip()) > 2]
  scored: list[tuple[int, dict[str, Any]]] = []
  for item in items:
    text = str(
        item.get("text")
        or item.get("content")
        or item.get("chunk")
        or item
    )
    source = str(
        item.get("source")
        or item.get("file_name")
        or item.get("title")
        or "Policy Document"
    )
    score = sum(1 for term in terms if term in text.lower())
    if score > 0:
      scored.append((score, {"source": source, "text": text, "score": score}))

  scored.sort(key=lambda x: x[0], reverse=True)
  return [entry[1] for entry in scored[:top_k]]


def tool_get_compliance_context() -> list[dict[str, Any]]:
  return list_projects()


def tool_get_human_support(requirement: str) -> list[dict[str, Any]]:
  return find_support_contacts(requirement)


def tool_create_tech_support_draft(
    user: dict[str, Any],
    issue_summary: str,
    troubleshooting_steps: str,
    email_subject: str,
    email_body: str,
) -> int:
  return create_ticket_or_draft(
      created_by_user_id=user["id"],
      card_type="tech_support",
      title=email_subject,
      issue_or_request=issue_summary,
      troubleshooting_steps=troubleshooting_steps,
      email_subject=email_subject,
      email_body=email_body,
      status="Draft Ready",
  )


def tool_get_workloads(requester_role: str) -> list[dict[str, Any]]:
  return get_employee_workloads(requester_role)


def tool_log_doc_ingestion(
    user_id: int,
    doc_scope: str,
    title: str,
    file_name: str,
    version_tag: str | None = None,
    chunks_indexed: int = 0,
) -> int:
  return log_document_upload(
      uploaded_by_user_id=user_id,
      doc_scope=doc_scope,
      title=title,
      file_name=file_name,
      version_tag=version_tag,
      chunks_indexed=chunks_indexed,
  )
