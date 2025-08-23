from __future__ import annotations

"""
Gemini service layer (framework-agnostic).

Encapsulates Google Generative AI configuration and basic text chat operations.
No Streamlit imports here; callers manage UI/session state themselves.
"""

from dataclasses import dataclass, field
from typing import List, Dict

import google.generativeai as genai

from src.core.exceptions import GeminiError
from src.utils.constants import DEFAULT_GEMINI_MODEL


def configure(api_key: str) -> None:
    """Configure the underlying Google Generative AI SDK."""
    if not api_key:
        raise GeminiError("Missing Gemini API key")
    try:
        genai.configure(api_key=api_key)
    except Exception as ex:
        raise GeminiError(f"Failed to configure Gemini SDK: {ex}") from ex


def create_model(model_name: str | None = None) -> genai.GenerativeModel:
    """Create and return a GenerativeModel instance."""
    name = model_name or DEFAULT_GEMINI_MODEL
    try:
        return genai.GenerativeModel(name)
    except Exception as ex:
        raise GeminiError(f"Failed to create Gemini model '{name}': {ex}") from ex


def map_role(role: str) -> str:
    """Translate model roles to UI roles."""
    return "assistant" if role == "model" else role


@dataclass
class ChatSession:
    """
    Lightweight chat session wrapper.

    We keep our own history of normalized messages for use by the UI.
    Each message is a dict: {"role": "user" | "model", "content": str}
    """
    model: genai.GenerativeModel
    history: List[Dict[str, str]] = field(default_factory=list)


def start_chat(model: genai.GenerativeModel) -> ChatSession:
    """Initialize a new ChatSession with empty history."""
    if model is None:
        raise GeminiError("Model must be provided to start a chat session")
    return ChatSession(model=model, history=[])


def send_message(session: ChatSession, user_text: str) -> str:
    """
    Send user message and return assistant text.

    Keeps history in the session as normalized dicts.
    """
    if not user_text:
        raise GeminiError("User message cannot be empty")

    try:
        # Stateless call. We could pass conversation context via parts or system prompts if needed.
        response = session.model.generate_content(user_text)
        # Extract text
        assistant_text = _extract_text(response)
    except Exception as ex:
        raise GeminiError(f"Gemini generate_content failed: {ex}") from ex

    # Maintain UI-friendly history
    session.history.append({"role": "user", "content": user_text})
    session.history.append({"role": "model", "content": assistant_text})
    return assistant_text


def _extract_text(response) -> str:
    """
    Extract the assistant text from Gemini response object.
    Compatible with common response types.
    """
    # Prefer .text if available
    if hasattr(response, "text") and isinstance(response.text, str):
        return response.text

    # Fallback: response.parts[0].text
    parts = getattr(response, "parts", None)
    if parts and len(parts) > 0 and hasattr(parts[0], "text"):
        return parts[0].text

    # Last resort string conversion
    try:
        return str(response)
    except Exception:
        raise GeminiError("Unable to extract text from Gemini response")