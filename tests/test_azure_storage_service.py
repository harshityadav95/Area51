from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest

from src.core.exceptions import AzureStorageError
from src.services.azure_storage_service import AzureStorageService


def test_init_requires_account_and_key():
    with pytest.raises(AzureStorageError):
        AzureStorageService("", "key")
    with pytest.raises(AzureStorageError):
        AzureStorageService("account", "")


@patch("src.services.azure_storage_service.BlobServiceClient")
def test_list_containers_returns_sorted_names(mock_bsc):
    # Arrange
    svc = AzureStorageService("acc", "key")
    # Mock returned containers as mixed objects/dicts
    container_obj = MagicMock()
    container_obj.name = "b-container"
    container_dict = {"name": "a-container"}
    mock_bsc.return_value.list_containers.return_value = [container_obj, container_dict]

    # Act
    names = svc.list_containers()

    # Assert
    assert names == ["a-container", "b-container"]


@patch("src.services.azure_storage_service.BlobServiceClient")
def test_upload_files_success(mock_bsc):
    # Arrange
    svc = AzureStorageService("acc", "key")
    container = "my-container"
    files = [("file1.txt", b"hello"), ("file2.txt", b"world")]

    blob_client_mock = MagicMock()
    mock_bsc.return_value.get_blob_client.return_value = blob_client_mock

    # Act
    uploaded = svc.upload_files(container, files)

    # Assert
    assert uploaded == ["file1.txt", "file2.txt"]
    assert blob_client_mock.upload_blob.call_count == 2
    # Ensure overwrite flag passed
    for call in blob_client_mock.upload_blob.call_args_list:
        args, kwargs = call
        assert kwargs.get("overwrite") is True


@patch("src.services.azure_storage_service.BlobServiceClient")
def test_upload_files_raises_on_missing_container(mock_bsc):
    svc = AzureStorageService("acc", "key")
    with pytest.raises(AzureStorageError):
        svc.upload_files("", [("file.txt", b"x")])