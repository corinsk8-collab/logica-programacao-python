#!/usr/bin/env python3
"""Coleta fixtures HTML reais do WOL para Fase 5b — salva em tests/fixtures/.

Uso:
  python tools/collect_fixtures.py              # coleta 2026 w37,w38
  python tools/collect_fixtures.py 2026 36 37 38
  python tools/collect_fixtures.py --no-overwrite  # não sobrescreve existentes

Salva por semana:
  tests/fixtures/article_2026_w38.html   (artigo apostila)
  tests/fixtures/article_2026_w38.meta.json  (title, theme, sections/points counts, url)

Hit no WOL: 2 requests por semana (week_url + article_url). Respeita validação anti-bot do Fetcher.
"""
import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scraper.week_url_builder import WeekUrlBuilder
from scraper.fetcher import Fetcher
from index_parser.meeting_index_parser import MeetingIndexParser
from dom_parser.article_parser import ArticleParser

DEFAULT_WEEKS = [(2026, 37), (2026, 38), (2026, 36)]


def collect_one(year: int, week: int, fixtures_dir: Path, overwrite: bool) -> bool:
    article_path = fixtures_dir / f"article_{year}_w{week:02d}.html"
    meta_path = fixtures_dir / f"article_{year}_w{week:02d}.meta.json"

    if article_path.exists() and not overwrite:
        print(f"[SKIP] {year} w{week:02d} já existe: {article_path.name}")
        return True

    try:
        week_url = WeekUrlBuilder.build_url(year, week)
        print(f"[{year} w{week:02d}] week_url={week_url}")

        # Passa validate=False no índice? Não — queremos validação anti-bot também.
        week_html = Fetcher.fetch_html(week_url, validate=True)
        print(f"  week_html: {len(week_html)} chars")

        card = MeetingIndexParser.parse_meeting_card(week_html)
        article_url = card["article_url"]
        doc_id = card["doc_id"]
        print(f"  article_url={article_url} doc_id={doc_id}")

        article_html = Fetcher.fetch_html(article_url, validate=True)
        print(f"  article_html: {len(article_html)} chars")

        # Valida parse
        parsed = ArticleParser.parse_article(article_html, year, week, doc_id or "")
        sections = parsed.get("sections", [])
        total_points = sum(len(s.get("points", [])) for s in sections)
        print(f"  parse: {len(sections)} secoes, {total_points} pontos, title='{parsed.get('title','')[:60]}'")

        if total_points == 0:
            print(f"  [AVISO] 0 pontos — HTML pode ser bloqueio ou semana sem apostila")

        fixtures_dir.mkdir(parents=True, exist_ok=True)
        article_path.write_text(article_html, encoding="utf-8")
        meta = {
            "year": year,
            "week": week,
            "week_url": week_url,
            "article_url": article_url,
            "doc_id": doc_id,
            "date_range": card.get("date_range", ""),
            "title": parsed.get("title", ""),
            "theme": parsed.get("theme", ""),
            "sections": len(sections),
            "points": total_points,
            "section_names": [s.get("section_name") for s in sections],
            "html_chars": len(article_html),
        }
        meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"  salvo: {article_path.name} + {meta_path.name}")
        return True

    except Exception as e:
        print(f"  [ERRO] {year} w{week:02d}: {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    p = argparse.ArgumentParser(description="Coleta fixtures HTML do WOL")
    p.add_argument("pairs", nargs="*", help="anos e semanas em pares: 2026 37 2026 38 ... ou só semanas se ano omitido")
    p.add_argument("--year", type=int, default=None, help="ano único se passar só semanas")
    p.add_argument("--no-overwrite", action="store_true", help="não sobrescreve fixtures existentes")
    p.add_argument("--delay", type=float, default=1.0, help="delay entre semanas (s)")
    args = p.parse_args()

    fixtures_dir = ROOT / "tests" / "fixtures"

    weeks = []
    if args.pairs:
        # pares ano semana
        nums = [int(x) for x in args.pairs]
        if len(nums) % 2 == 1 and args.year is not None:
            weeks = [(args.year, w) for w in nums]
        elif len(nums) % 2 == 0:
            weeks = [(nums[i], nums[i + 1]) for i in range(0, len(nums), 2)]
        else:
            p.error("passe pares ano semana ou use --year com lista de semanas")
    else:
        weeks = DEFAULT_WEEKS

    ok = 0
    for i, (y, w) in enumerate(weeks):
        if i > 0 and args.delay > 0:
            time.sleep(args.delay)
        if collect_one(y, w, fixtures_dir, overwrite=not args.no_overwrite):
            ok += 1

    print(f"\nConcluído: {ok}/{len(weeks)} semanas OK. Fixtures em: {fixtures_dir}")
    if ok < len(weeks):
        sys.exit(1)


if __name__ == "__main__":
    main()
