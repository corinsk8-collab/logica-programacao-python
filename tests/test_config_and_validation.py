"""Testes para AppConfig, validações e retry"""

import os
import sys
import pytest
import requests

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from config_schema import AppConfig
from exceptions import ConfigurationError
from scraper.week_url_builder import WeekUrlBuilder
from retry_utils import retry_with_backoff


def test_app_config_valid():
    cfg = AppConfig(year=2026, week=37, parte="1", provider="groq")
    assert cfg.year == 2026
    assert cfg.week == 37
    assert cfg.parte == "1"
    assert cfg.provider == "groq"


def test_app_config_invalid_year():
    with pytest.raises(ConfigurationError, match="year inválido"):
        AppConfig(year=1899)

    with pytest.raises(ConfigurationError, match="year inválido"):
        AppConfig(year=2101)


def test_app_config_invalid_week():
    with pytest.raises(ConfigurationError, match="week inválida"):
        AppConfig(week=0)

    with pytest.raises(ConfigurationError, match="week inválida"):
        AppConfig(week=54)


def test_app_config_invalid_parte():
    with pytest.raises(ConfigurationError, match="parte inválida"):
        AppConfig(parte="99")


def test_week_url_builder_validation():
    url = WeekUrlBuilder.build_url(2026, 37)
    assert url == "https://wol.jw.org/pt/wol/meetings/r5/lp-t/2026/37"

    with pytest.raises(ConfigurationError):
        WeekUrlBuilder.build_url(1850, 10)

    with pytest.raises(ConfigurationError):
        WeekUrlBuilder.build_url(2026, 60)


def test_retry_decorator_success():
    call_count = 0

    @retry_with_backoff(max_attempts=3, initial_delay=0.01)
    def flaky_func():
        nonlocal call_count
        call_count += 1
        if call_count < 2:
            raise requests.RequestException("Erro temporário")
        return "sucesso"

    res = flaky_func()
    assert res == "sucesso"
    assert call_count == 2


def test_retry_decorator_exhausted():
    call_count = 0

    @retry_with_backoff(max_attempts=3, initial_delay=0.01)
    def failing_func():
        nonlocal call_count
        call_count += 1
        raise requests.RequestException("Falha persistente")

    with pytest.raises(requests.RequestException):
        failing_func()

    assert call_count == 3
