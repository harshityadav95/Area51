"""
Application-wide constants and UI helpers.
"""

# App metadata
APP_TITLE = "My Streamlit App"
APP_ICON = ":rocket:"

# Static assets
SIDEBAR_IMAGE_PATH = "static/Area.png"

# UI placeholders and labels
SELECT_PLACEHOLDER = "— Select —"
WELCOME_MODULE_PLACEHOLDER = "Home"

# Page labels
PAGE_DATA_INGESTION = "Data Ingestion"
PAGE_LLM_CHAT = "LLM Chat"

# File type constants
ACCEPTED_CONFIG_FORMATS = ["json"]
ACCEPTED_INGEST_FORMATS = [
    "csv", "eml", "epub", "gz", "html", "json", "kml",
    "docx", "doc", "docm", "xlsx", "xls", "xlsm",
    "pptx", "ppt", "pptm", "msg", "xml", "odt", "ods",
    "odp", "pdf", "txt", "rtf", "zip",
]

# LLM defaults
DEFAULT_GEMINI_MODEL = "gemini-1.5-flash"
LLM_CHAT_TITLE = "🤖 Chat with Gemini-Pro"