import streamlit as st


def get_secret(name: str) -> str | None:
  val = st.secrets.get(name)
  return str(val).strip() if val else None


keys = {
    "gemini": get_secret("GEMINI_API_KEY"),
    "openrouter": get_secret("OPENROUTER_API_KEY"),
    "mistral": get_secret("MISTRAL_API_KEY"),
    "huggingface": get_secret("HF_TOKEN"),
}
