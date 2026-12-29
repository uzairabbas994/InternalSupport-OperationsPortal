import streamlit as st

PORTAL_CSS = """
<style>
:root {
  --cool-cyan: #0284C7;
  --cool-cyan-bright: #38BDF8;
  --cool-teal: #0D9488;
  --cool-indigo: #4F46E5;
  --cool-ice: #E0F2FE;
  --cool-grad-light: linear-gradient(135deg, #F8FAFC 0%, #EFF6FF 55%, #ECFEFF 100%);
  --cool-grad-dark: linear-gradient(135deg, #0B1120 0%, #0F172A 55%, #082F49 100%);
  --card-grad-light: linear-gradient(145deg, rgba(255,255,255,0.92), rgba(240,249,255,0.88));
  --card-grad-dark: linear-gradient(145deg, rgba(19,28,49,0.92), rgba(15,23,42,0.88));
  --ease-spring: cubic-bezier(0.22, 1, 0.36, 1);
}

@keyframes portalPopIn {
  0% {
    opacity: 0;
    transform: translateY(10px) scale(0.985);
  }
  100% {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

@keyframes badgeShimmer {
  0%, 100% { filter: brightness(1); }
  50% { filter: brightness(1.08); }
}

[data-testid="stAppViewContainer"] {
  background: var(--cool-grad-light);
  transition: background 0.35s var(--ease-spring);
}

@media (prefers-color-scheme: dark) {
  [data-testid="stAppViewContainer"] {
    background: var(--cool-grad-dark);
  }
}

.portal-hero {
  background: linear-gradient(120deg, rgba(2, 132, 199, 0.12), rgba(79, 70, 229, 0.10), rgba(13, 148, 136, 0.12));
  border: 1px solid rgba(56, 189, 248, 0.28);
  border-radius: 16px;
  padding: 1.15rem 1.4rem;
  margin-bottom: 1.1rem;
  animation: portalPopIn 0.42s var(--ease-spring) both;
}

.portal-card-shell {
  background: var(--card-grad-light);
  border: 1px solid rgba(14, 116, 144, 0.22);
  border-radius: 14px;
  padding: 1rem 1.1rem;
  box-shadow: 0 6px 18px rgba(15, 23, 42, 0.06);
  transition: transform 0.24s var(--ease-spring), box-shadow 0.24s var(--ease-spring), border-color 0.24s var(--ease-spring);
  animation: portalPopIn 0.45s var(--ease-spring) both;
}

.portal-card-shell:hover {
  transform: translateY(-4px) scale(1.01);
  border-color: rgba(2, 132, 199, 0.65);
  box-shadow: 0 14px 28px rgba(2, 132, 199, 0.16);
}

.portal-card-shell:active {
  transform: translateY(-1px) scale(0.99);
}

.portal-badge {
  display: inline-block;
  font-size: 0.72rem;
  font-weight: 600;
  letter-spacing: 0.03em;
  padding: 0.2rem 0.6rem;
  border-radius: 999px;
  background: linear-gradient(90deg, rgba(2, 132, 199, 0.16), rgba(13, 148, 136, 0.18));
  color: var(--cool-cyan);
  border: 1px solid rgba(2, 132, 199, 0.3);
  animation: badgeShimmer 3.2s ease-in-out infinite;
}

div.stButton > button {
  border-radius: 10px !important;
  font-weight: 600 !important;
  transition: transform 0.18s var(--ease-spring), box-shadow 0.2s var(--ease-spring), filter 0.2s ease !important;
}

div.stButton > button:hover {
  transform: translateY(-2px) !important;
  box-shadow: 0 8px 18px rgba(2, 132, 199, 0.22) !important;
}

div.stButton > button:active {
  transform: translateY(0px) scale(0.97) !important;
  box-shadow: 0 2px 6px rgba(2, 132, 199, 0.15) !important;
}

@media (prefers-reduced-motion: reduce) {
  .portal-hero,
  .portal-card-shell,
  .portal-badge,
  div.stButton > button {
    animation: none !important;
    transition: none !important;
  }
}

/* Light mode card surface slightly brighter than canvas */
.portal-card-shell {
  background: linear-gradient(160deg, #FFFFFF 0%, #F4F9FF 100%);
  border: 1px solid rgba(15, 23, 42, 0.10);
  box-shadow:
      0 4px 12px rgba(15, 23, 42, 0.06),
      0 1px 3px rgba(2, 132, 199, 0.05);
  transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
}

.portal-card-shell:hover {
  transform: translateY(-3px);
  border-color: rgba(2, 132, 199, 0.42);
  box-shadow:
      0 12px 24px rgba(15, 23, 42, 0.11),
      0 4px 10px rgba(2, 132, 199, 0.12);
}

.portal-card-shell:active {
  transform: translateY(-1px) scale(0.99);
  box-shadow: 0 3px 8px rgba(15, 23, 42, 0.08);
}

/* Dark mode card surface slightly lighter than dark canvas */
@media (prefers-color-scheme: dark) {
  .portal-card-shell {
    background: linear-gradient(160deg, #162238 0%, #111A2E 100%);
    border: 1px solid rgba(148, 163, 184, 0.16);
    box-shadow:
        0 6px 16px rgba(0, 0, 0, 0.35),
        0 1px 3px rgba(56, 189, 248, 0.08);
  }

  .portal-card-shell:hover {
    border-color: rgba(56, 189, 248, 0.45);
    box-shadow:
        0 14px 28px rgba(0, 0, 0, 0.48),
        0 4px 12px rgba(56, 189, 248, 0.14);
  }
}

/* Target native Streamlit bordered card containers */
[data-testid="stVerticalBlockBorderWrapper"] {
  background: linear-gradient(160deg, #FFFFFF 0%, #EEF6FF 100%) !important;
  border: 1px solid rgba(2, 132, 199, 0.22) !important;
  border-radius: 14px !important;
  box-shadow:
      0 6px 16px rgba(15, 23, 42, 0.08),
      0 2px 4px rgba(2, 132, 199, 0.06) !important;
  transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1),
              box-shadow 0.22s cubic-bezier(0.22, 1, 0.36, 1),
              border-color 0.22s ease !important;
}

[data-testid="stVerticalBlockBorderWrapper"]:hover {
  transform: translateY(-3px) !important;
  border-color: rgba(2, 132, 199, 0.55) !important;
  box-shadow:
      0 14px 26px rgba(2, 132, 199, 0.16),
      0 4px 10px rgba(15, 23, 42, 0.10) !important;
}

/* Ensure headings and card text inherit readable contrast */
[data-testid="stAppViewContainer"] h1,
[data-testid="stAppViewContainer"] h2,
[data-testid="stAppViewContainer"] h3,
[data-testid="stAppViewContainer"] p,
[data-testid="stAppViewContainer"] .stMarkdown {
  transition: color 0.2s ease;
}

/* Dark mode explicit surface + readable light text */
@media (prefers-color-scheme: dark) {
  [data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #0B1120 0%, #0F172A 55%, #082F49 100%) !important;
    color: #F1F5F9 !important;
  }

  [data-testid="stSidebar"] {
    background: #090E1A !important;
    color: #F1F5F9 !important;
  }

  [data-testid="stVerticalBlockBorderWrapper"] {
    background: linear-gradient(160deg, #162238 0%, #111A2E 100%) !important;
    border: 1px solid rgba(56, 189, 248, 0.24) !important;
    color: #F1F5F9 !important;
  }

  [data-testid="stVerticalBlockBorderWrapper"] h1,
  [data-testid="stVerticalBlockBorderWrapper"] h2,
  [data-testid="stVerticalBlockBorderWrapper"] h3,
  [data-testid="stVerticalBlockBorderWrapper"] p,
  [data-testid="stVerticalBlockBorderWrapper"] span,
  [data-testid="stVerticalBlockBorderWrapper"] label {
    color: #F1F5F9 !important;
  }
}

</style>
"""


def apply_portal_styles() -> None:
  st.markdown(PORTAL_CSS, unsafe_allow_html=True)
