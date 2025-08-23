"""
Custom exception types for service and application layers.
"""


class AppError(Exception):
    """Base exception for application-specific errors."""


class ConfigError(AppError):
    """Raised when configuration or secrets are missing or invalid."""


class AzureStorageError(AppError):
    """Raised for Azure Storage related failures."""


class GeminiError(AppError):
    """Raised for Gemini API related failures."""