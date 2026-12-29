from pathlib import Path
from db.database import get_connection, init_db


def seed_data(db_path: str | Path | None = None) -> None:
  init_db(db_path)

  with get_connection(db_path) as conn:
    users_seed = [
        (
            "cxo_demo",
            "Tariq Mahmood",
            "tariq.mahmood@portal.local",
            "cxo",
            "Executive",
        ),
        (
            "vp_demo",
            "Sadia Kamran",
            "sadia.kamran@portal.local",
            "vp",
            "Operations",
        ),
        (
            "proj_head_demo",
            "Bilal Siddiqui",
            "bilal.siddiqui@portal.local",
            "project_head",
            "Delivery",
        ),
        (
            "tech_demo",
            "Usman Farooq",
            "usman.farooq@portal.local",
            "tech",
            "Engineering",
        ),
        (
            "hr_demo",
            "Hina Raza",
            "hina.raza@portal.local",
            "hr",
            "Human Resources",
        ),
        (
            "admin_demo",
            "Kamran Gill",
            "kamran.gill@portal.local",
            "admin",
            "Administration",
        ),
        (
            "it_demo",
            "Zainab Tariq",
            "zainab.tariq@portal.local",
            "it",
            "IT Operations",
        ),
        (
            "nontech_demo",
            "Ayesha Siddiqi",
            "ayesha.siddiqi@portal.local",
            "non_tech",
            "Commercial",
        ),
    ]

    conn.executemany(
        """
            INSERT OR IGNORE INTO users (username, full_name, email, role, department)
            VALUES (?, ?, ?, ?, ?)
            """,
        users_seed,
    )

    user_rows = conn.execute("SELECT id, username FROM users").fetchall()
    user_map = {row["username"]: row["id"] for row in user_rows}

    projects_seed = [
        (
            "PRJ-101",
            "Core Banking Gateway Hardening",
            user_map.get("proj_head_demo"),
            "Engineering",
            "Active",
            "Minor NC Open",
            2,
            "NC-01: Access review log retention needs 90-day archive; NC-02: TLS cipher policy update pending.",
        ),
        (
            "PRJ-102",
            "Enterprise Knowledge & Compliance Portal",
            user_map.get("proj_head_demo"),
            "IT Operations",
            "Active",
            "Compliant",
            0,
            "No open non-conformities.",
        ),
        (
            "PRJ-103",
            "Vendor Onboarding & Data Privacy Workflow",
            user_map.get("vp_demo"),
            "Operations",
            "In Progress",
            "Action Required",
            1,
            "NC-03: Third-party DPA sign-off missing for one regional supplier.",
        ),
    ]

    conn.executemany(
        """
            INSERT OR IGNORE INTO projects
                (project_code, name, lead_user_id, department, status, iso27001_status, open_nc_count, nc_summary)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
        projects_seed,
    )

    workloads_seed = [
        (
            user_map.get("tech_demo"),
            5,
            80,
            "API gateway patches & ISO 27001 technical controls",
        ),
        (
            user_map.get("it_demo"),
            6,
            85,
            "SSO/VPN support queue & endpoint policy rollout",
        ),
        (
            user_map.get("hr_demo"),
            3,
            60,
            "Employee handbook updates & onboarding audits",
        ),
        (
            user_map.get("admin_demo"),
            4,
            70,
            "Facility access approvals & compliance documentation",
        ),
        (
            user_map.get("nontech_demo"),
            3,
            55,
            "Commercial proposals & client coordination",
        ),
    ]

    for uid, tasks, util, focus in workloads_seed:
      if uid is not None:
        conn.execute(
            """
                    INSERT OR IGNORE INTO workloads
                        (user_id, active_tasks_count, utilization_pct, current_focus)
                    VALUES (?, ?, ?, ?)
                    """,
            (uid, tasks, util, focus),
        )

    existing_contacts = conn.execute(
        "SELECT COUNT(*) AS cnt FROM support_contacts"
    ).fetchone()["cnt"]
    if existing_contacts == 0:
      contacts_seed = [
          (
              "HR & Leave / Onboarding Policy",
              "leave, hr, policy, onboarding, attendance, benefits",
              "Hina Raza",
              "HR Lead",
              "Human Resources",
              "#hr-support / hina.raza@portal.local",
              "Approach for HR policy exceptions, leave rules, and onboarding queries.",
          ),
          (
              "ISO 27001 & Compliance Escalations",
              "iso, 27001, compliance, nc, audit, security policy, governance",
              "Bilal Siddiqui",
              "Project & Compliance Lead",
              "Delivery",
              "#iso-compliance / bilal.siddiqui@portal.local",
              "Approach for project non-conformities (NCs), audit evidence, and compliance sign-offs.",
          ),
          (
              "Executive & Cross-Dept Escalations",
              "escalation, approval, budget, leadership, priority, cross-team",
              "Sadia Kamran",
              "VP Operations",
              "Operations",
              "#ops-escalations / sadia.kamran@portal.local",
              "Approach for cross-departmental blockers or executive-level approvals.",
          ),
          (
              "Administrative & Facility Requests",
              "admin, office, access card, stationery, travel, vendor",
              "Kamran Gill",
              "Admin Lead",
              "Administration",
              "#admin-desk / kamran.gill@portal.local",
              "Approach for physical/administrative requests and facility coordination.",
          ),
      ]
      conn.executemany(
          """
                INSERT INTO support_contacts
                    (requirement_category, requirement_keywords, person_name, role_title, department, contact_channel, escalation_notes)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
          contacts_seed,
      )

    existing_tickets = conn.execute(
        "SELECT COUNT(*) AS cnt FROM tickets_and_drafts"
    ).fetchone()["cnt"]
    if existing_tickets == 0 and user_map.get("tech_demo"):
      conn.execute(
          """
                INSERT INTO tickets_and_drafts
                    (created_by_user_id, card_type, title, issue_or_request, troubleshooting_steps, email_subject, email_body, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
          (
              user_map["tech_demo"],
              "tech_support",
              "VPN / SSO Session Timeout",
              "User session expires repeatedly when switching internal tools.",
              "1. Clear browser cookies/cache for portal domains.\n2. Verify system clock sync (NTP/auto time).\n3. Re-authenticate via SSO and test in an incognito window.",
              "Tech Support Request: Repeated SSO / VPN Session Timeout",
              (
                  "Hello Support Team,\n\nI am experiencing repeated session timeouts.\n"
                  "Steps already tried:\n- Cleared browser cache/cookies\n- Verified system time sync\n- Tested in a private/incognito window\n\n"
                  "Please assist with further diagnostics.\n\nRegards,"
              ),
              "Resolved",
          ),
      )


if __name__ == "__main__":
  seed_data()
  print("Database initialized and seeded successfully.")
