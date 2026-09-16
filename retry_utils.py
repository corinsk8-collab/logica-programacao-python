"""Utilitários de retry com exponential backoff para requisições HTTP"""

import time
import logging
from functools import wraps
from typing import Callable, Any, Type, Tuple
import requests

logger = logging.getLogger(__name__)


def retry_with_backoff(
    max_attempts: int = 3,
    initial_delay: float = 1.0,
    max_delay: float = 60.0,
    backoff_factor: float = 2.0,
    exceptions: Tuple[Type[Exception], ...] = (requests.RequestException,)
) -> Callable:
    """
    Decorator para retry com exponential backoff.

    Args:
        max_attempts: Número máximo de tentativas (padrão: 3)
        initial_delay: Delay inicial em segundos (padrão: 1.0)
        max_delay: Delay máximo em segundos (padrão: 60.0)
        backoff_factor: Multiplicador de delay a cada tentativa (padrão: 2.0)
        exceptions: Tupla de exceções a tratar (padrão: requests.RequestException)

    Example:
        @retry_with_backoff(max_attempts=3, initial_delay=1.0)
        def fetch_url(url):
            return requests.get(url).text
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            delay = initial_delay
            last_exception = None

            for attempt in range(1, max_attempts + 1):
                try:
                    logger.debug(f"Tentativa {attempt}/{max_attempts} de {func.__name__}")
                    result = func(*args, **kwargs)
                    if attempt > 1:
                        logger.info(f"{func.__name__} bem-sucedido na tentativa {attempt}")
                    return result
                except exceptions as e:
                    last_exception = e
                    if attempt < max_attempts:
                        wait_time = min(delay, max_delay)
                        logger.warning(
                            f"{func.__name__} falhou (tentativa {attempt}/{max_attempts}): {type(e).__name__}. "
                            f"Aguardando {wait_time:.1f}s antes de retry..."
                        )
                        time.sleep(wait_time)
                        delay *= backoff_factor
                    else:
                        logger.error(
                            f"{func.__name__} falhou em todas as {max_attempts} tentativas. "
                            f"Última exceção: {type(last_exception).__name__}: {last_exception}"
                        )

            if last_exception:
                raise last_exception
            raise RuntimeError(f"{func.__name__} falhou sem exceção clara")

        return wrapper
    return decorator
