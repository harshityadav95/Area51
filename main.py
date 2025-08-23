"""
Thin delegator entrypoint to keep Streamlit command the same:
    streamlit run main.py
"""
from src.app.main import run


# Execute the Streamlit app
run()