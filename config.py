import os

BASE_URL = "https://wol.jw.org"
LANG_PATH = "/pt/wol"
WOL_SEGMENT = "r5/lp-t"  # Segmento WOL para reuniões (Vida e Ministério)
WOL_DOC_SEGMENT = "r5/lp-t"  # Segmento para documentos /wol/d/{segment}/{doc_id} (hoje igual a WOL_SEGMENT)
SENTINEL_DOC_ID = "2026445"  # Doc Sentinela sobre preparação/atencao
DEFAULT_TIMEOUT = 10  # segundos

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/122.0.0.0 Safari/537.36"
)

HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept-Language": "pt-BR,pt;q=0.9",
}

# 9Router Configuration (opcional - só necessário se usar provider "9router")
NINEROUTER_URL = os.getenv("NINEROUTER_URL", "http://localhost:20128")
NINEROUTER_KEY = os.getenv("NINEROUTER_KEY", "")
NINEROUTER_MODEL = os.getenv("NINEROUTER_MODEL", "kr/auto")

