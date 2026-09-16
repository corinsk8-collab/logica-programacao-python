"""Cache persistente para referências /pc/ — arquivo JSON com TTL"""

import json
import time
import hashlib
import logging
from pathlib import Path
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class ReferenceCache:
    """Cache de referências em arquivo com expiração (TTL)"""

    def __init__(self, cache_path: Optional[str] = None, ttl_seconds: int = 7 * 24 * 3600):
        """
        Args:
            cache_path: caminho do arquivo de cache (padrão: .cache/references.json ao lado deste arquivo)
            ttl_seconds: tempo de vida em segundos (padrão: 7 dias)
        """
        if cache_path is None:
            cache_path = Path(__file__).resolve().parent / ".cache" / "references.json"
        self.path = Path(cache_path)
        self.ttl = ttl_seconds
        self._data: Dict[str, Dict[str, Any]] = {}
        self._load()

    def _key(self, url: str, ref_label: Optional[str] = None) -> str:
        raw = f"{url}::{ref_label or ''}"
        return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]

    def _load(self) -> None:
        if not self.path.exists():
            return
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                payload = json.load(f)
            now = time.time()
            # mantém só entradas dentro do TTL
            self._data = {
                k: v for k, v in payload.items()
                if now - v.get("_ts", 0) < self.ttl
            }
            logger.debug(f"Cache carregado: {len(self._data)} entradas válidas de {self.path}")
        except Exception as e:
            logger.warning(f"Cache não pôde ser carregado ({self.path}): {e}")
            self._data = {}

    def _save(self) -> None:
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(".tmp")
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self._data, f, ensure_ascii=False, indent=2)
            tmp.replace(self.path)
        except Exception as e:
            logger.warning(f"Cache não pôde ser salvo ({self.path}): {e}")

    def get(self, url: str, ref_label: Optional[str] = None) -> Optional[Dict[str, Any]]:
        k = self._key(url, ref_label)
        entry = self._data.get(k)
        if entry is None:
            return None
        if time.time() - entry.get("_ts", 0) >= self.ttl:
            self._data.pop(k, None)
            return None
        logger.debug(f"Cache hit: {url} [{ref_label}]")
        # retorna cópia sem _ts/_key internos
        out = {kk: vv for kk, vv in entry.items() if not kk.startswith("_")}
        return out

    def set(self, url: str, ref_label: Optional[str], value: Dict[str, Any]) -> None:
        k = self._key(url, ref_label)
        stored = dict(value)
        stored["_ts"] = time.time()
        stored["_key"] = k
        self._data[k] = stored
        self._save()
        logger.debug(f"Cache set: {url} [{ref_label}]")

    def clear(self) -> None:
        self._data = {}
        try:
            if self.path.exists():
                self.path.unlink()
        except Exception:
            pass
