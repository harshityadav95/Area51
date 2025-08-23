# Area51 – Streamlit App (Refactored)

This repository hosts a Streamlit application with modular pages, decoupled services, and centralized configuration. The codebase has been refactored to improve maintainability, testing, and collaboration across larger teams.

Highlights of the refactor:
- src/ layout with clear layers (app, pages, services, config, auth, ui, core, utils)
- Decoupled service logic (Azure Storage, Gemini) from Streamlit UI
- Centralized, typed settings with Streamlit secrets and environment var fallbacks
- Shared UI components for common elements
- Structured logging and typed exceptions
- Ready for unit tests with mocks


## Project Structure

```
.
├── main.py                        # Thin delegator calling src.app.main.run()
├── src/
│   ├── __init__.py
│   ├── app/
│   │   └── main.py                # Streamlit entrypoint & router
│   ├── auth/
│   │   └── authentication.py      # Streamlit-Authenticator wrapper
│   ├── config/
│   │   └── settings.py            # Typed settings loader (st.secrets + env fallback)
│   ├── core/
│   │   ├── exceptions.py          # Custom exceptions
│   │   └── logging_config.py      # Central logging setup
│   ├── pages/
│   │   ├── data_ingestion_page.py # Data ingestion UI using Azure service
│   │   └── llm_chat_page.py       # LLM chat UI using Gemini service
│   ├── services/
│   │   ├── azure_storage_service.py # Azure Blob SDK wrapper (no Streamlit)
│   │   └── gemini_service.py        # Gemini SDK wrapper (no Streamlit)
│   ├── ui/
│   │   └── components.py          # Shared UI components (sidebar, dialogs, helpers)
│   └── utils/
│       └── constants.py           # App constants and UI strings
├── tests/
│   └── __init__.py
├── users.yaml                     # Authenticator config (credentials + cookies)
├── requirements.txt
├── Dockerfile
├── README.md
└── ... (other existing files)
```

Legacy directories (kept for reference, not used by the new app):
- lib_azure/, lib_google/, lib_ui/, multiple_pages/, lib_custom/
These are superseded by modules under src/ and may be removed in a future cleanup.


## Setup

### Python and virtual environment
You can continue to use your existing setup. For convenience:

- Linux (pyenv):
  - See the original pyenv guidance that remains applicable.
- Create and activate a venv:
  ```
  python -m venv venv
  # Linux/macOS
  source venv/bin/activate
  # Windows
  venv\Scripts\activate
  ```

Install dependencies:
```
pip install -r requirements.txt
```

Keep pip up to date:
```
python -m pip install --upgrade pip
```


## Running the App

The entrypoint remains the same:
```
streamlit run main.py
```

Run on a specific port:
```
streamlit run main.py --port 8501
```

Docker (local):
```
docker build -t streamlitstarter:v1 .
docker images
docker run -p 8501:8501 streamlitstarter:v1
# Visit http://localhost:8501
```


## Configuration

Primary source: Streamlit secrets (recommended for production).  
Fallback: Environment variables (useful for local dev or CI).

Streamlit secrets (TOML):
```
[azure.storage]
area51databank = "KEY"

[google.gemini]
gemini_key = "KEY"
```

Environment variables fallback:
- AZURE_STORAGE_ACCOUNT: single storage account name
- AZURE_STORAGE_KEY: key for the single storage account
- GOOGLE_GEMINI_KEY: Gemini API key

The settings loader in [src/config/settings.py](src/config/settings.py) reads from st.secrets first and falls back to env vars if not present.


## Authentication

We use Streamlit-Authenticator. Credentials and cookie settings are read from [users.yaml](users.yaml). The wrapper [src/auth/authentication.py](src/auth/authentication.py) centralizes auth logic and safe session state access.

Passwords should be hashed following Streamlit-Authenticator documentation. Avoid storing plaintext passwords.


## Pages

- Data Ingestion
  - UI in [src/pages/data_ingestion_page.py](src/pages/data_ingestion_page.py)
  - Uses [src/services/azure_storage_service.py](src/services/azure_storage_service.py) to list containers and upload files
  - Supports “Preset” (via st.secrets) and “Manual” (via JSON config upload)

- LLM Chat
  - UI in [src/pages/llm_chat_page.py](src/pages/llm_chat_page.py)
  - Uses [src/services/gemini_service.py](src/services/gemini_service.py) to configure the SDK, create model and manage a minimal chat session


## Logging and Error Handling

- Logging is initialized via [src/core/logging_config.py](src/core/logging_config.py).  
  Control level using LOG_LEVEL env var (INFO by default).
- Service-layer errors raise typed exceptions from [src/core/exceptions.py](src/core/exceptions.py) and are handled in pages with user-friendly messages.


## Testing

Basic tests can be added under the tests/ directory.  
Recommended testing approach:
- Mock external SDKs (azure.storage.blob and google.generativeai)
- Test service methods in isolation (no Streamlit dependency)
- Keep UI tests lightweight or snapshot-based

Example commands (assuming pytest is added to requirements):
```
pytest -q
```

If pytest is not installed yet:
```
pip install pytest
```

Note: Some tests may need to patch sys.modules to insert SDK shims before importing service modules.


## Contributing

- Follow the src/ layout for new modules.
- Keep services framework-agnostic (no Streamlit imports in services).
- Prefer explicit imports over wildcard imports.
- Add type hints and docstrings.
- Update README.md when adding new modules or configuration.


## References

- Streamlit: https://streamlit.io
- Streamlit Docs: https://docs.streamlit.io
- Streamlit Authenticator: https://github.com/mkhorasani/Streamlit-Authenticator
- Docker deployment tutorial (Streamlit): https://docs.streamlit.io/deploy/tutorials/docker