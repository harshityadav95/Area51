from __future__ import annotations

import streamlit as st

from src.config.settings import get_gemini_key
from src.services.gemini_service import (
    configure,
    create_model,
    start_chat,
    send_message,
    map_role,
    ChatSession,
)
from src.utils.constants import LLM_CHAT_TITLE


SESSION_KEY = "gemini_chat_session"


def _ensure_session() -> ChatSession | None:
    """
    Ensure a ChatSession is initialized in Streamlit session_state.
    Returns the ChatSession or None if configuration is missing.
    """
    api_key = get_gemini_key()
    if not api_key:
        st.error("Gemini API key is missing in configuration.")
        return None

    # Initialize once
    if SESSION_KEY not in st.session_state:
        configure(api_key)
        model = create_model()
        st.session_state[SESSION_KEY] = start_chat(model)

    return st.session_state[SESSION_KEY]


def render() -> None:
    st.title(LLM_CHAT_TITLE)

    session = _ensure_session()
    if session is None:
        return

    # Render chat history
    for msg in session.history:
        with st.chat_message(map_role(msg["role"])):
            st.markdown(msg["content"])

    # Input box
    user_input = st.chat_input("Ask Gemini-Pro...")
    if not user_input:
        return

    # Show user's message
    st.chat_message("user").markdown(user_input)

    # Send and display assistant response
    try:
        assistant_text = send_message(session, user_input)
    except Exception as ex:
        st.error(f"Failed to get response: {ex}")
        return

    with st.chat_message("assistant"):
        st.markdown(assistant_text)