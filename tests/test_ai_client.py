"""Testes para AIClient e AIProviders"""

import os
import sys
import pytest
from unittest.mock import MagicMock, patch

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from ai_client import AIClient, PromptOnlyProvider, create_ai_client
from exceptions import ConfigurationError, APIError


def test_prompt_only_provider():
    provider = PromptOnlyProvider()
    assert provider.name == "Manual (Prompt Only)"
    res = provider.generate("Test prompt")
    assert "MODO MANUAL" in res
    assert "Test prompt" in res


def test_ai_client_manual_fallback():
    client = AIClient("manual")
    assert client.provider_name == "manual"
    res = client.generate_preparation("Prompt de teste")
    assert "MODO MANUAL" in res


def test_ai_client_unknown_provider():
    with pytest.raises(ConfigurationError, match="Provedor desconhecido"):
        AIClient("provider_inexistente")


def test_ai_client_missing_key():
    with patch.dict("os.environ", {}, clear=True):
        with pytest.raises(ConfigurationError, match="API key não encontrada"):
            AIClient("groq", api_key=None)


def test_create_ai_client_fallback_to_manual():
    with patch.dict("os.environ", {}, clear=True):
        client = create_ai_client("groq")
        assert client is not None
        assert client.provider_name == "manual"


def test_list_providers():
    providers = AIClient.list_providers()
    assert "groq" in providers
    assert "gemini" in providers
    assert "9router" in providers
    assert providers["groq"]["env"] == "GROQ_API_KEY"
