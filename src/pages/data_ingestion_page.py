from __future__ import annotations

import streamlit as st

from src.config.settings import get_azure_account_names, get_azure_key
from src.core.exceptions import AzureStorageError
from src.services.azure_storage_service import AzureStorageService
from src.ui.components import to_upload_pairs, read_json_config_file
from src.utils.constants import (
    SELECT_PLACEHOLDER,
    ACCEPTED_INGEST_FORMATS,
    ACCEPTED_CONFIG_FORMATS,
)


def _render_preset_tab() -> None:
    account_names = get_azure_account_names()
    choices = [SELECT_PLACEHOLDER] + account_names
    selected_account = st.selectbox(
        "Storage Account",
        choices,
        index=0,
        format_func=lambda x: x,
    )

    if selected_account == SELECT_PLACEHOLDER:
        st.info("Please select a valid storage account.")
        return

    account_key = get_azure_key(selected_account)
    if not account_key:
        st.error("Account key is missing in the secrets configuration.")
        return

    try:
        svc = AzureStorageService(selected_account, account_key)
    except AzureStorageError as ex:
        st.error(f"Connection could not be established: {ex}")
        return

    try:
        containers = svc.list_containers()
    except AzureStorageError as ex:
        st.error(f"Failed to list containers: {ex}")
        return

    container_choices = [SELECT_PLACEHOLDER] + containers
    selected_container = st.selectbox("Select a container", container_choices, index=0)
    if selected_container == SELECT_PLACEHOLDER:
        st.info("Please select a container to upload files.")
        return

    uploaded_files = st.file_uploader(
        "Upload files",
        type=ACCEPTED_INGEST_FORMATS,
        accept_multiple_files=True,
        help="Supported formats: " + ", ".join(ACCEPTED_INGEST_FORMATS),
    )
    if uploaded_files:
        try:
            pairs = to_upload_pairs(uploaded_files)
            uploaded_names = svc.upload_files(selected_container, pairs)
            if uploaded_names:
                st.success(f"Uploaded {len(uploaded_names)} file(s) to '{selected_container}'.")
                with st.expander("Uploaded files"):
                    for name in uploaded_names:
                        st.write(f"- {name}")
        except AzureStorageError as ex:
            st.error(f"Upload failed: {ex}")


def _render_manual_tab() -> None:
    st.write("Upload a JSON config containing 'account_name' and 'account_key' fields.")
    uploaded_config = st.file_uploader(
        "Upload a Config file for the Storage",
        type=ACCEPTED_CONFIG_FORMATS,
        accept_multiple_files=False,
    )

    if not uploaded_config:
        st.info("Please upload a .json file.")
        return

    try:
        cfg = read_json_config_file(uploaded_config)
    except ValueError as ex:
        st.error(str(ex))
        return

    account_name = cfg.get("account_name")
    account_key = cfg.get("account_key")

    if not account_name or not account_key:
        st.error("Account name or account key is missing in the configuration.")
        return

    try:
        svc = AzureStorageService(account_name, account_key)
    except AzureStorageError as ex:
        st.error(f"Connection could not be established: {ex}")
        return

    try:
        containers = svc.list_containers()
    except AzureStorageError as ex:
        st.error(f"Failed to list containers: {ex}")
        return

    container_choices = [SELECT_PLACEHOLDER] + containers
    selected_container = st.selectbox("Select a container", container_choices, index=0)
    if selected_container == SELECT_PLACEHOLDER:
        st.info("Please select a container to upload files.")
        return

    uploaded_files = st.file_uploader(
        "Upload files",
        type=ACCEPTED_INGEST_FORMATS,
        accept_multiple_files=True,
        help="Supported formats: " + ", ".join(ACCEPTED_INGEST_FORMATS),
    )
    if uploaded_files:
        try:
            pairs = to_upload_pairs(uploaded_files)
            uploaded_names = svc.upload_files(selected_container, pairs)
            if uploaded_names:
                st.success(f"Uploaded {len(uploaded_names)} file(s) to '{selected_container}'.")
                with st.expander("Uploaded files"):
                    for name in uploaded_names:
                        st.write(f"- {name}")
        except AzureStorageError as ex:
            st.error(f"Upload failed: {ex}")


def render() -> None:
    st.title("Data Ingestion")
    tab1, tab2 = st.tabs(["Preset", "Manual"])

    with tab1:
        _render_preset_tab()

    with tab2:
        _render_manual_tab()