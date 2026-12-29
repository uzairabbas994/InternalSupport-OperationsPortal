from dataclasses import dataclass

WORKLOAD_ROLES = {"cxo", "vp", "project_head"}


@dataclass(frozen=True)
class CardSpec:
  key: str
  title: str
  subtitle: str
  badge: str
  agent_target: str
  allowed_roles: frozenset[str]


ALL_ROLES = frozenset(
    {"cxo", "vp", "project_head", "tech", "hr", "admin", "it", "non_tech"}
)
LEADERSHIP_ROLES = frozenset({"cxo", "vp", "project_head"})
TECH_ROLES = frozenset({"tech"})
POLICY_UPLOAD_ROLES = frozenset({"hr", "admin", "it"})
SUPPORT_DOC_UPLOAD_ROLES = frozenset({"tech", "it"})

CARDS: list[CardSpec] = [
    CardSpec(
        key="policy_guidance",
        title="Policy Guidance",
        subtitle=(
            "Search company policies & SOPs with grounded answers and citations."
        ),
        badge="RAG + Policy Agent",
        agent_target="policy_agent",
        allowed_roles=ALL_ROLES,
    ),
    CardSpec(
        key="tech_support",
        title="Tech Support",
        subtitle=(
            "Step-by-step troubleshooting & structured email format (no staff"
            " directory)."
        ),
        badge="Self-Service + Email Draft",
        agent_target="action_agent",
        allowed_roles=ALL_ROLES,
    ),
    CardSpec(
        key="human_support",
        title="Human Support",
        subtitle=(
            "Find the right person or escalation owner to approach for your"
            " requirement."
        ),
        badge="Escalation Directory",
        agent_target="action_agent",
        allowed_roles=ALL_ROLES,
    ),
    CardSpec(
        key="project_compliance",
        title="Project Compliance (NCs)",
        subtitle=(
            "Review project status, ISO 27001 posture, and open non-conformities"
            " (NCs)."
        ),
        badge="ISO 27001 + SQL",
        agent_target="compliance_agent",
        allowed_roles=LEADERSHIP_ROLES | TECH_ROLES,
    ),
    CardSpec(
        key="upload_support_docs",
        title="Upload Support Documents",
        subtitle="Add troubleshooting runbooks and technical support guides.",
        badge="Support Ingestion",
        agent_target="ingestion_agent",
        allowed_roles=LEADERSHIP_ROLES | SUPPORT_DOC_UPLOAD_ROLES,
    ),
    CardSpec(
        key="upload_policy_docs",
        title="Upload Updated Policy Docs",
        subtitle=(
            "Ingest new or revised company policies and refresh knowledge chunks."
        ),
        badge="Policy Ingestion",
        agent_target="ingestion_agent",
        allowed_roles=LEADERSHIP_ROLES | POLICY_UPLOAD_ROLES,
    ),
    CardSpec(
        key="employee_workload",
        title="Employee Workload",
        subtitle=(
            "View active tasks, utilization, and current focus for authorized"
            " leadership."
        ),
        badge="Restricted View",
        agent_target="compliance_agent",
        allowed_roles=LEADERSHIP_ROLES,
    ),
]

CARDS_BY_KEY: dict[str, CardSpec] = {card.key: card for card in CARDS}


def get_cards_for_role(role: str) -> list[CardSpec]:
  normalized = (role or "").strip().lower()
  return [card for card in CARDS if normalized in card.allowed_roles]


def is_card_allowed(role: str, card_key: str) -> bool:
  normalized = (role or "").strip().lower()
  card = CARDS_BY_KEY.get(card_key)
  return bool(card and normalized in card.allowed_roles)
