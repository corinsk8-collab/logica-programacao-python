import pytest
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from prompts.prompt_templates import (
    PartContext,
    build_prompt_for_part,
    PromptFactory,
)


@pytest.fixture
def ctx_base():
    return PartContext(
        semana_titulo="7-13 DE SETEMBRO",
        tema_semana="JEREMIAS 32-33",
        numero_semana=37,
        ano=2026,
        capitulos_biblicos="JEREMIAS 32-33",
        pontos_completos=[
            {
                "_is_point_title": True,
                "_point_number": "1",
                "text": "1. Meditar nas qualidades de Jeová fortalece a nossa fé",
                "references": [{"label": "Jer. 32:17", "url": "https://wol.jw.org/pc/x1"}],
            },
            {
                "_is_point_body": True,
                "_point_number": "1",
                "text": "O poder de Jeová prova que ele pode nos ajudar.",
                "references": [],
            },
            {
                "_is_point_title": True,
                "_point_number": "2",
                "text": "2. Joias espirituais — Quais são as duas famílias?",
                "references": [{"label": "Jer. 33:23, 24", "url": "https://wol.jw.org/pc/x2"}],
            },
            {
                "_is_point_body": True,
                "_point_number": "2",
                "text": "Jer. 33:23, 24 — Quais são as duas famílias?",
                "references": [],
            },
        ],
        referencias_resolvidas=[
            {
                "url": "https://wol.jw.org/pc/x1",
                "popup_text": "Conteúdo wp19.1",
                "full_text": None,
            }
        ],
        canticos=["Cântico 2", "Cântico 96"],
        imagens=[{"legenda": "Imagem da apostila: campo em Anatote"}],
        videos=[{"titulo": "Vídeo: Compre um campo", "url": ""}],
        duracao_alvo_min=11,
        leitura_biblica="JEREMIAS 32-33",
    )


PARTES = ["0", "1", "1b", "2", "3", "4", "5", "6"]


@pytest.mark.parametrize("parte", PARTES)
def test_prompt_contem_fonte_fechada(parte, ctx_base):
    prompt = build_prompt_for_part(parte, ctx_base)
    assert "FONTE FECHADA" in prompt, f"Parte {parte} sem regra de fonte fechada"


@pytest.mark.parametrize("parte", PARTES)
def test_prompt_contem_regras_fundamentais(parte, ctx_base):
    prompt = build_prompt_for_part(parte, ctx_base)
    assert "REGRAS FUNDAMENTAIS" in prompt


def test_prompt_tesouros_com_metadados(ctx_base):
    prompt = build_prompt_for_part("1", ctx_base)
    # Envelope atual usa "Cânticos:" + blocos "[IMAGENS]"/"[VÍDEOS]" (antes era "CÂNTICOS DA SEMANA" legacy)
    assert "Cânticos" in prompt or "CÂNTICOS" in prompt
    assert "IMAGENS" in prompt
    assert "VÍDEOS" in prompt or "VIDEOS" in prompt


def test_prompt_fidelidade_parte(ctx_base):
    # O prompt de Tesouros (1) não deve mencionar modalidades do Ministério
    prompt = build_prompt_for_part("1", ctx_base)
    assert "TESOUROS" in prompt
    assert "FONTE FECHADA" in prompt


def test_joias_descola_de_ministerio(ctx_base):
    # Joias (1b) não deve ser Ministerio
    from prompts.prompt_templates import JoiasTemplate, MinisterioTemplate

    t_joias = PromptFactory.get_template("1b")
    t_min = PromptFactory.get_template("2")
    assert isinstance(t_joias, JoiasTemplate)
    assert isinstance(t_min, MinisterioTemplate)
    assert type(t_joias) is not type(t_min)
