from pathlib import Path
import os
import sys
import streamlit as st
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
  sys.path.insert(0, str(ROOT_DIR))

from db.database import init_db
from db.queries import get_user_by_username, list_demo_users
from db.seed import seed_data

from ui.cards_config import CARDS_BY_KEY
from ui.dynamic_card_page import render_dynamic_card_page, render_role_cards_grid
from agents.supervisor import run_supervisor
from ui.theme_styles import apply_portal_styles
from streamlit.errors import StreamlitSecretNotFoundError

def get_secret(name: str, default: str = "") -> str:
    try:
        if name in st.secrets:
            return str(st.secrets[name])
    except StreamlitSecretNotFoundError:
        pass
    return os.getenv(name, default)
    
def handle_card_agent(
    card_key: str, prompt: str, active_user: dict
) -> dict:
  session_id = f"user_{active_user['id']}"
  return run_supervisor(
      card_key=card_key,
      prompt=prompt,
      user=active_user,
      session_id=session_id,
      api_keys=st.session_state.get("api_keys"),
  )
st.set_page_config(
    page_title="Enterprise AI Knowledge & Operations Portal", layout="wide"
)

apply_portal_styles()

def get_secret(name: str) -> str | None:
  val = st.secrets.get(name)
  return str(val).strip() if val else None


@st.cache_resource
def bootstrap_backend() -> dict[str, str | None]:
  init_db()
  seed_data()
  return {
      "gemini": get_secret("GEMINI_API_KEY"),
      "openrouter": get_secret("OPENROUTER_API_KEY"),
      "mistral": get_secret("MISTRAL_API_KEY"),
      "huggingface": get_secret("HF_TOKEN"),
  }


def init_session_state() -> None:
  if "user" not in st.session_state:
    st.session_state.user = None
  if "active_card" not in st.session_state:
    st.session_state.active_card = None


def render_login_view() -> None:
  st.title("Enterprise AI Knowledge & Operations Portal")
  st.caption("Sign in to view modules permitted for your role.")

  demo_users = list_demo_users()
  labels = [
      f"{u['full_name']} ({u['role']} — {u['department']}) [@{u['username']}]"
      for u in demo_users
  ]
  label_to_username = {
      labels[i]: demo_users[i]["username"] for i in range(len(demo_users))
  }

  with st.form("login_form"):
    selected_label = st.selectbox("Select Demo Account", labels)
    custom_username = st.text_input(
        "Or enter username", placeholder="e.g., tech_demo, hr_demo, cxo_demo"
    )
    submitted = st.form_submit_button("Sign In", use_container_width=True)

  if submitted:
    username = (
        custom_username.strip()
        or label_to_username.get(selected_label, "")
    )
    user = get_user_by_username(username)
    if user:
      st.session_state.user = user
      st.session_state.active_card = None
      st.rerun()
    else:
      st.error("User not found or inactive.")


def main() -> None:
  apply_portal_styles()
  keys = bootstrap_backend()
  st.session_state.api_keys = keys
  init_session_state()

  if st.session_state.user is None:
    render_login_view()
    return

  user = st.session_state.user
  with st.sidebar:
    st.markdown(f"**{user['full_name']}**")
    st.caption(f"Role: `{user['role']}` | Dept: `{user['department']}`")
    if st.session_state.active_card:
      if st.button("← All Cards", use_container_width=True):
        st.session_state.active_card = None
        st.rerun()
    if st.button("Sign Out", use_container_width=True):
      st.session_state.user = None
      st.session_state.active_card = None
      st.rerun()

  def select_card(card_key: str) -> None:
    st.session_state.active_card = card_key
    st.rerun()

  def clear_card() -> None:
    st.session_state.active_card = None
    st.rerun()

  active_key = st.session_state.active_card
  if active_key and active_key in CARDS_BY_KEY:
    render_dynamic_card_page(
        card=CARDS_BY_KEY[active_key],
        user=user,
        on_back=clear_card,
        run_agent_fn=handle_card_agent,
    )
  else:
    st.title("Portal Dashboard")
    render_role_cards_grid(role=user["role"], on_select_card=select_card)


if __name__ == "__main__":
  main()
