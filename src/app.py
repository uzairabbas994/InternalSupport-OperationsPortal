from pathlib import Path
import sys
import streamlit as st

st.set_page_config(page_title="Internal Support & Operations Portal", layout="wide")
st.title("Portal Health Check")
st.write("App loaded successfully.")

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
  sys.path.insert(0, str(ROOT_DIR))


def get_secret(name: str) -> str | None:
  val = st.secrets.get(name)
  return str(val).strip() if val else None


keys = {
    "gemini": get_secret("GEMINI_API_KEY"),
    "openrouter": get_secret("OPENROUTER_API_KEY"),
    "mistral": get_secret("MISTRAL_API_KEY"),
    "huggingface": get_secret("HF_TOKEN"),
}
