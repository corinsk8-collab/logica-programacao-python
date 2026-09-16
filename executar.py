#!/usr/bin/env python3
import subprocess
import sys
import os
import platform
from pathlib import Path

# Detectar diretório do script
script_dir = Path(__file__).resolve().parent
os.chdir(script_dir)

# Construir caminho do Python no venv (multiplataforma)
if platform.system() == "Windows":
    venv_python = script_dir / "venv" / "Scripts" / "python.exe"
else:
    venv_python = script_dir / "venv" / "bin" / "python"

# Fallback para python do sistema se venv não existir
if not venv_python.exists():
    venv_python = sys.executable

# Executar orchestrator.py com argumentos passados
subprocess.run([str(venv_python), "orchestrator.py"] + sys.argv[1:])
