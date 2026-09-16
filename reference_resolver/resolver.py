import requests
import re
import logging
from typing import Optional
from reference_resolver.paragraph_locator import ParagraphLocator
from config import HEADERS, DEFAULT_TIMEOUT

logger = logging.getLogger(__name__)


class ReferenceResolver:
    HEADERS = HEADERS


    @classmethod
    def resolve_reference(cls, url: str, ref_label: Optional[str] = None) -> dict:
        """
        Resolve referência: tenta popup /pc/ primeiro, depois busca conteúdo completo.
        Se ref_label contiver 'par. X', tenta extrair parágrafo específico.
        Utiliza cache persistente quando disponível.
        """
        # Tenta recuperar do cache persistente
        try:
            from reference_cache import ReferenceCache
            cache = ReferenceCache()
            cached = cache.get(url, ref_label)
            if cached:
                return cached
        except Exception as ce:
            logger.debug(f"Falha ao ler cache persistente: {ce}")

        try:
            response = requests.get(url, headers=cls.HEADERS, timeout=DEFAULT_TIMEOUT)
            if response.status_code != 200:
                return {"url": url, "popup_text": None, "full_text": None, "error": f"HTTP {response.status_code}"}

            # Tenta parágrafo específico quando há label com número de parágrafo
            if ref_label and ParagraphLocator.PAR_NUM_PATTERN.search(ref_label):
                popup_text = ParagraphLocator.extract_paragraph(response.text, ref_label)
            else:
                popup_text = ParagraphLocator.extract_popup_text(response.text)

            # Se for publicação Watchtower/Despertai, tenta buscar conteúdo completo
            full_text = None
            if cls._is_watchtower_article(url):
                full_text = cls._fetch_publication_content(response.text, url)

            result = {
                "url": url,
                "popup_text": popup_text,
                "full_text": full_text,
                "error": None,
                "ref_label": ref_label,
            }

            if popup_text or full_text:
                pass  # result já foi montado acima
            else:
                result = {"url": url, "popup_text": None, "full_text": None, "error": "Conteúdo não localizado", "ref_label": ref_label}

            # Tenta salvar no cache persistente se disponível
            try:
                from reference_cache import ReferenceCache
                cache = ReferenceCache()
                cache.set(url, ref_label, result)
            except Exception as ce:
                logger.debug(f"Não foi possível salvar no cache persistente: {ce}")

            return result

        except Exception as e:
            logger.warning(f"Erro ao resolver referência {url}: {e}")
            return {"url": url, "popup_text": None, "full_text": None, "error": str(e), "ref_label": ref_label}

    @classmethod
    def _is_watchtower_article(cls, url: str) -> bool:
        r"""
        Verifica se é artigo da Sentinela/Despertai buscando códigos de publicação
        nos últimos segmentos do path (ex: /wp\d+, /w\d+, /g\d+-xxxx).

        Usa regex ancorado no segmento de publicação (após o idioma), não substring solta.
        O segmento de publicação é tipicamente: wp123, w24, g2023-1, etc.
        """
        import re
        from urllib.parse import urlparse

        try:
            path = urlparse(url).path.rstrip("/")
            segments = [s for s in path.split("/") if s]

            # Procura nos últimos 2 segmentos (código da publicação + ID do artigo)
            # Ex: /wol/pc/pt/w2024-03/1 -> w2024-03 (sentinela)
            #     /wol/pc/pt/nwtsty/doc -> nwtsty (não sentinela)
            #     /wol/bc/pt/40/38/10  -> puramente bíblico (não sentinela)
            for seg in segments[-2:]:
                # Sentinela: wp\d+ ou w\d+ (ex: wp2024, w24, w202403)
                # Despertai: g\d+ (ex: g22-05)
                # Nota: regex é ^ ancorado, não in url
                if re.match(r"^(wp|w|g)\d+(-\d+)?$", seg, re.IGNORECASE):
                    return True
            return False
        except Exception:
            # Falha ao parsear URL → conserva (não prejudica fail-safe)
            return False

    @classmethod
    def _fetch_publication_content(cls, html: str, base_url: str) -> str:
        """Tenta extrair conteúdo completo do artigo da Sentinela/Despertai"""
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html, "html.parser")

            # Tenta encontrar o artigo principal
            article = soup.find("article") or soup.find("main") or soup.find("div", class_=re.compile(r"body|content|article"))
            if not article:
                article = soup.find("body")

            if not article:
                return None

            # Remove navegação, header, footer, scripts
            for tag in article.find_all(["nav", "header", "footer", "script", "style", "aside", "nav", "menu"]):
                tag.decompose()

            # Extrai texto dos parágrafos
            paragraphs = []
            for elem in article.find_all(["p", "h2", "h3", "li", "blockquote"]):
                text = elem.get_text(" ", strip=True)
                if text and len(text) > 30:
                    text = text.replace("Sua resposta", "").strip()
                    if not any(skip in text.lower() for skip in ["compartilhar", "preferências", "copyright", "termos de uso", "política de privacidade", "jw.org", "login", "sair"]):
                        paragraphs.append(text)

            full_text = " ".join(paragraphs)
            return full_text[:8000] if full_text else None

        except Exception as e:
            logger.warning(f"Erro ao extrair conteúdo da publicação {base_url}: {e}")
            return None

    @classmethod
    def resolve_batch(cls, urls: list) -> list:
        """Resolve múltiplas URLs em lote"""
        return [cls.resolve_reference(url) for url in urls]
