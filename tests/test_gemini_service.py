from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pytest

from src.core.exceptions import GeminiError
from src.services import gemini_service as gs


def test_map_role_translation():
    assert gs.map_role("model") == "assistant"
    assert gs.map_role("user") == "user"
    assert gs.map_role("assistant") == "assistant"


def test_configure_requires_key():
    with pytest.raises(GeminiError):
        gs.configure("")


@patch("src.services.gemini_service.genai")
def test_configure_calls_sdk(mock_genai):
    gs.configure("abc123")
    mock_genai.configure.assert_called_once_with(api_key="abc123")


@patch("src.services.gemini_service.genai")
def test_create_model_uses_default_model(mock_genai):
    model_instance = MagicMock()
    mock_genai.GenerativeModel.return_value = model_instance

    model = gs.create_model()
    assert model is model_instance
    mock_genai.GenerativeModel.assert_called_once()


@patch("src.services.gemini_service.genai")
def test_create_model_with_custom_name(mock_genai):
    model_instance = MagicMock()
    mock_genai.GenerativeModel.return_value = model_instance

    model = gs.create_model("custom-model")
    assert model is model_instance
    mock_genai.GenerativeModel.assert_called_once_with("custom-model")


def test_start_chat_requires_model():
    with pytest.raises(GeminiError):
        gs.start_chat(None)  # type: ignore[arg-type]


def test_send_message_requires_text():
    dummy_model = MagicMock()
    session = gs.ChatSession(model=dummy_model, history=[])
    with pytest.raises(GeminiError):
        gs.send_message(session, "")


def _make_response_with_text(text: str):
    return SimpleNamespace(text=text)


def _make_response_with_parts(text: str):
    part = SimpleNamespace(text=text)
    return SimpleNamespace(parts=[part])


def test_send_message_happy_path_text_attribute():
    dummy_model = MagicMock()
    dummy_model.generate_content.return_value = _make_response_with_text("hello world")
    session = gs.ChatSession(model=dummy_model, history=[])

    out = gs.send_message(session, "hi")
    assert out == "hello world"
    assert session.history == [
        {"role": "user", "content": "hi"},
        {"role": "model", "content": "hello world"},
    ]


def test_send_message_happy_path_parts_attribute():
    dummy_model = MagicMock()
    dummy_model.generate_content.return_value = _make_response_with_parts("from parts")
    session = gs.ChatSession(model=dummy_model, history=[])

    out = gs.send_message(session, "hi")
    assert out == "from parts"
    assert session.history[-1] == {"role": "model", "content": "from parts"}