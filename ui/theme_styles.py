import streamlit as st

PORTAL_CSS = """
<style>
:root {
  --ease-3d: cubic-bezier(0.22, 1, 0.36, 1);
}

/* Default / Light mode canvas & readable dark text */
[data-testid="stAppViewContainer"] {
  background: linear-gradient(135deg, #F1F5F9 0%, #E0F2FE 55%, #ECFEFF 100%) !important;
  color: #0F172A !important;
}

[data-testid="stAppViewContainer"] .stMarkdown,
[data-testid="stAppViewContainer"] .stMarkdown p,
[data-testid="stAppViewContainer"] h1,
[data-testid="stAppViewContainer"] h2,
[data-testid="stAppViewContainer"] h3,
[data-testid="stAppViewContainer"] label {
  color: #0F172A !important;
}

[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #E2E8F0 0%, #DBEAFE 100%) !important;
}

/* 3D pop-up card container: bright top/left bevel highlight + layered shadow */
[data-testid="stVerticalBlockBorderWrapper"] {
  background: linear-gradient(160deg, #FFFFFF 0%, #F0F9FF 100%) !important;
  border: 1px solid rgba(2, 132, 199, 0.25) !important;
  border-top: 1.5px solid rgba(255, 255, 255, 0.95) !important;
  border-left: 1.5px solid rgba(125, 211, 252, 0.75) !important;
  border-radius: 16px !important;
  box-shadow:
      0 10px 22px rgba(15, 23, 42, 0.10),
      0 3px 6px rgba(2, 132, 199, 0.08),
      inset 0 1px 0 rgba(255, 255, 255, 0.9) !important;
  transition: transform 0.24s var(--ease-3d), box-shadow 0.24s var(--ease-3d), border-color 0.24s ease !important;
}

[data-testid="stVerticalBlockBorderWrapper"]:hover {
  transform: translateY(-5px) scale(1.01) !important;
  border-color: rgba(2, 132, 199, 0.60) !important;
  border-top-color: #FFFFFF !important;
  box-shadow:
      0 18px 34px rgba(15, 23, 42, 0.14),
      0 6px 14px rgba(2, 132, 199, 0.18),
      inset 0 1px 0 #FFFFFF !important;
}

[data-testid="stVerticalBlockBorderWrapper"]:active {
  transform: translateY(-2px) scale(0.99) !important;
  box-shadow:
      0 6px 14px rgba(15, 23, 42, 0.10),
      0 2px 5px rgba(2, 132, 199, 0.12) !important;
}

/* Consistent button contrast across all cards */
div.stButton > button {
  background: linear-gradient(135deg, #0284C7 0%, #0369A1 100%) !important;
  color: #FFFFFF !important;
  border: 1px solid rgba(125, 211, 252, 0.45) !important;
  border-radius: 10px !important;
  font-weight: 600 !important;
  box-shadow: 0 4px 10px rgba(2, 132, 199, 0.22) !important;
  transition: transform 0.18s var(--ease-3d), box-shadow 0.2s var(--ease-3d), filter 0.18s ease !important;
}

div.stButton > button:hover {
  transform: translateY(-2px) !important;
  filter: brightness(1.06) !important;
  box-shadow: 0 8px 18px rgba(2, 132, 199, 0.30) !important;
}

div.stButton > button:active {
  transform: translateY(0px) scale(0.97) !important;
}

@media (prefers-reduced-motion: reduce) {
  [data-testid="stVerticalBlockBorderWrapper"],
  div.stButton > button {
    animation: none !important;
    transition: none !important;
  }
}
</style>
"""


def apply_portal_styles() -> None:
  st.markdown(PORTAL_CSS, unsafe_allow_html=True)
