import sys
sys.path.insert(0, '.')

from scraper.week_url_builder import WeekUrlBuilder
from index_parser.meeting_index_parser import MeetingIndexParser
from dom_parser.article_parser import ArticleParser
import requests

week_url = WeekUrlBuilder.build_url(2026, 37)
article_url = MeetingIndexParser.get_article_url(week_url)
resp = requests.get(article_url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=30)
resp.encoding = 'utf-8'

from orchestrator import Orchestrator
orch = Orchestrator()
raw = ArticleParser.parse_article(resp.text, 2026, 37, article_url.split('/')[-1])

parts = orch._extract_parts(raw)
print('Parts:', [p.nome for p in parts])

part = next(p for p in parts if p.numero == '1')
print('Part 1 itens count:', len(part.itens))
for i, item in enumerate(part.itens[:5]):
    print('  Item {}: keys={}'.format(i, list(item.keys())))
    if '_is_point_title' in item:
        print('  -> title: {}'.format(item.get('text', '')[:50]))
    if '_is_point_body' in item:
        print('  -> body: {}'.format(item.get('text', '')[:50]))