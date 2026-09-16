"""Fase 5b — Testes contra HTML real do WOL (fixtures offline).

Fixtures: tests/fixtures/article_YYYY_wWW.html + .meta.json
Gerados por: python tools/collect_fixtures.py

Se fixtures não existirem, os testes são SKIPPED (não falham) — rode o coletor primeiro.
Isso evita hit no WOL a cada pytest e protege contra bloqueio anti-bot.
"""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dom_parser.article_parser import ArticleParser

FIXTURES_DIR = Path(__file__).parent / "fixtures"

# Fallback para compatibilidade com fixtures antigos nomeados wW.html no root tests/
LEGACY_DIR = Path(__file__).parent


def _discover_fixtures():
    if FIXTURES_DIR.exists():
        htmls = sorted(FIXTURES_DIR.glob("article_*_w*.html"))
        if htmls:
            return htmls
    # legado: article_* no tests/
    return sorted(LEGACY_DIR.glob("article_*_w*.html"))


def _load_meta(html_path: Path) -> dict:
    meta_path = html_path.with_suffix(".meta.json")
    # tenta também .html -> .meta.json (article_2026_w38.html -> article_2026_w38.meta.json)
    if not meta_path.exists():
        meta_path = html_path.with_name(html_path.stem + ".meta.json")
    if meta_path.exists():
        return json.loads(meta_path.read_text(encoding="utf-8"))
    return {}


def _fixture_ids():
    return [p.stem for p in _discover_fixtures()]


@pytest.mark.parametrize("html_path", _discover_fixtures(), ids=_fixture_ids())
def test_fixture_parse_has_sections_and_points(html_path):
    html = html_path.read_text(encoding="utf-8")
    meta = _load_meta(html_path)

    year = meta.get("year", 2026)
    week = meta.get("week", 38)
    doc_id = meta.get("doc_id", html_path.stem)

    result = ArticleParser.parse_article(html, year, week, doc_id)

    # Contrato básico
    assert result["title"], f"title vazio em {html_path.name}"
    assert isinstance(result["sections"], list)
    assert len(result["sections"]) >= 2, f"esperado >=2 seções, veio {len(result['sections'])} em {html_path.name}"

    total_points = sum(len(s.get("points", [])) for s in result["sections"])
    assert total_points >= 3, f"esperado >=3 pontos no total, veio {total_points} em {html_path.name}"

    # Seções conhecidas devem aparecer (pelo menos 2 das 3)
    section_names = {s["section_name"] for s in result["sections"]}
    expected = {"TESOUROS DA PALAVRA DE DEUS", "FAÇA SEU MELHOR NO MINISTÉRIO", "NOSSA VIDA CRISTÃ"}
    assert len(section_names & expected) >= 2, f"seções {section_names} não batem com {expected}"

    # Cada ponto tem título e duração coerente
    for sec in result["sections"]:
        for pt in sec["points"]:
            assert pt.get("title"), f"ponto sem title em {html_path.name}: {pt}"
            assert isinstance(pt.get("body", []), list)
            # body não deve conter duplicatas
            body = pt.get("body", [])
            assert len(body) == len(set(body)), f"body duplicado em {html_path.name} ponto {pt.get('number')}: {body}"

    # Meta coerência (se existir)
    if meta:
        assert result["title"] == meta.get("title") or meta.get("title", "") in result["title"] or result["title"] in meta.get("title", ""), \
            f"title divergente do meta em {html_path.name}"


def test_fixtures_exist_or_skip():
    """Garante que o desenvolvedor saiba que precisa coletar fixtures."""
    fixtures = _discover_fixtures()
    if not fixtures:
        pytest.skip(
            "Nenhum fixture em tests/fixtures/article_*_w*.html. "
            "Rode: python tools/collect_fixtures.py  (ou: ! python tools/collect_fixtures.py)"
        )
    assert len(fixtures) >= 1


def test_parse_article_wrapper_div_regression():
    """Regressão Fase 3: WOL envolve pontos em div.pGroup — mock sintético."""
    html = """
    <html><body>
      <article>
        <h1>JEREMIAS 31</h1>
        <h2>TESOUROS DA PALAVRA DE DEUS</h2>
        <div class="pGroup">
          <h3><strong>1. Título A (10 min)</strong></h3>
          <p>Corpo A1</p>
          <p>Corpo A2</p>
        </div>
        <div class="pGroup">
          <h3><strong>2. Título B (5 min)</strong></h3>
          <p>Corpo B1</p>
        </div>
        <h2>FAÇA SEU MELHOR NO MINISTÉRIO</h2>
        <div class="pGroup">
          <h3><strong>3. Título C (4 min)</strong></h3>
          <p>Corpo C1</p>
        </div>
      </article>
    </body></html>
    """
    result = ArticleParser.parse_article(html, 2026, 38, "test")
    assert len(result["sections"]) == 2
    assert sum(len(s["points"]) for s in result["sections"]) == 3
    # Garante que div wrapper não duplicou body
    for sec in result["sections"]:
        for pt in sec["points"]:
            assert len(pt["body"]) == len(set(pt["body"]))
