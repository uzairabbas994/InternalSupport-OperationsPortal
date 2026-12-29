from contextlib import contextmanager
from pathlib import Path
import sqlite3

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = ROOT_DIR / "data" / "portal.db"


def get_db_path(db_path: str | Path | None = None) -> Path:
  path = Path(db_path) if db_path else DEFAULT_DB_PATH
  path.parent.mkdir(parents=True, exist_ok=True)
  return path


@contextmanager
def get_connection(db_path: str | Path | None = None):
  conn = sqlite3.connect(str(get_db_path(db_path)), check_same_thread=False)
  conn.row_factory = sqlite3.Row
  conn.execute("PRAGMA foreign_keys = ON;")
  try:
    yield conn
    conn.commit()
  except Exception:
    conn.rollback()
    raise
  finally:
    conn.close()


SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    role TEXT NOT NULL CHECK (role IN (
        'cxo', 'vp', 'project_head',
        'tech', 'hr', 'admin', 'it', 'non_tech'
    )),
    department TEXT NOT NULL,
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_code TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    lead_user_id INTEGER,
    department TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Active',
    iso27001_status TEXT NOT NULL DEFAULT 'In Review',
    open_nc_count INTEGER NOT NULL DEFAULT 0,
    nc_summary TEXT,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (lead_user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS workloads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL UNIQUE,
    active_tasks_count INTEGER NOT NULL DEFAULT 0,
    utilization_pct INTEGER NOT NULL DEFAULT 0,
    current_focus TEXT,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS support_contacts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    requirement_category TEXT NOT NULL,
    requirement_keywords TEXT NOT NULL,
    person_name TEXT NOT NULL,
    role_title TEXT NOT NULL,
    department TEXT NOT NULL,
    contact_channel TEXT NOT NULL,
    escalation_notes TEXT
);

CREATE TABLE IF NOT EXISTS tickets_and_drafts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_by_user_id INTEGER NOT NULL,
    card_type TEXT NOT NULL CHECK (card_type IN (
        'tech_support', 'human_support', 'compliance_nc', 'policy_update', 'support_doc_upload'
    )),
    title TEXT NOT NULL,
    issue_or_request TEXT NOT NULL,
    troubleshooting_steps TEXT,
    email_subject TEXT,
    email_body TEXT,
    status TEXT NOT NULL DEFAULT 'Open',
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by_user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS document_uploads (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    uploaded_by_user_id INTEGER NOT NULL,
    doc_scope TEXT NOT NULL CHECK (doc_scope IN ('policy', 'support')),
    title TEXT NOT NULL,
    file_name TEXT NOT NULL,
    version_tag TEXT,
    chunks_indexed INTEGER NOT NULL DEFAULT 0,
    uploaded_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (uploaded_by_user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS conversation_memory (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    user_id INTEGER,
    card_key TEXT,
    agent_name TEXT,
    sender TEXT NOT NULL CHECK (sender IN ('user', 'assistant', 'system')),
    message TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_projects_dept ON projects(department);
CREATE INDEX IF NOT EXISTS idx_tickets_user ON tickets_and_drafts(created_by_user_id);
CREATE INDEX IF NOT EXISTS idx_memory_session ON conversation_memory(session_id, id);
"""


def init_db(db_path: str | Path | None = None) -> None:
  with get_connection(db_path) as conn:
    conn.executescript(SCHEMA_SQL)
