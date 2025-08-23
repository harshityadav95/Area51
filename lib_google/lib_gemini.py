# DEPRECATED: Use src/services/gemini_service.py instead.
# This legacy module is retained temporarily for reference and will be removed in a future cleanup.
# New code must not import this module.
import warnings as _warnings
_warnings.warn(
    "lib_google.lib_gemini is deprecated; use src.services.gemini_service",
    DeprecationWarning,
    stacklevel=2,
)
import streamlit as st

# Function to translate roles between Gemini and Streamlit terminology
def map_role(role):
    if role == "model":
        return "assistant"
    else:
        return role

def fetch_gemini_response(user_query):
    # Use the session's model to generate a response
    response = st.session_state.chat_session.model.generate_content(user_query)
    print(f"Gemini's Response: {response}")
    return response.parts[0].text