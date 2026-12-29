import os
from typing import Any
import requests
import streamlit as st


def get_api_keys(override_keys: dict[str, str | None] | None = None) -> dict[str, str | None]:
  if override_keys:
    return override_keys

  def _read(name: str) -> str | None:
    val = st.secrets.get(name) if hasattr(st, "secrets") else None
    if not val:
      val = os.getenv(name)
    return str(val).strip() if val else None

  return {
      "gemini": _read("GEMINI_API_KEY"),
      "openrouter": _read("OPENROUTER_API_KEY"),
      "mistral": _read("MISTRAL_API_KEY"),
      "huggingface": _read("HF_TOKEN"),
  }


def _call_gemini(api_key: str, system_prompt: str, user_prompt: str) -> str:
  url = (
      "https://generativelanguage.googleapis.com/v1beta/models/"
      f"gemini-2.5-flash:generateContent?key={api_key}"
  )
  payload = {
      "system_instruction": {"parts": [{"text": system_prompt}]},
      "contents": [{"parts": [{"text": user_prompt}]}],
      "generationConfig": {"temperature": 0.2},
  }
  resp = requests.post(url, json=payload, timeout=30)
  resp.raise_for_status()
  data = resp.json()
  return data["candidates"][0]["content"]["parts"][0]["text"].strip()


def _call_openai_compat(
    base_url: str,
    api_key: str,
    model: str,
    system_prompt: str,
    user_prompt: str,
    extra_headers: dict[str, str] | None = None,
) -> str:
  headers = {
      "Authorization": f"Bearer {api_key}",
      "Content-Type": "application/json",
  }
  if extra_headers:
    headers.update(extra_headers)

  payload = {
      "model": model,
      "messages": [
          {"role": "system", "content": system_prompt},
          {"role": "user", "content": user_prompt},
      ],
      "temperature": 0.2,
  }
  resp = requests.post(
      f"{base_url.rstrip('/')}/chat/completions",
      headers=headers,
      json=payload,
      timeout=30,
  )
  resp.raise_for_status()
  data = resp.json()
  return data["choices"][0]["message"]["content"].strip()


def generate_with_fallback(
    system_prompt: str,
    user_prompt: str,
    api_keys: dict[str, str | None] | None = None,
) -> tuple[str, str]:
  """Tries configured providers in order and returns (response_text, provider_used)."""
  keys = get_api_keys(api_keys)
  errors: list[str] = []

  providers: list[tuple[str, Any]] = []
  if keys.get("gemini"):
    providers.append(
        ("gemini", lambda k: _call_gemini(k, system_prompt, user_prompt))
    )
  if keys.get("openrouter"):
    providers.append((
        "openrouter",
        lambda k: _call_openai_compat(
            "https://openrouter.ai/api/v1",
            k,
            "openrouter/free",
            system_prompt,
            user_prompt,
            {"HTTP-Referer": "https://streamlit.app", "X-Title": "Enterprise Portal"},
        ),
    ))
  if keys.get("mistral"):
    providers.append((
        "mistral",
        lambda k: _call_openai_compat(
            "https://api.mistral.ai/v1",
            k,
            "mistral-small-latest",
            system_prompt,
            user_prompt,
        ),
    ))
  if keys.get("huggingface"):
    providers.append((
        "huggingface",
        lambda k: _call_openai_compat(
            "https://router.huggingface.co/v1",
            k,
            "Qwen/Qwen2.5-7B-Instruct",
            system_prompt,
            user_prompt,
        ),
    ))

  for provider_name, caller in providers:
    api_key = keys.get(provider_name)
    if not api_key:
      continue
    try:
      text = caller(api_key)
      if text:
        return text, provider_name
    except Exception as exc:
      errors.append(f"{provider_name}: {exc}")

  raise RuntimeError(
      "All configured LLM providers failed or no API keys are configured. "
      + (" | ".join(errors) if errors else "Add keys to Streamlit Secrets.")
  )
