from __future__ import annotations

"""
Streamlit application entrypoint (router and shell).

- Initializes logging and page config
- Handles authentication
- Renders sidebar, routing, and footer
"""

import streamlit as st

from src.auth.authentication import AuthManager
from src.core.logging_config import setup_logging
from src.ui.components import sidebar_image, sidebar_footer
from src.utils.constants import (
    APP_TITLE,
    APP_ICON,
    WELCOME_MODULE_PLACEHOLDER,
    PAGE_DATA_INGESTION,
    PAGE_LLM_CHAT,
)

from src.pages.data_ingestion_page import render as render_data_ingestion
from src.pages.llm_chat_page import render as render_llm_chat


logger = setup_logging(__name__)


def _intro() -> None:
    st.write(f"# Welcome to {APP_TITLE} 👋")
    st.sidebar.warning("Select a Module above.")

    st.markdown(
        """
        Streamlit is an open-source app framework built specifically for
        Machine Learning and Data Science projects.

        Select a demo from the dropdown on the left to see examples
        of what Streamlit can do!

        See more:
        - Streamlit: https://streamlit.io
        - Docs: https://docs.streamlit.io
        - Forums: https://discuss.streamlit.io
        """
    )


def run() -> None:
    # Configure page
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon=APP_ICON,
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # Sidebar common elements
    sidebar_image()

    # Authentication
    auth = AuthManager()
    try:
        auth.login()
    except Exception as e:
        st.error(e)
        sidebar_footer()
        return

    # Routing map
    pages = {
        WELCOME_MODULE_PLACEHOLDER: _intro,
        PAGE_DATA_INGESTION: render_data_ingestion,
        PAGE_LLM_CHAT: render_llm_chat,
    }

    if auth.status is True:
        st.write("___")
        st.sidebar.write(f'Welcome *{auth.user_name}*')

        choice = st.sidebar.selectbox("Choose a Module", list(pages.keys()))
        pages[choice]()

        auth.logout("Logout", "sidebar")

    elif auth.status is False:
        st.error("Username/password is incorrect")

    else:
        st.warning("Please enter your username and password")

    # Footer
    sidebar_footer()