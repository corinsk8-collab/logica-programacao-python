"""Configuração centralizada de logging do Reunião IA"""

import logging
import sys
from pathlib import Path


def setup_logging(level: str = "INFO", log_file: bool = True) -> logging.Logger:
    """
    Configura logging com níveis, formatação e arquivo de saída.

    Args:
        level: Nível de logging (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Se True, salva logs também em reuniao_ia.log

    Returns:
        Logger configurado
    """
    # Converter string para constante de logging
    numeric_level = getattr(logging, level.upper(), logging.INFO)

    # Formato de log: timestamp - nome do módulo - nível - mensagem
    fmt = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    formatter = logging.Formatter(fmt, datefmt="%Y-%m-%d %H:%M:%S")

    # Logger raiz
    root_logger = logging.getLogger()
    root_logger.setLevel(numeric_level)

    # Limpar handlers existentes (evitar duplicação)
    root_logger.handlers = []

    # Handler para console (stdout)
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(numeric_level)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

    # Handler para arquivo (opcional)
    if log_file:
        log_path = Path(__file__).resolve().parent / "reuniao_ia.log"
        try:
            file_handler = logging.FileHandler(log_path, encoding="utf-8")
            file_handler.setLevel(numeric_level)
            file_handler.setFormatter(formatter)
            root_logger.addHandler(file_handler)
        except Exception as e:
            root_logger.warning(f"Não foi possível criar arquivo de log em {log_path}: {e}")

    return root_logger
