#!/usr/bin/env python3
"""
Preparador de Ambiente - Reunião IA
Funciona em Windows, Linux e macOS
Uso: python setup_ambiente.py
"""
import os
import sys
import subprocess
import platform
import shutil
import venv
from pathlib import Path


class Colors:
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    BOLD = '\033[1m'
    END = '\033[0m'

    @staticmethod
    def disable():
        Colors.GREEN = Colors.YELLOW = Colors.RED = Colors.BLUE = Colors.CYAN = Colors.BOLD = Colors.END = ''


if platform.system() == 'Windows':
    Colors.disable()


def print_header(msg):
    print(f"\n{Colors.CYAN}{Colors.BOLD}{'='*60}{Colors.END}")
    print(f"{Colors.CYAN}{Colors.BOLD}  {msg}{Colors.END}")
    print(f"{Colors.CYAN}{Colors.BOLD}{'='*60}{Colors.END}\n")


def print_step(msg):
    print(f"{Colors.BLUE}[>>]{Colors.END} {msg}")


def print_ok(msg):
    print(f"{Colors.GREEN}[OK]{Colors.END} {msg}")


def print_warn(msg):
    print(f"{Colors.YELLOW}[AVISO]{Colors.END} {msg}")


def print_error(msg):
    print(f"{Colors.RED}[ERRO]{Colors.END} {msg}")


def run_cmd(cmd, cwd=None, shell=False):
    """Executa comando e retorna (success, output)"""
    try:
        result = subprocess.run(
            cmd, cwd=cwd, shell=shell,
            capture_output=True, text=True, timeout=300
        )
        return result.returncode == 0, result.stdout.strip()
    except subprocess.TimeoutExpired:
        return False, "Timeout (5 min)"
    except Exception as e:
        return False, str(e)


def check_python_version():
    print_step(f"Verificando Python {sys.version.split()[0]}...")
    major, minor = sys.version_info[:2]
    if major < 3 or (major == 3 and minor < 10):
        print_error(f"Python 3.10+ necessário. Atual: {major}.{minor}")
        return False
    print_ok(f"Python {major}.{minor} compatível")
    return True


def check_git():
    print_step("Verificando Git...")
    ok, out = run_cmd(["git", "--version"])
    if ok:
        print_ok(f"Git: {out}")
        return True
    print_warn("Git não encontrado (opcional, mas recomendado)")
    return False


def create_venv(project_dir):
    venv_dir = project_dir / "venv"
    if venv_dir.exists():
        print_ok(f"Ambiente virtual já existe: {venv_dir}")
        return venv_dir

    print_step("Criando ambiente virtual...")
    try:
        venv.create(venv_dir, with_pip=True)
        print_ok(f"Ambiente virtual criado: {venv_dir}")
        return venv_dir
    except Exception as e:
        print_error(f"Falha ao criar venv: {e}")
        return None


def get_pip_path(venv_dir):
    if platform.system() == 'Windows':
        return venv_dir / "Scripts" / "pip.exe"
    return venv_dir / "bin" / "pip"


def get_python_path(venv_dir):
    if platform.system() == 'Windows':
        return venv_dir / "Scripts" / "python.exe"
    return venv_dir / "bin" / "python"


def install_requirements(venv_dir, project_dir):
    pip_path = get_pip_path(venv_dir)
    req_file = project_dir / "requirements.txt"

    if not req_file.exists():
        print_error("requirements.txt não encontrado")
        return False

    print_step("Instalando dependências (pode demorar)...")
    ok, out = run_cmd([str(pip_path), "install", "-q", "-r", str(req_file)])
    if ok:
        print_ok("Dependências instaladas")
        return True
    print_error(f"Falha ao instalar: {out}")
    return False


def setup_api_keys():
    print_header("CONFIGURAÇÃO DE API KEYS (OPCIONAL)")

    keys = {
        "GROQ_API_KEY": "Groq (gratuito, rápido) - https://console.groq.com/keys",
        "GEMINI_API_KEY": "Gemini (Google AI Studio) - https://aistudio.google.com/apikey",
        "OPENROUTER_API_KEY": "OpenRouter - https://openrouter.ai/keys",
        "TOGETHER_API_KEY": "Together AI - https://api.together.xyz/settings/api-keys",
    }

    print("Para usar IA automática, configure pelo menos uma chave:")
    for key, url in keys.items():
        current = os.environ.get(key)
        if current:
            print_ok(f"{key} ja configurada")
        else:
            print_warn(f"{key} nao definida -> {url}")

    print("\nPara configurar permanentemente:")
    if platform.system() == 'Windows':
        print("  PowerShell (Admin): setx GROQ_API_KEY \"sua_chave\"")
        print("  Ou: Win+S -> 'Editar variaveis de ambiente' -> Nova variavel de usuario")
    else:
        print("  bash/zsh: echo 'export GROQ_API_KEY=sua_chave' >> ~/.bashrc && source ~/.bashrc")
        print("  Ou edite ~/.profile / ~/.zshrc")


def create_run_scripts(project_dir, venv_dir):
    print_step("Criando scripts de execução...")

    python_bin = get_python_path(venv_dir)

    # Windows .bat
    bat_content = f'''@echo off
title Preparador Reuniao IA
cd /d "%~dp0"
call venv\\Scripts\\activate.bat >nul 2>&1
python orchestrator.py %*
pause
'''
    (project_dir / "executar.bat").write_text(bat_content, encoding='utf-8')
    print_ok("executar.bat criado (Windows)")

    # Linux/macOS .sh
    sh_content = f'''#!/bin/bash
cd "$(dirname "$0")"
source venv/bin/activate
python orchestrator.py "$@"
'''
    sh_path = project_dir / "executar.sh"
    sh_path.write_text(sh_content, encoding='utf-8')
    sh_path.chmod(0o755)
    print_ok("executar.sh criado (Linux/macOS)")

    # Python direto (universal)
    py_content = f'''#!/usr/bin/env python3
import subprocess, sys, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
venv_python = r"{python_bin}"
if not os.path.exists(venv_python):
    venv_python = sys.executable
subprocess.run([venv_python, "orchestrator.py"] + sys.argv[1:])
'''
    (project_dir / "executar.py").write_text(py_content, encoding='utf-8')
    print_ok("executar.py criado (Universal)")


def main():
    print_header("PREPARADOR DE AMBIENTE - REUNIÃO IA")
    print(f"Sistema: {platform.system()} {platform.release()}")
    print(f"Diretório: {Path.cwd()}")

    project_dir = Path(__file__).parent.absolute()

    # 1. Python
    if not check_python_version():
        sys.exit(1)

    # 2. Git (opcional)
    check_git()

    # 3. Venv
    venv_dir = create_venv(project_dir)
    if not venv_dir:
        sys.exit(1)

    # 4. Dependências
    if not install_requirements(venv_dir, project_dir):
        sys.exit(1)

    # 5. Scripts de execução
    create_run_scripts(project_dir, venv_dir)
    python_bin = get_python_path(venv_dir)

    # 7. API Keys
    setup_api_keys()

    print_header("CONCLUIDO COM SUCESSO!")
    print("{}Ambiente pronto!{}".format(Colors.GREEN, Colors.END))
    print()
    print("Como executar:")
    if platform.system() == 'Windows':
        print("  1. Duplo clique em: executar.bat")
        print("  2. Ou terminal: .\\executar.bat")
    else:
        print("  1. Terminal: ./executar.sh")
    print("  3. Universal: python executar.py")
    print()
    print("Opcoes de IA (escolha uma):")
    print("  - Groq (recomendado): configure GROQ_API_KEY")
    print("  - Gemini: configure GEMINI_API_KEY")
    print("  - Manual: sem chave, gera prompt para copiar/colar")
    print()
    print("Exemplo direto:")
    print("  {} orchestrator.py --provider auto --year 2026 --week 36 --parte 1".format(python_bin))


if __name__ == "__main__":
    main()