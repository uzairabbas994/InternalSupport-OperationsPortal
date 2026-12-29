import streamlit as st

_SHARED_CSS = """
:root {
  --portal-cyan: #0284C7;
  --portal-cyan-bright: #38BDF8;
  --portal-cyan-deep: #0369A1;
  --portal-teal: #0D9488;
  --portal-indigo: #4F46E5;
  --portal-ice: #E0F2FE;
  --ease-3d: cubic-bezier(0.22, 1, 0.36, 1);
  --ease-press: cubic-bezier(0.4, 0, 0.2, 1);
}

@keyframes portalPopIn {
  0% {
    opacity: 0;
    transform: translateY(12px) scale(0.985);
  }
  100% {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

@keyframes badgePulse {
  0%, 100% { filter: brightness(1); }
  50% { filter: brightness(1.09); }
}

/* Force background across full app + main containers */
.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stMainBlockContainer"],
.main,
.main .block-container,
[data-testid="stHeader"] {
  background: var(--portal-bg) !important;
  background-color: var(--portal-bg-fallback) !important;
  color: var(--portal-text) !important;
  transition: background 0.28s var(--ease-3d), background-color 0.28s var(--ease-3d), color 0.2s var(--ease-press);
}

/* Force readable text color across headings, paragraphs, captions & markdown */
[data-testid="stAppViewContainer"] h1,
[data-testid="stAppViewContainer"] h2,
[data-testid="stAppViewContainer"] h3,
[data-testid="stAppViewContainer"] h4,
[data-testid="stAppViewContainer"] h5,
[data-testid="stAppViewContainer"] h6,
[data-testid="stAppViewContainer"] p,
[data-testid="stAppViewContainer"] li,
[data-testid="stAppViewContainer"] label,
[data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"],
[data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] * {
  color: var(--portal-text) !important;
  transition: color 0.2s var(--ease-press);
}

[data-testid="stAppViewContainer"] [data-testid="stCaptionContainer"],
[data-testid="stAppViewContainer"] [data-testid="stCaptionContainer"] *,
[data-testid="stAppViewContainer"] small {
  color: var(--portal-text-muted) !important;
}

/* Sidebar */
[data-testid="stSidebar"],
[data-testid="stSidebar"] > div:first-child {
  background: var(--portal-sidebar-bg) !important;
  background-color: var(--portal-sidebar-fallback) !important;
  transition: background 0.28s var(--ease-3d);
}

/* Hero banner */
.portal-hero {
  background: var(--portal-hero-bg) !important;
  border: 1px solid var(--portal-hero-border) !important;
  border-top: 1.5px solid var(--portal-card-top-highlight) !important;
  border-radius: 16px !important;
  padding: 1.15rem 1.4rem !important;
  margin-bottom: 1.15rem !important;
  box-shadow: var(--portal-card-shadow) !important;
  animation: portalPopIn 0.42s var(--ease-3d) both;
}

/* 3D pop-up card container */
.portal-card-shell,
[data-testid="stVerticalBlockBorderWrapper"] {
  background: var(--portal-card-bg) !important;
  background-color: var(--portal-card-fallback) !important;
  border: 1px solid var(--portal-card-border) !important;
  border-top: 1.5px solid var(--portal-card-top-highlight) !important;
  border-left: 1.5px solid var(--portal-card-left-highlight) !important;
  border-radius: 16px !important;
  box-shadow: var(--portal-card-shadow) !important;
  transform: translateY(0) scale(1);
  transition:
      transform 0.24s var(--ease-3d),
      box-shadow 0.24s var(--ease-3d),
      border-color 0.22s var(--ease-press) !important;
  animation: portalPopIn 0.45s var(--ease-3d) both;
}

.portal-card-shell {
  padding: 1rem 1.15rem !important;
}

.portal-card-shell:hover,
[data-testid="stVerticalBlockBorderWrapper"]:hover {
  transform: translateY(-5px) scale(1.01) !important;
  border-color: var(--portal-card-hover-border) !important;
  box-shadow: var(--portal-card-hover-shadow) !important;
}

.portal-card-shell:active,
[data-testid="stVerticalBlockBorderWrapper"]:active {
  transform: translateY(-1px) scale(0.99) !important;
  box-shadow: var(--portal-card-active-shadow) !important;
}

/* Role / status pills */
.portal-badge {
  display: inline-block;
  font-size: 0.72rem;
  font-weight: 600;
  letter-spacing: 0.03em;
  padding: 0.22rem 0.65rem;
  border-radius: 999px;
  background: var(--portal-badge-bg) !important;
  color: var(--portal-badge-text) !important;
  border: 1px solid var(--portal-badge-border) !important;
  animation: badgePulse 3.2s ease-in-out infinite;
}

/* Buttons matching Sign Out soft sky-blue style */
div.stButton > button,
div.stDownloadButton > button,
[data-testid="stBaseButton-secondary"],
[data-testid="stBaseButton-primary"] {
  background: var(--portal-btn-bg) !important;
  background-color: var(--portal-btn-fallback) !important;
  color: var(--portal-btn-text) !important;
  border: 1px solid var(--portal-btn-border) !important;
  border-radius: 12px !important;
  font-weight: 600 !important;
  box-shadow: var(--portal-btn-shadow) !important;
  transform: translateY(0) scale(1);
  transition:
      background 0.22s var(--ease-press),
      transform 0.18s var(--ease-3d),
      box-shadow 0.2s var(--ease-3d),
      border-color 0.2s var(--ease-press) !important;
}

div.stButton > button *,
div.stDownloadButton > button *,
[data-testid="stBaseButton-secondary"] *,
[data-testid="stBaseButton-primary"] * {
  color: var(--portal-btn-text) !important;
}

div.stButton > button:hover,
div.stDownloadButton > button:hover,
[data-testid="stBaseButton-secondary"]:hover,
[data-testid="stBaseButton-primary"]:hover {
  background: var(--portal-btn-hover-bg) !important;
  border-color: rgba(2, 132, 199, 0.58) !important;
  transform: translateY(-2px) !important;
  box-shadow: var(--portal-btn-hover-shadow) !important;
}

div.stButton > button:active,
div.stDownloadButton > button:active,
[data-testid="stBaseButton-secondary"]:active,
[data-testid="stBaseButton-primary"]:active {
  background: var(--portal-btn-active-bg) !important;
  transform: translateY(1px) scale(0.98) !important;
  box-shadow: 0 2px 6px rgba(15, 23, 42, 0.08) !important;
}

/* Dialog / modal pop-up */
[data-testid="stDialog"] [role="dialog"] {
  background: var(--portal-card-bg) !important;
  border: 1px solid var(--portal-card-hover-border) !important;
  border-top: 1.5px solid var(--portal-card-top-highlight) !important;
  border-radius: 16px !important;
  box-shadow: var(--portal-card-hover-shadow) !important;
  animation: portalPopIn 0.28s var(--ease-3d) both;
}

@media (prefers-reduced-motion: reduce) {
  .portal-hero,
  .portal-card-shell,
  [data-testid="stVerticalBlockBorderWrapper"],
  .portal-badge,
  div.stButton > button,
  div.stDownloadButton > button,
  [data-testid="stBaseButton-secondary"],
  [data-testid="stBaseButton-primary"],
  [data-testid="stDialog"] [role="dialog"] {
    animation: none !important;
    transition: none !important;
  }
}
"""

_LIGHT_VARS = """
:root {
  --portal-bg: linear-gradient(135deg, #FFFFFF 0%, #F0F9FF 55%, #E0F2FE 100%);
  --portal-bg-fallback: #F0F9FF;
  --portal-sidebar-bg: linear-gradient(180deg, #F8FAFC 0%, #E8F3FC 100%);
  --portal-sidebar-fallback: #E8F3FC;
  --portal-text: #0F172A;
  --portal-text-muted: #334155;

  --portal-card-bg: linear-gradient(160deg, #FFFFFF 0%, #F4FAFF 100%);
  --portal-card-fallback: #FFFFFF;
  --portal-card-border: rgba(2, 132, 199, 0.24);
  --portal-card-top-highlight: rgba(255, 255, 255, 1.0);
  --portal-card-left-highlight: rgba(125, 211, 252, 0.85);
  --portal-card-hover-border: rgba(2, 132, 199, 0.62);
  --portal-card-shadow:
      0 10px 22px rgba(15, 23, 42, 0.08),
      0 3px 6px rgba(2, 132, 199, 0.08),
      inset 0 1px 0 rgba(255, 255, 255, 0.95);
  --portal-card-hover-shadow:
      0 18px 32px rgba(15, 23, 42, 0.13),
      0 6px 14px rgba(2, 132, 199, 0.18),
      inset 0 1px 0 #FFFFFF;
  --portal-card-active-shadow:
      0 5px 12px rgba(15, 23, 42, 0.08),
      0 2px 4px rgba(2, 132, 199, 0.12);

  --portal-btn-bg: linear-gradient(180deg, #E8F3FC 0%, #DCECF9 100%);
  --portal-btn-fallback: #E8F3FC;
  --portal-btn-hover-bg: linear-gradient(180deg, #DCECF9 0%, #C6E0F5 100%);
  --portal-btn-active-bg: linear-gradient(180deg, #C6E0F5 0%, #B4D5F0 100%);
  --portal-btn-text: #0F172A;
  --portal-btn-border: rgba(148, 184, 218, 0.72);
  --portal-btn-shadow:
      0 2px 6px rgba(15, 23, 42, 0.05),
      inset 0 1px 0 rgba(255, 255, 255, 0.90);
  --portal-btn-hover-shadow:
      0 6px 14px rgba(2, 132, 199, 0.16),
      inset 0 1px 0 rgba(255, 255, 255, 0.98);

  --portal-hero-bg: linear-gradient(
      120deg,
      rgba(255, 255, 255, 0.94),
      rgba(224, 242, 254, 0.88),
      rgba(240, 249, 255, 0.94)
  );
  --portal-hero-border: rgba(2, 132, 199, 0.25);
  --portal-badge-bg: linear-gradient(
      90deg,
      rgba(2, 132, 199, 0.14),
      rgba(13, 148, 136, 0.14)
  );
  --portal-badge-text: #0369A1;
  --portal-badge-border: rgba(2, 132, 199, 0.30);
}
"""

_DARK_VARS = """
:root {
  --portal-bg: linear-gradient(135deg, #0B1120 0%, #0F172A 55%, #082F49 100%);
  --portal-bg-fallback: #0B1120;
  --portal-sidebar-bg: linear-gradient(180deg, #090E1A 0%, #0F172A 100%);
  --portal-sidebar-fallback: #090E1A;
  --portal-text: #F8FAFC;
  --portal-text-muted: #CBD5E1;

  --portal-card-bg: linear-gradient(160deg, #162238 0%, #111A2E 100%);
  --portal-card-fallback: #162238;
  --portal-card-border: rgba(56, 189, 248, 0.24);
  --portal-card-top-highlight: rgba(125, 211, 252, 0.45);
  --portal-card-left-highlight: rgba(56, 189, 248, 0.34);
  --portal-card-hover-border: rgba(56, 189, 248, 0.65);
  --portal-card-shadow:
      0 12px 26px rgba(0, 0, 0, 0.42),
      0 3px 8px rgba(56, 189, 248, 0.10),
      inset 0 1px 0 rgba(186, 230, 253, 0.20);
  --portal-card-hover-shadow:
      0 20px 38px rgba(0, 0, 0, 0.56),
      0 8px 18px rgba(56, 189, 248, 0.22),
      inset 0 1px 0 rgba(186, 230, 253, 0.38);
  --portal-card-active-shadow:
      0 6px 14px rgba(0, 0, 0, 0.45),
      0 2px 6px rgba(56, 189, 248, 0.14);

  --portal-btn-bg: linear-gradient(180deg, #1E3354 0%, #162640 100%);
  --portal-btn-fallback: #1E3354;
  --portal-btn-hover-bg: linear-gradient(180deg, #25406A 0%, #1C3050 100%);
  --portal-btn-active-bg: linear-gradient(180deg, #162640 0%, #101C30 100%);
  --portal-btn-text: #F8FAFC;
  --portal-btn-border: rgba(56, 189, 248, 0.38);
  --portal-btn-shadow:
      0 6px 14px rgba(0, 0, 0, 0.35),
      inset 0 1px 0 rgba(186, 230, 253, 0.18);
  --portal-btn-hover-shadow:
      0 10px 20px rgba(0, 0, 0, 0.48),
      0 0 12px rgba(56, 189, 248, 0.22);

  --portal-hero-bg: linear-gradient(
      120deg,
      rgba(56, 189, 248, 0.14),
      rgba(79, 70, 229, 0.14),
      rgba(13, 148, 136, 0.14)
  );
  --portal-hero-border: rgba(56, 189, 248, 0.32);
  --portal-badge-bg: linear-gradient(
      90deg,
      rgba(56, 189, 248, 0.16),
      rgba(45, 212, 191, 0.16)
  );
  --portal-badge-text: #7DD3FC;
  --portal-badge-border: rgba(56, 189, 248, 0.36);
}
"""


def apply_portal_styles(dark_mode: bool = False) -> None:
  """Inject the cool-toned light sky-blue or dark slate 3D UI stylesheet."""
  active_vars = _DARK_VARS if dark_mode else _LIGHT_VARS
  st.markdown(f"<style>\n{active_vars}\n{_SHARED_CSS}\n</style>", unsafe_allow_html=True)
