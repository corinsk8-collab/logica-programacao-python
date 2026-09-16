import pytest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from scraper.week_url_builder import WeekUrlBuilder
from index_parser.meeting_index_parser import MeetingIndexParser
from dom_parser.article_parser import ArticleParser
from scraper.fetcher import Fetcher
from exceptions import APIError
from bs4 import BeautifulSoup


def test_week_url_builder():
    url = WeekUrlBuilder.build_url(2026, 36)
    assert url == "https://wol.jw.org/pt/wol/meetings/r5/lp-t/2026/36"


def test_meeting_index_parser_mock():
    mock_html = '''
    <html>
        <body>
            <header><h1>31 de agosto–6 de setembro</h1></header>
            <div class="meeting-card">
                <a href="/pt/wol/d/r5/lp-t/202026249">Apostila Vida e Ministério — 2026</a>
            </div>
        </body>
    </html>
    '''
    result = MeetingIndexParser.parse_meeting_card(mock_html)
    assert result["doc_id"] == "202026249"
    assert result["article_url"] == "https://wol.jw.org/pt/wol/d/r5/lp-t/202026249"
    assert "31 de agosto–6 de setembro" in result["date_range"]


def test_article_parser_mock():
    mock_article_html = '''
    <html>
        <body>
            <div class="article">
                <header>
                    <h1 class="title">JEREMIAS 31</h1>
                    <h2 class="st">31 DE AGOSTO–6 DE SETEMBRO</h2>
                </header>
                <h2>TESOUROS DA PALAVRA DE DEUS</h2>
                <h3><strong>1. "Farei . . . um novo pacto" (10 min)</strong> <a href="/pt/wol/bc/r5/lp-t/40/31/31">Jer. 31:31</a></h3>
                <p>Corpo do ponto 1</p>
                <h3><strong>2. Joias espirituais (10 min)</strong></h3>
                <p>Corpo do ponto 2</p>
                <h2>FAÇA SEU MELHOR NO MINISTÉRIO</h2>
                <h3><strong>3. Leitura da Bíblia (4 min)</strong></h3>
                <p>Corpo do ponto 3</p>
            </div>
        </body>
    </html>
    '''
    meeting = ArticleParser.parse_article(mock_article_html, 2026, 36, "202026249")
    assert meeting["theme"] == "JEREMIAS 31"
    assert meeting["year"] == 2026
    assert meeting["week"] == 36
    assert len(meeting["sections"]) == 2
    assert meeting["sections"][0]["section_name"] == "TESOUROS DA PALAVRA DE DEUS"
    assert len(meeting["sections"][0]["points"]) == 2
    assert meeting["sections"][0]["points"][0]["duration_minutes"] == 10


# Testes para Fase 4 — Validação Anti-bot
def test_fetcher_validate_response_accepts_valid_html():
    """Validação passa com HTML normal"""
    valid_html = '''
    <html>
        <body>
            <article>
                <h2>TESOUROS DA PALAVRA DE DEUS</h2>
                <h3><strong>1. Título (10 min)</strong></h3>
                <p>Conteúdo normal</p>
            </article>
        </body>
    </html>
    '''
    # Deve passar sem levantar exceção
    Fetcher._validate_response(valid_html, "https://wol.jw.org/pt/wol/...")


def test_fetcher_validate_response_detects_javascript_disabled():
    """Validação detecta 'JavaScript is disabled'"""
    blocked_html = '''
    <html>
        <body>
            <article>
                <h1>Verificação de Segurança</h1>
                <p>JavaScript is disabled. Please enable JavaScript.</p>
            </article>
        </body>
    </html>
    '''
    with pytest.raises(APIError, match="javascript is disabled"):
        Fetcher._validate_response(blocked_html, "https://wol.jw.org/...")


def test_fetcher_validate_response_detects_small_response():
    """Validação detecta resposta muito pequena sem assinatura WOL"""
    small_html = "<html><body><p>Error</p></body></html>"

    with pytest.raises(APIError, match="muito pequena"):
        Fetcher._validate_response(small_html, "https://wol.jw.org/...")


def test_fetcher_validate_response_accepts_small_with_signature():
    """Validação aceita resposta pequena COM assinatura WOL"""
    small_but_valid = "<html><article><h2>TESOUROS DA PALAVRA DE DEUS</h2></article></html>"

    # Deve passar sem exceção (tem <article>)
    Fetcher._validate_response(small_but_valid, "https://wol.jw.org/...")


def test_fetcher_validate_response_detects_rate_limit():
    """Validação detecta 'too many requests'"""
    rate_limit_html = '''
    <html>
        <body>
            <article>
                <h1>429 Too Many Requests</h1>
                <p>Rate limit exceeded</p>
            </article>
        </body>
    </html>
    '''
    with pytest.raises(APIError, match="too many requests|rate limit"):
        Fetcher._validate_response(rate_limit_html, "https://wol.jw.org/...")
