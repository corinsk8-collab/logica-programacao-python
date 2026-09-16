import sys
sys.path.insert(0, '.')

from orchestrator import Orchestrator
from types import SimpleNamespace

orch = Orchestrator()

from scraper.week_url_builder import WeekUrlBuilder
from index_parser.meeting_index_parser import MeetingIndexParser
from dom_parser.article_parser import ArticleParser
import requests

week_url = WeekUrlBuilder.build_url(2026, 37)
article_url = MeetingIndexParser.get_article_url(week_url)
resp = requests.get(article_url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=30)
resp.encoding = 'utf-8'

from dom_parser.article_parser import ArticleParser
raw = ArticleParser.parse_article(resp.text, 2026, 37, '202026252')

parts = orch._extract_parts(raw)
part = next(p for p in parts if p.numero == '1')

print('Part:', part.nome)
print('Itens count:', len(part.itens))
for i, item in enumerate(part.itens):
    print('Item {}: keys={}'.format(i, list(item.keys())))
    if '_is_point_title' in item:
        print('  -> title: {}'.format(item.get('text', '')[:50]))
    if '_is_point_body' in item:
        print('  -> body: {}'.format(item.get('text', '')[:50]))