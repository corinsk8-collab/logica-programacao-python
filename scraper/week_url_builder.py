# reuniao_ia/scraper/week_url_builder.py

from config import BASE_URL, LANG_PATH, WOL_SEGMENT


class WeekUrlBuilder:
    BASE_URL = BASE_URL + LANG_PATH

    @classmethod
    def build_url(cls, ano: int, semana: int) -> str:
        """
        Gera a URL da semana no formato do WOL.
        Exemplo: https://wol.jw.org/pt/wol/meetings/r5/lp-t/2026/36
        """
        cls.validate(ano, semana)
        return f"{cls.BASE_URL}/meetings/{WOL_SEGMENT}/{ano}/{semana}"

    @classmethod
    def validate(cls, ano: int, semana: int) -> None:
        """Valida ano e semana, lança ConfigurationError se inválidos"""
        # Import local para evitar ciclo
        try:
            from exceptions import ConfigurationError
        except ImportError:
            ConfigurationError = ValueError  # fallback se exceptions não disponível

        if not isinstance(ano, int):
            raise ConfigurationError(f"ano deve ser int, recebido: {type(ano).__name__} ({ano!r})")
        if not (1900 <= ano <= 2100):
            raise ConfigurationError(f"ano inválido: {ano}. Deve estar entre 1900 e 2100.")
        if not isinstance(semana, int):
            raise ConfigurationError(f"semana deve ser int, recebido: {type(semana).__name__} ({semana!r})")
        if not (1 <= semana <= 53):
            raise ConfigurationError(f"semana inválida: {semana}. Deve estar entre 1 e 53.")