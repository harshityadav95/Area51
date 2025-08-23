from __future__ import annotations

"""
Authentication wrapper around Streamlit-Authenticator.

Centralizes initialization and safe access to session state to keep the app
entrypoint clean and testable.
"""

from typing import Optional

import streamlit as st
import yaml
from yaml.loader import SafeLoader

import streamlit_authenticator as stauth


class AuthManager:
    """
    Thin wrapper around streamlit_authenticator.Authenticate.

    Reads users.yaml for credentials and cookie settings, exposes simple helpers
    for login/logout/state.
    """

    def __init__(self, users_yaml_path: str = "users.yaml") -> None:
        self._config = self._load_config(users_yaml_path)
        self._auth = stauth.Authenticate(
            self._config["credentials"],
            self._config["cookie"]["name"],
            self._config["cookie"]["key"],
            self._config["cookie"]["expiry_days"],
        )

    @staticmethod
    def _load_config(path: str) -> dict:
        with open(path, "r", encoding="utf-8") as fh:
            data = yaml.load(fh, Loader=SafeLoader)
            if not isinstance(data, dict):
                raise ValueError("Invalid users.yaml structure")
            return data

    def login(self) -> None:
        """Render login form and handle login flow."""
        try:
            self._auth.login()
        except Exception as e:
            st.error(e)

    def logout(self, label: str = "Logout", location: str = "sidebar") -> None:
        """Render a logout button."""
        self._auth.logout(label, location)

    @property
    def status(self) -> Optional[bool]:
        """Authentication status: True/False or None if not attempted."""
        return st.session_state.get("authentication_status")

    @property
    def user_name(self) -> Optional[str]:
        """Authenticated user's display name."""
        return st.session_state.get("name")