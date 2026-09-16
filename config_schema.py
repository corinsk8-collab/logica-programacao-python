"""Configuração centralizada e validação do Reunião IA"""

from dataclasses import dataclass
from typing import Optional
from exceptions import ConfigurationError


@dataclass
class AppConfig:
    """Configuração centralizada da aplicação com validação"""
    year: Optional[int] = None
    week: Optional[int] = None
    parte: Optional[str] = None
    provider: str = "auto"
    api_key: Optional[str] = None
    timeout: int = 30
    retry_attempts: int = 3
    log_level: str = "INFO"

    VALID_PARTES = {"0", "1", "1b", "2", "3", "4", "5", "6"}
    VALID_PROVIDERS = {"auto", "9router", "groq", "gemini", "meta", "openrouter", "together", "manual"}
    VALID_LOG_LEVELS = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}

    def validate(self) -> None:
        """Valida a configuração e lança ConfigurationError se inválida"""
        if self.year is not None:
            if not isinstance(self.year, int):
                raise ConfigurationError(f"year deve ser int, recebido: {type(self.year)}")
            if not (1900 <= self.year <= 2100):
                raise ConfigurationError(f"year inválido: {self.year}. Deve estar entre 1900 e 2100.")

        if self.week is not None:
            if not isinstance(self.week, int):
                raise ConfigurationError(f"week deve ser int, recebido: {type(self.week)}")
            if not (1 <= self.week <= 53):
                raise ConfigurationError(f"week inválida: {self.week}. Deve estar entre 1 e 53.")

        if self.parte is not None:
            if self.parte not in self.VALID_PARTES:
                raise ConfigurationError(f"parte inválida: {self.parte}. Opções: {self.VALID_PARTES}")

        if self.provider.lower() not in self.VALID_PROVIDERS:
            raise ConfigurationError(f"provider inválido: {self.provider}. Opções: {self.VALID_PROVIDERS}")

        if self.timeout <= 0:
            raise ConfigurationError(f"timeout deve ser > 0, recebido: {self.timeout}")

        if self.retry_attempts < 0:
            raise ConfigurationError(f"retry_attempts deve ser >= 0, recebido: {self.retry_attempts}")

        if self.log_level not in self.VALID_LOG_LEVELS:
            raise ConfigurationError(f"log_level inválido: {self.log_level}. Opções: {self.VALID_LOG_LEVELS}")

    def __post_init__(self):
        """Valida automaticamente após inicialização"""
        self.validate()
