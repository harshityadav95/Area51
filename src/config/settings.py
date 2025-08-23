"""
Typed settings loader for the application.

- Primary source: Streamlit secrets (st.secrets) using the existing TOML layout described in README.
- Fallback: environment variables for local/testing contexts where Streamlit secrets aren't available.

Expected st.secrets structure (TOML):
[azure.storage]
area51databank = "KEY"

[google.gemini]
gemini_key = "KEY"

Environment variable fallbacks:
- AZURE_STORAGE_ACCOUNT: single storage account name
- AZURE_STORAGE_KEY: key for the single storage account
- GOOGLE_GEMINI_KEY: Gemini API key
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional, List

import os


# Streamlit is optional here to allow importing settings in non-Streamlit contexts (e.g., tests)
try:
    import streamlit as st  # type: ignore
except Exception:
    st = None  # type: ignore


@dataclass(frozen=True)
class AzureStorageSettings:
    storage_accounts: Dict[str, str]

    def get_account_names(self) -> List[str]:
        return sorted(self.storage_accounts.keys())

    def get_key(self, account_name: str) -> Optional[str]:
        return self.storage_accounts.get(account_name)


@dataclass(frozen=True)
class GoogleSettings:
    gemini_key: Optional[str]


@dataclass(frozen=True)
class AppSettings:
    azure: AzureStorageSettings
    google: GoogleSettings


def _load_from_streamlit_secrets() -> Optional[AppSettings]:
    """Load settings from Streamlit's st.secrets if available."""
    if st is None:
        return None

    try:
        azure_storage = {}
        # st.secrets supports dict-like access. Handle missing sections gracefully.
        if "azure" in st.secrets and "storage" in st.secrets["azure"]:
            for name, key in st.secrets["azure"]["storage"].items():
                # Ensure values are strings
                if isinstance(key, (str, bytes)):
                    azure_storage[str(name)] = str(key)

        gemini_key = None
        if "google" in st.secrets and "gemini" in st.secrets["google"]:
            g_section = st.secrets["google"]["gemini"]
            # Support either {"gemini_key": "..."} or direct string under "gemini_key"
            if isinstance(g_section, dict) and "gemini_key" in g_section:
                gemini_key = str(g_section.get("gemini_key"))
            elif isinstance(g_section, (str, bytes)):
                gemini_key = str(g_section)

        return AppSettings(
            azure=AzureStorageSettings(storage_accounts=azure_storage),
            google=GoogleSettings(gemini_key=gemini_key),
        )
    except Exception:
        # On any unexpected structure error, fall back to env
        return None


def _load_from_env() -> AppSettings:
    """Fallback loader using environment variables."""
    storage_accounts: Dict[str, str] = {}
    account = os.getenv("AZURE_STORAGE_ACCOUNT")
    key = os.getenv("AZURE_STORAGE_KEY")
    if account and key:
        storage_accounts[account] = key

    gemini_key = os.getenv("GOOGLE_GEMINI_KEY")

    return AppSettings(
        azure=AzureStorageSettings(storage_accounts=storage_accounts),
        google=GoogleSettings(gemini_key=gemini_key),
    )


def load_settings() -> AppSettings:
    """
    Load settings with priority:
    1) Streamlit secrets (if available and structured)
    2) Environment variables
    """
    from_secrets = _load_from_streamlit_secrets()
    if from_secrets is not None:
        return from_secrets
    return _load_from_env()


# Convenience accessors for callers
def get_azure_account_names() -> List[str]:
    return load_settings().azure.get_account_names()


def get_azure_key(account_name: str) -> Optional[str]:
    return load_settings().azure.get_key(account_name)


def get_gemini_key() -> Optional[str]:
    return load_settings().google.gemini_key