from __future__ import annotations

import json
from typing import Iterable, List, Tuple

import streamlit as st

from src.utils.constants import SIDEBAR_IMAGE_PATH


def sidebar_image() -> None:
    """Render the common sidebar image."""
    st.sidebar.image(SIDEBAR_IMAGE_PATH, use_container_width=True, caption="")


def sidebar_footer() -> None:
    """Render a small HTML footer in the sidebar."""
    st.sidebar.markdown(
        """
        <hr>
        <p style="color:grey; font-size:10px; text-align:center;">
        Made by <a href="https://harshity.in/" target="_blank">Harshit Yadav</a>
        </p>
        """,
        unsafe_allow_html=True,
    )


@st.dialog("Disclaimer")
def disclaimer_dialog() -> None:
    """Modal dialog to show a disclaimer."""
    st.write("Experimental Testbed, Do not upload sensitive Data")


def to_upload_pairs(uploaded_files: Iterable[st.runtime.uploaded_file_manager.UploadedFile]) -> List[Tuple[str, bytes]]:
    """
    Convert Streamlit UploadedFile objects to (filename, bytes) pairs.
    """
    pairs: List[Tuple[str, bytes]] = []
    for f in uploaded_files:
        pairs.append((f.name, f.read()))
    return pairs


def read_json_config_file(uploaded_file) -> dict:
    """
    Read a JSON configuration file from Streamlit uploader and return as dict.

    Raises:
        ValueError: If the JSON is invalid or empty.
    """
    try:
        data = json.load(uploaded_file)
        if not isinstance(data, dict) or not data:
            raise ValueError("JSON file is empty or not an object")
        return data
    except Exception as ex:
        raise ValueError(f"Invalid JSON file: {ex}") from ex