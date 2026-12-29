import streamlit as st

PORTAL_CSS = """
<style>
:root {
  --portal-cyan: #0284C7;
  --portal-cyan-bright: #38BDF8;
  --portal-cyan-deep: #0369A1;
  --portal-teal: #0D9488;
  --portal-indigo: #4F46E5;
  --portal-ice: #E0F2FE;

  /* Light mode tokens */
  --portal-bg: linear-gradient(135deg, #F1F5F9 0%, #E0F2FE 55%, #ECFEFF 100%);
  --portal-sidebar-bg: linear-gradient(180deg, #E2E8F0 0%, #DBEAFE 100%);
  --portal-text: #0F172A;
  --portal-text-muted: #334155;
  --portal-card-bg: linear-gradient(160deg, #FFFFFF 0%, #F0F9FF 100%);
  --portal-card-border: rgba(2, 132, 199, 0.24);
  --portal-card-top-highlight: rgba(255, 255, 255, 0.98);
  --portal-card-left-highlight: rgba(125, 211, 252, 0.80);
  --portal-card-hover-border: rgba(2, 132, 199, 0.62);
  --portal-card-shadow:
      0 10px 22px rgba(15, 23, 42, 0.10),
      0 3px 6px rgba(2, 132, 199, 0.08),
      inset 0 1px 0 rgba(255, 255, 255, 0.92);
  --portal-card-hover-shadow:
      0 18px 34px rgba(15, 23, 42, 0.14),
      0 6px 14px rgba(2, 132, 199, 0.18),
      inset 0 1px 0 #FFFFFF;
  --portal-card-active-shadow:
      0 5px 12px rgba(15, 23, 42, 0.10),
      0 2px 4px rgba(2, 132, 199, 0.12);
  --portal-hero-bg: linear-gradient(
      120deg,
      rgba(2, 132, 199, 0.12),
      rgba(79, 70, 229, 0.08),
      rgba(13, 148, 136, 0.12)
  );
  --portal-hero-border: rgba(2, 132, 199, 0.28);
  --portal-badge-bg: linear-gradient(
      90deg,
      rgba(2, 132, 199, 0.14),
      rgba(13, 148, 136, 0.16)
  );
  --portal-badge-text: #0369A1;
  --portal-badge-border: rgba(2, 132, 199, 0.32);

  /* Motion & 3D easing */
  --ease-3d: cubic-bezier(0.22, 1, 0.36, 1);
  --ease-press: cubic-bezier(0.4, 0, 0.2, 1);
}

@media (prefers-color-scheme: dark) {
  :root {
    --portal-bg: linear-gradient(135deg, #0B1120 0%, #0F172A 55%, #082F49 100%);
    --portal-sidebar-bg: linear-gradient(180deg, #090E1A 0%, #0F172A 100%);
    --portal-text: #F1F5F9;
    --portal-text-muted: #CBD5E1;
    --portal-card-bg: linear-gradient(160deg, #162238 0%, #111A2E 100%);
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
  0%, 100% {
    filter: brightness(1);
  }
  50% {
    filter: brightness(1.09);
  }
}

/* Main application canvas & typography */
[data-testid="stAppViewContainer"] {
  background: var(--portal-bg) !important;
  color: var(--portal-text) !important;
  transition: background 0.32s var(--ease-3d), color 0.22s var(--ease-press);
}

[data-testid="stAppViewContainer"] h1,
[data-testid="stAppViewContainer"] h2,
[data-testid="stAppViewContainer"] h3,
[data-testid="stAppViewContainer"] h4,
[data-testid="stAppViewContainer"] p,
[data-testid="stAppViewContainer"] label,
[data-testid="stAppViewContainer"] .stMarkdown {
  color: var(--portal-text);
  transition: color 0.2s var(--ease-press);
}

[data-testid="stAppViewContainer"] .stCaption,
[data-testid="stAppViewContainer"] small {
  color: var(--portal-text-muted);
}

/* Sidebar styling */
[data-testid="stSidebar"] {
  background: var(--portal-sidebar-bg) !important;
  transition: background 0.32s var(--ease-3d);
}

/* Hero banner */
.portal-hero {
  background: var(--portal-hero-bg);
  border: 1px solid var(--portal-hero-border);
  border-top: 1.5px solid var(--portal-card-top-highlight);
  border-radius: 16px;
  padding: 1.15rem 1.4rem;
  margin-bottom: 1.15rem;
  box-shadow: var(--portal-card-shadow);
  animation: portalPopIn 0.42s var(--ease-3d) both;
}

/* 3D pop-up card container (both custom wrapper and native bordered container) */
.portal-card-shell,
[data-testid="stVerticalBlockBorderWrapper"] {
  background: var(--portal-card-bg) !important;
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
  padding: 1rem 1.15rem;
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
  background: var(--portal-badge-bg);
  color: var(--portal-badge-text);
  border: 1px solid var(--portal-badge-border);
  animation: badgePulse 3.2s ease-in-out infinite;
}

/* Interactive buttons with hover lift & click press */
div.stButton > button,
div.stDownloadButton > button {
  background: linear-gradient(
      135deg,
      var(--portal-cyan) 0%,
      var(--portal-cyan-deep) 100%
  ) !important;
  color: #FFFFFF !important;
  border: 1px solid rgba(125, 211, 252, 0.45) !important;
  border-top: 1px solid rgba(255, 255, 255, 0.55) !important;
  border-radius: 10px !important;
  font-weight: 600 !important;
  box-shadow: 0 5px 12px rgba(2, 132, 199, 0.24) !important;
  transform: translateY(0) scale(1);
  transition:
      transform 0.18s var(--ease-3d),
      box-shadow 0.2s var(--ease-3d),
      filter 0.18s var(--ease-press) !important;
}

div.stButton > button:hover,
div.stDownloadButton > button:hover {
  transform: translateY(-2px) !important;
  filter: brightness(1.06) !important;
  box-shadow: 0 10px 20px rgba(2, 132, 199, 0.32) !important;
}

div.stButton > button:active,
div.stDownloadButton > button:active {
  transform: translateY(1px) scale(0.97) !important;
  filter: brightness(0.96) !important;
  box-shadow: 0 2px 6px rgba(2, 132, 199, 0.18) !important;
}

/* Dialog / modal pop-up polish */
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
  [data-testid="stDialog"] [role="dialog"] {
    animation: none !important;
    transition: none !important;
  }
}
</style>
"""


def apply_portal_styles() -> None:
  """Inject the cool-toned light/dark 3D card and interactive UI stylesheet."""
  st.markdown(PORTAL_CSS, unsafe_allow_html=True)
