from __future__ import annotations

"""
Azure Storage service layer (framework-agnostic).

This module encapsulates Azure Blob Storage operations and raises typed exceptions
without importing Streamlit or performing any UI operations.
"""

from typing import Iterable, List, Tuple, Optional

from azure.storage.blob import BlobServiceClient
from src.core.exceptions import AzureStorageError


class AzureStorageService:
    """
    Service wrapper for Azure Blob Storage.

    Example:
        svc = AzureStorageService(account_name, account_key)
        containers = svc.list_containers()
        uploaded = svc.upload_files("my-container", [("file.txt", b"hello")])
    """

    def __init__(self, account_name: str, account_key: str) -> None:
        if not account_name or not account_key:
            raise AzureStorageError("Account name and key must be provided")
        self._account_name = account_name
        self._account_key = account_key
        try:
            self._client = BlobServiceClient(
                account_url=f"https://{account_name}.blob.core.windows.net",
                credential=account_key,
            )
        except Exception as ex:
            raise AzureStorageError(f"Failed to create BlobServiceClient: {ex}") from ex

    @property
    def account_name(self) -> str:
        return self._account_name

    def list_containers(self) -> List[str]:
        """Return a list of container names in the storage account."""
        try:
            containers = self._client.list_containers()
            names: List[str] = []
            for c in containers:
                # Azure SDK may return objects with 'name' attribute or dicts with 'name' key depending on version
                if hasattr(c, "name"):
                    names.append(getattr(c, "name"))
                elif isinstance(c, dict) and "name" in c:
                    names.append(c["name"])
            return sorted(names)
        except Exception as ex:
            raise AzureStorageError(f"Failed to list containers: {ex}") from ex

    def upload_files(self, container_name: str, files: Iterable[Tuple[str, bytes]]) -> List[str]:
        """
        Upload multiple files to a container.

        Args:
            container_name: Target container.
            files: Iterable of (filename, content_bytes).

        Returns:
            List of blob names successfully uploaded.

        Raises:
            AzureStorageError on failure.
        """
        if not container_name:
            raise AzureStorageError("Container name must be provided")

        uploaded: List[str] = []
        try:
            for filename, content in files:
                if not filename:
                    raise AzureStorageError("Filename cannot be empty")
                blob_client = self._client.get_blob_client(container=container_name, blob=filename)
                blob_client.upload_blob(content, overwrite=True)
                uploaded.append(filename)
            return uploaded
        except Exception as ex:
            raise AzureStorageError(f"Failed to upload files to '{container_name}': {ex}") from ex