"""Teste do loop interativo do main — sem rede, só valida o fluxo do menu"""

import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from unittest.mock import patch, MagicMock
from orchestrator import main


def test_main_loop_volta_ao_menu():
    """Sem --parte: após concluir uma parte e responder 's', volta ao menu (chama run 2x)"""
    fake_result = {
        "meta": {"year": 2026, "week": 38, "parte": "Tesouros", "tema": "T", "titulo": "T", "prompt_version": "abc"},
        "discurso_gerado": "x" * 10,
        "pdf_file": None,
    }

    with patch("orchestrator.requests.head") as mock_head, \
         patch("orchestrator.Orchestrator") as MockOrch, \
         patch("builtins.input", side_effect=["s", "n"]) as mock_input:

        mock_head.return_value = MagicMock(status_code=200)
        inst = MockOrch.return_value
        inst.run.return_value = fake_result

        sys.argv = ["orchestrator.py"]
        # main() deve fazer loop: run chamado 2x (1a parte + 2a parte), depois sair sem sys.exit(1)
        try:
            main()
        except SystemExit as e:
            assert e.code in (0, None), f"main saiu com erro {e.code}"

        assert inst.run.call_count == 2
        assert mock_input.call_count == 2


def test_main_single_shot_com_parte():
    """Com --parte: executa uma vez e sai, sem perguntar 'outra parte?'"""
    fake_result = {
        "meta": {"year": 2026, "week": 38, "parte": "Tesouros", "tema": "T", "titulo": "T", "prompt_version": "abc"},
        "discurso_gerado": "x" * 10,
    }

    with patch("orchestrator.requests.head") as mock_head, \
         patch("orchestrator.Orchestrator") as MockOrch:

        mock_head.return_value = MagicMock(status_code=200)
        inst = MockOrch.return_value
        inst.run.return_value = fake_result

        sys.argv = ["orchestrator.py", "--parte", "1", "--year", "2026", "--week", "38"]

        try:
            main()
        except SystemExit as e:
            assert e.code in (0, None)

        assert inst.run.call_count == 1
