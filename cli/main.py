"""
CLI wrapper para Reunião IA — DEPRECADO

⚠️  DEPRECAÇÃO: Este módulo é um wrapper para compatibilidade com código antigo.
    Prefira usar `python orchestrator.py` ou `from orchestrator import Orchestrator` diretamente.

    Este arquivo será removido em v2.0. Veja orchestrator.py para a implementação principal.
"""

import sys
import os

# Adiciona a raiz do projeto (um nível acima de cli/) ao sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from orchestrator import Orchestrator, main


__all__ = ["Orchestrator", "main"]


if __name__ == "__main__":
    import warnings
    warnings.warn(
        "⚠️  cli/main.py está DEPRECADO. Use: python orchestrator.py --help",
        DeprecationWarning,
        stacklevel=2
    )
    main()
