from scraper.week_url_builder import WeekUrlBuilder
from index_parser.meeting_index_parser import MeetingIndexParser
import requests
from bs4 import BeautifulSoup
import re

week_url = WeekUrlBuilder.build_url(2026, 36)
article_url = MeetingIndexParser.get_article_url(week_url)

resp = requests.get(article_url, headers={'User-Agent': 'Mozilla/5.0'}, timeout=30)
resp.encoding = 'utf-8'

soup = BeautifulSoup(resp.text, 'html.parser')
article = soup.find('article') or soup.find('main') or soup.find('body')

DISCARD_TERMS = ["PORTUGUÊS (BRASIL)", "COMPARTILHAR", "PREFERÊNCIAS", "COPYRIGHT", "TERMOS DE USO", "POLÍTICA DE PRIVACIDADE", "CONFIGURAÇÕES DE PRIVACIDADE", "JW.ORG", "LOGIN", "SAIR", "PUBLICAÇÕES EM PORTUGUÊS"]

def clean_text(t):
    return t.replace("Sua resposta", "").strip()

def is_discard(t):
    return any(term in t.upper() for term in DISCARD_TERMS)

def is_discard_elem(elem):
    text = clean_text(elem.get_text(" ", strip=True))
    return is_discard(text)

def get_text_content(elem):
    return clean_text(elem.get_text(" ", strip=True))

DURATION_ONLY_PATTERN = re.compile(r"^\(\s*(\d+)\s*min\s*\)\s*$")
DURATION_START_PATTERN = re.compile(r"^\(\s*(\d+)\s*min\s*\)\s+(.+)$")

def is_duration_only(text):
    return bool(DURATION_ONLY_PATTERN.match(text.strip()))

def extract_duration_from_start(text):
    match = DURATION_START_PATTERN.match(text.strip())
    if match:
        return int(match.group(1)), match.group(2).strip()
    return None, text

section_names = ["TESOUROS DA PALAVRA DE DEUS", "FAÇA SEU MELHOR NO MINISTÉRIO", "NOSSA VIDA CRISTÃ"]
def is_section_header(t):
    return any(sec in t.upper() for sec in ["TESOUROS", "FAÇA SEU MELHOR", "NOSSA VIDA CRISTÃ"])

current_section = None
current_point = None

for elem in article.find_all(["h2", "h3", "p", "li", "div"]):
    if is_discard_elem(elem):
        continue

    text = get_text_content(elem)
    if not text:
        continue

    text_upper = text.upper()

    if any(sec in text_upper for sec in ["TESOUROS", "FAÇA SEU MELHOR", "NOSSA VIDA CRISTÃ"]):
        print(f"SECTION HEADER: {text[:80]}")
        continue

    if elem.name == "h3" and elem.find("strong"):
        strong_text = clean_text(elem.find("strong").get_text())
        if re.match(r"^\d+\.", strong_text):
            if current_point:
                print(f"  Finalizando: {current_point['title'][:40]} - Body count: {len(current_point['body'])}")
            
            strong_text = clean_text(elem.find("strong").get_text())
            m = re.match(r"^(\d+)\s*[.\-–—)]\s*(.+)$", strong_text)
            if m:
                numero = m.group(1)
                resto = m.group(2).strip()
                dur_match = re.match(r"^\(\s*(\d+)\s*min\s*\)\s+(.+)$", resto)
                duracao = 0
                if dur_match:
                    duracao = int(dur_match.group(1))
                    resto = dur_match.group(2).strip()
                else:
                    duracao = 0
                titulo = re.sub(r"^\W+|\W+$", "", resto).strip()
                current_point = {
                    "number": numero,
                    "title": titulo,
                    "duration_minutes": duracao,
                    "references": [],
                    "body": []
                }
                print(f"POINT: {numero} - {titulo} ({duracao} min)")
            continue

    if not current_point:
        continue

    elem_text = clean_text(elem.get_text(" ", strip=True))

    # Duração isolada
    if re.match(r"^\(\s*(\d+)\s*min\s*\)\s*$", elem_text.strip()):
        print(f"  DURATION ONLY: {elem_text}")
        continue

    # Extrai duração do início
    dur_match = re.match(r"^\(\s*(\d+)\s*min\s*\)\s+(.+)$", elem_text.strip())
    if dur_match:
        duracao = int(dur_match.group(1))
        elem_text = dur_match.group(2).strip()
        if current_point["duration_minutes"] == 0:
            current_point["duration_minutes"] = duracao
        print(f"  DURATION + BODY: {elem_text[:80]}")

    if elem_text == current_point["title"]:
        continue

    if elem.name in ["p", "li", "div"] and elem_text:
        if elem_text != current_point["title"]:
            current_point["body"].append(elem_text)
            print(f"  BODY ADDED ({elem.name}): {elem_text[:80]}")