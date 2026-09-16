#!/bin/bash
# Preparador de Ambiente - Reunião IA (Linux/macOS)

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "========================================"
echo "  PREPARADOR DE AMBIENTE - REUNIÃO IA"
echo "  Linux/macOS Detectado"
echo "========================================"
echo

# Verifica Python
if ! command -v python3 &> /dev/null; then
    echo "[ERRO] Python 3 não encontrado!"
    echo
    echo "Instale:"
    echo "  Ubuntu/Debian: sudo apt install python3 python3-venv python3-pip"
    echo "  Fedora: sudo dnf install python3 python3-venv"
    echo "  Arch: sudo pacman -S python python-pip"
    echo "  macOS: brew install python"
    echo
    exit 1
fi

PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo "[OK] Python $PYTHON_VERSION encontrado"

# Verifica versão mínima (3.10)
python3 -c "import sys; sys.exit(0 if sys.version_info >= (3,10) else 1)" || {
    echo "[ERRO] Python 3.10+ necessário. Atual: $PYTHON_VERSION"
    exit 1
}

# Verifica venv module
python3 -c "import venv" 2>/dev/null || {
    echo "[ERRO] Módulo venv não encontrado. Instale python3-venv"
    echo "  Ubuntu/Debian: sudo apt install python3-venv"
    exit 1
}

echo "[OK] Módulo venv disponível"
echo

# Executa setup Python (multiplataforma)
echo "[>>] Executando configuração completa..."
python3 setup_ambiente.py

echo
echo "========================================"
echo "  CONFIGURAÇÃO DE API KEYS PERMANENTES"
echo "========================================"
echo
echo "As chaves serão salvas no seu ~/.bashrc (ou ~/.zshrc) para uso permanente."
echo "Pressione Enter para pular qualquer uma."
echo

# Detecta shell profile
if [ -n "$ZSH_VERSION" ]; then
    PROFILE="$HOME/.zshrc"
elif [ -n "$BASH_VERSION" ]; then
    PROFILE="$HOME/.bashrc"
else
    PROFILE="$HOME/.profile"
fi

save_key() {
    local KEY_NAME=$1
    local KEY_URL=$2
    local CURRENT_VALUE="${!KEY_NAME}"

    if [ -n "$CURRENT_VALUE" ]; then
        echo "[OK] $KEY_NAME já configurada no ambiente"
        return
    fi

    read -p "$KEY_NAME ($KEY_URL) [Enter=pular]: " KEY_VALUE
    if [ -n "$KEY_VALUE" ]; then
        echo "export $KEY_NAME=\"$KEY_VALUE\"" >> "$PROFILE"
        export "$KEY_NAME=$KEY_VALUE"
        echo "[OK] $KEY_NAME salva permanentemente em $PROFILE"
    fi
}

save_key "GROQ_API_KEY" "https://console.groq.com/keys"
save_key "GEMINI_API_KEY" "https://aistudio.google.com/apikey"
save_key "OPENROUTER_API_KEY" "https://openrouter.ai/keys"
save_key "TOGETHER_API_KEY" "https://api.together.xyz/settings/api-keys"

echo
echo "[INFO] Reinicie o terminal ou rode: source $PROFILE"
echo "========================================"
echo "  PRONTO! Use ./executar.sh para rodar"
echo "========================================"