# reuniao_ia/scraper/fetcher.py

import requests
import logging
from retry_utils import retry_with_backoff
from config import HEADERS, DEFAULT_TIMEOUT

logger = logging.getLogger(__name__)


class Fetcher:
    """Camada de scraping com retry automático, backoff exponencial e validação anti-bot"""

    HEADERS = HEADERS

    @classmethod
    @retry_with_backoff(max_attempts=3, initial_delay=1.0, backoff_factor=2.0)
    def fetch_html(cls, url: str, validate: bool = True) -> str:
        """
        Busca conteúdo HTML de uma URL com retry automático, backoff exponencial e validação.

        Args:
            url: URL a buscar
            validate: Se True, valida se a resposta não é página de bloqueio anti-bot

        Returns:
            str: Conteúdo HTML da página validado

        Raises:
            APIError: Se resposta parece ser bloqueio anti-bot
            requests.RequestException: Se falhar após todas as tentativas
        """
        response = requests.get(url, headers=cls.HEADERS, timeout=DEFAULT_TIMEOUT)
        response.raise_for_status()
        response.encoding = 'utf-8'
        html = response.text

        if validate:
            cls._validate_response(html, url)

        return html

    @classmethod
    def _validate_response(cls, html: str, url: str) -> None:
        """
        Valida se HTML não é página de bloqueio anti-bot do WOL.

        Levanta APIError se:
        - Resposta muito pequena (< 1KB) sem assinatura WOL
        - Contém palavras-chave de bloqueio/erro

        Args:
            html: Conteúdo HTML a validar
            url: URL de origem (para mensagem de erro)

        Raises:
            APIError: Se parecer ser bloqueio anti-bot
        """
        from exceptions import APIError

        # Tamanho suspeito (bloqueios WOL são tipicamente < 5KB)
        if len(html) < 1000:
            # Verificar se tem assinatura WOL normal (<article>, <main>, <h2>, etc)
            if not any(sig in html for sig in ["<article>", "<main>", "<h2>", "wol.jw.org"]):
                raise APIError(
                    f"Resposta muito pequena ({len(html)} bytes) e sem assinatura esperada. "
                    f"Possível bloqueio anti-bot em {url}"
                )

        # Palavras-chave de bloqueio/erro
        html_lower = html.lower()
        block_keywords = [
            "javascript is disabled",
            "javascript é necessário",
            "javascript required",
            "verificação de segurança",
            "security check",
            "blocked",
            "access denied",
            "too many requests",
            "rate limit",
            "429",
            "cloudflare",
        ]

        for keyword in block_keywords:
            if keyword in html_lower:
                raise APIError(
                    f"Página de bloqueio detectada: '{keyword}' encontrado. "
                    f"Possível rate limit ou verificação de segurança do WOL em {url}"
                )

