"""Exceções customizadas do Reunião IA"""


class ReuniaioError(Exception):
    """Exceção base do projeto"""
    pass


class ConfigurationError(ReuniaioError):
    """Erro de configuração (ano/semana/parte inválidos, chave não encontrada, etc)"""
    pass


class ValidationError(ReuniaioError):
    """Erro de validação de dados"""
    pass


class APIError(ReuniaioError):
    """Erro ao comunicar com provedor de IA ou jw.org"""
    pass


class ParsingError(ReuniaioError):
    """Erro ao fazer parse de HTML ou estrutura esperada"""
    pass


class PDFGenerationError(ReuniaioError):
    """Erro ao gerar PDF"""
    pass
