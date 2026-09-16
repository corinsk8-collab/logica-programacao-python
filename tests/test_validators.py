import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from validators.source_validator import SourceValidator
from validators.pace_validator import PaceValidator
from prompts.prompt_templates import PartContext


def test_source_validator_detect_out_of_scope():
    ctx = PartContext(
        semana_titulo="",
        tema_semana="JER 32",
        pontos_completos=[
            {
                "text": "1. Ponto",
                "references": [{"label": "Jer. 32:17", "url": "https://wol.jw.org/pc/x"}],
                "_is_point_title": True,
                "_point_number": "1",
                "referencias": [{"label": "Jer. 32:17", "url": "https://wol.jw.org/pc/x"}],
                "references": [{"label": "Jer. 32:17", "url": "https://wol.jw.org/pc/x"}],
            }
        ],
        referencias_resolvidas=[{"url": "https://wol.jw.org/pc/x", "popup_text": "t"}],
    )
    discurso = "Conforme João 3:16 e Jeremias 32:17, ... cite também Romanos 8:28."
    res = SourceValidator.validate(discurso, ctx)
    assert "citacoes_fora" in res
    assert len(res["citacoes_fora"]) >= 1
    assert any("Jo" in c or "Romanos" in c for c in res["citacoes_fora"])


def test_pace_validator_long_text():
    discurso = " ".join(["palavra"] * 2000)
    res = PaceValidator.validate(discurso, 11)
    assert res["palavras"] == 2000
    assert res["ppm"] > 150
    assert not res["dentro_do_tempo"]

def test_pace_validator_ok():
    discurso = " ".join(["palavra"] * 1500)
    res = PaceValidator.validate(discurso, 11)
    assert res["dentro_do_tempo"]
