from typing import Any
from db.database import get_connection

WORKLOAD_ALLOWED_ROLES = {"cxo", "vp", "project_head"}


def _rows_to_dicts(rows) -> list[dict[str, Any]]:
  return [dict(row) for row in rows]


# --- Users & Auth ---


def get_user_by_username(username: str) -> dict[str, Any] | None:
  with get_connection() as conn:
    row = conn.execute(
        """
            SELECT id, username, full_name, email, role, department, is_active
            FROM users
            WHERE username = ? AND is_active = 1
            """,
        (username.strip(),),
    ).fetchone()
  return dict(row) if row else None


def list_demo_users() -> list[dict[str, Any]]:
  with get_connection() as conn:
    rows = conn.execute("""
            SELECT id, username, full_name, role, department
            FROM users
            WHERE is_active = 1
            ORDER BY id ASC
            """).fetchall()
  return _rows_to_dicts(rows)


# --- Projects & Compliance (NCs) ---


def list_projects(department: str | None = None) -> list[dict[str, Any]]:
  with get_connection() as conn:
    if department:
      rows = conn.execute(
          """
                SELECT p.*, u.full_name AS lead_name
                FROM projects p
                LEFT JOIN users u ON p.lead_user_id = u.id
                WHERE LOWER(p.department) = LOWER(?)
                ORDER BY p.project_code ASC
                """,
          (department.strip(),),
      ).fetchall()
    else:
      rows = conn.execute("""
                SELECT p.*, u.full_name AS lead_name
                FROM projects p
                LEFT JOIN users u ON p.lead_user_id = u.id
                ORDER BY p.project_code ASC
                """).fetchall()
  return _rows_to_dicts(rows)


def get_project_by_code(project_code: str) -> dict[str, Any] | None:
  with get_connection() as conn:
    row = conn.execute(
        """
            SELECT p.*, u.full_name AS lead_name
            FROM projects p
            LEFT JOIN users u ON p.lead_user_id = u.id
            WHERE UPPER(p.project_code) = UPPER(?)
            """,
        (project_code.strip(),),
    ).fetchone()
  return dict(row) if row else None


def update_project_nc(
    project_code: str,
    iso27001_status: str,
    open_nc_count: int,
    nc_summary: str,
) -> bool:
  with get_connection() as conn:
    cur = conn.execute(
        """
            UPDATE projects
            SET iso27001_status = ?,
                open_nc_count = ?,
                nc_summary = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE UPPER(project_code) = UPPER(?)
            """,
        (iso27001_status, open_nc_count, nc_summary, project_code.strip()),
    )
    return cur.rowcount > 0


# --- Role-Gated Workloads ---


def get_employee_workloads(requester_role: str) -> list[dict[str, Any]]:
  if requester_role not in WORKLOAD_ALLOWED_ROLES:
    raise PermissionError(
        f"Role '{requester_role}' is not authorized to view employee workloads."
    )
  with get_connection() as conn:
    rows = conn.execute("""
            SELECT
                w.id,
                w.user_id,
                u.full_name,
                u.role,
                u.department,
                w.active_tasks_count,
                w.utilization_pct,
                w.current_focus,
                w.updated_at
            FROM workloads w
            JOIN users u ON w.user_id = u.id
            ORDER BY w.utilization_pct DESC, u.full_name ASC
            """).fetchall()
  return _rows_to_dicts(rows)


# --- Human Support Contacts ---


def find_support_contacts(requirement_query: str) -> list[dict[str, Any]]:
  terms = [t.strip().lower() for t in requirement_query.split() if len(t.strip()) > 2]
  with get_connection() as conn:
    rows = conn.execute(
        "SELECT * FROM support_contacts ORDER BY id ASC"
    ).fetchall()

  contacts = _rows_to_dicts(rows)
  if not terms:
    return contacts

  scored: list[tuple[int, dict[str, Any]]] = []
  for c in contacts:
    haystack = " ".join([
        c.get("requirement_category", ""),
        c.get("requirement_keywords", ""),
        c.get("department", ""),
        c.get("escalation_notes", ""),
    ]).lower()
    score = sum(1 for term in terms if term in haystack)
    if score > 0:
      scored.append((score, c))

  scored.sort(key=lambda item: item[0], reverse=True)
  return [item[1] for item in scored] if scored else contacts


# --- Tickets, Email Drafts & Document Uploads ---


def create_ticket_or_draft(
    created_by_user_id: int,
    card_type: str,
    title: str,
    issue_or_request: str,
    troubleshooting_steps: str | None = None,
    email_subject: str | None = None,
    email_body: str | None = None,
    status: str = "Open",
) -> int:
  with get_connection() as conn:
    cur = conn.execute(
        """
            INSERT INTO tickets_and_drafts (
                created_by_user_id, card_type, title, issue_or_request,
                troubleshooting_steps, email_subject, email_body, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
        (
            created_by_user_id,
            card_type,
            title,
            issue_or_request,
            troubleshooting_steps,
            email_subject,
            email_body,
            status,
        ),
    )
    return int(cur.lastrowid)


def list_recent_tickets_and_drafts(
    user_id: int | None = None, limit: int = 20
) -> list[dict[str, Any]]:
  with get_connection() as conn:
    if user_id is not None:
      rows = conn.execute(
          """
                SELECT t.*, u.full_name AS created_by_name
                FROM tickets_and_drafts t
                JOIN users u ON t.created_by_user_id = u.id
                WHERE t.created_by_user_id = ?
                ORDER BY t.id DESC
                LIMIT ?
                """,
          (user_id, limit),
      ).fetchall()
    else:
      rows = conn.execute(
          """
                SELECT t.*, u.full_name AS created_by_name
                FROM tickets_and_drafts t
                JOIN users u ON t.created_by_user_id = u.id
                ORDER BY t.id DESC
                LIMIT ?
                """,
          (limit,),
      ).fetchall()
  return _rows_to_dicts(rows)


def log_document_upload(
    uploaded_by_user_id: int,
    doc_scope: str,
    title: str,
    file_name: str,
    version_tag: str | None = None,
    chunks_indexed: int = 0,
) -> int:
  with get_connection() as conn:
    cur = conn.execute(
        """
            INSERT INTO document_uploads (
                uploaded_by_user_id, doc_scope, title, file_name, version_tag, chunks_indexed
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
        (
            uploaded_by_user_id,
            doc_scope,
            title,
            file_name,
            version_tag,
            chunks_indexed,
        ),
    )
    return int(cur.lastrowid)


# --- Agent Session Memory ---


def get_recent_memory(session_id: str, limit: int = 10) -> list[dict[str, Any]]:
  with get_connection() as conn:
    rows = conn.execute(
        """
            SELECT id, session_id, user_id, card_key, agent_name, sender, message, created_at
            FROM conversation_memory
            WHERE session_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
        (session_id, limit),
    ).fetchall()
  return list(reversed(_rows_to_dicts(rows)))


def append_memory(
    session_id: str,
    user_id: int | None,
    card_key: str | None,
    agent_name: str | None,
    sender: str,
    message: str,
) -> int:
  with get_connection() as conn:
    cur = conn.execute(
        """
            INSERT INTO conversation_memory (
                session_id, user_id, card_key, agent_name, sender, message
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
        (session_id, user_id, card_key, agent_name, sender, message),
    )
    return int(cur.lastrowid)
