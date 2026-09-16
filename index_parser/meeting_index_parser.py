# reuniao_ia/index_parser/meeting_index_parser.py

from bs4 import BeautifulSoup
from urllib.parse import urljoin
import requests
from config import HEADERS, DEFAULT_TIMEOUT, BASE_URL, WOL_DOC_SEGMENT

class MeetingIndexParser:
    BASE_URL = BASE_URL

    @classmethod
    def extract_article_url(cls, html_content: str, week_url: str) -> str:
        """
        Varre o HTML da página de reuniões da semana para encontrar o link
        do documento da 'Apostila Vida e Ministério'.
        """
        soup = BeautifulSoup(html_content, "html.parser")

        # O WOL costuma organizar os artigos em cards ou itens de lista com classes contendo 'card', 'item' ou 'publication'
        # Buscamos por links que contenham texto relevante ou apontem para a apostila 'mwb'
        links = soup.find_all("a", href=True)

        article_href = None
        for link in links:
            href = link['href']
            text = link.get_text().strip().lower()

            # Critérios de busca: link apontando para documento (/wol/d/{segment}/...)
            # e que pertença à apostila 'Vida e Ministério'
            if f"/wol/d/{WOL_DOC_SEGMENT}/" in href:
                # Verifica se o elemento ou seu contêiner menciona a apostila
                parent_text = link.parent.get_text().lower() if link.parent else ""
                if "vida e ministério" in text or "vida e ministério" in parent_text or "mwb" in href:
                    article_href = href
                    break

        if not article_href:
            # Fallback: se houver apenas um link /wol/d/ na página de reuniões, usamos ele
            doc_links = [l['href'] for l in links if f"/wol/d/{WOL_DOC_SEGMENT}/" in l['href']]
            if doc_links:
                article_href = doc_links[0]
            else:
                raise ValueError(f"Não foi possível localizar o link da Apostila Vida e Ministério na página: {week_url}")

        return urljoin(cls.BASE_URL, article_href)

    @classmethod
    def parse_meeting_card(cls, html_content: str) -> dict:
        """
        Extrai informações do card de reunião da semana.
        Retorna dicionário com doc_id, article_url e date_range.
        """
        soup = BeautifulSoup(html_content, "html.parser")

        # Título/data da semana
        header = soup.find("header")
        if header:
            h1 = header.find("h1")
            date_range = h1.get_text(" ", strip=True) if h1 else ""
        else:
            date_range = ""

        # Localiza o link da "Apostila Vida e Ministério"
        article_url = cls.extract_article_url(html_content, "")

        # Extrai o docId da URL (último segmento após /wol/d/{segment}/)
        doc_id = None
        if f"/wol/d/{WOL_DOC_SEGMENT}/" in article_url:
            parts = article_url.rstrip("/").split("/")
            if parts:
                doc_id = parts[-1]

        return {
            "doc_id": doc_id,
            "article_url": article_url,
            "date_range": date_range,
        }

    @classmethod
    def get_article_url(cls, week_url: str) -> str:
        """
        Alias para compatibilidade com o pipeline CLI.
        Busca a página de reuniões e retorna a URL do artigo.
        """
        # Faz a requisição da página de reuniões
        response = requests.get(week_url, headers=HEADERS, timeout=DEFAULT_TIMEOUT)
        response.encoding = 'utf-8'
        html_content = response.text

        # Usa parse_meeting_card para extrair o article_url
        result = cls.parse_meeting_card(html_content)
        return result["article_url"]
