# Módulo de validação pós-geração (Guardrails)
from typing import Any
from validators.source_validator import SourceValidator
from validators.pace_validator import PaceValidator

def validate_output(discurso: str, part: Any, ctx: Any) -> dict:
    """
    Executa validação completa de fontes e ritmo (sem barrar a geração).
    """
    source_res = SourceValidator.validate(discurso, ctx)
    pace_res = PaceValidator.validate(discurso, ctx.duracao_alvo_min if hasattr(ctx, "duracao_alvo_min") else None)

    avisos = source_res.get("avisos", []) + pace_res.get("avisos", [])
    ok = source_res.get("ok", True)  # Registro de apenas aviso por escolha do usuário

    return {
        "ok": ok,
        "avisos": avisos,
        "fonte_validacao": source_res,
        "ritmo_validacao": pace_res,
    }
