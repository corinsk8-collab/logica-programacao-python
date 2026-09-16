#!/bin/bash
# Reuniao IA - Preparador de Partes (Linux/macOS)

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Ativa venv
source venv/bin/activate

# Menu inicial - provedor
clear
echo "========================================"
echo "  REUNIAO IA - PREPARADOR DE PARTES"
echo "========================================"
echo
echo "Partes disponíveis:"
echo "  0. Presidência (comentários iniciais + finais)"
echo "  1. Tesouros da Palavra de Deus"
echo "  2. Faça Seu Melhor no Ministério"
echo "  3. Nossa Vida Cristã"
echo "  4. Iniciando conversas (1ª)"
echo "  5. Iniciando conversas (2ª)"
echo "  6. Explicando suas crenças"
echo

echo "Provedores de IA:"
echo "  1. Auto (9Router > Groq > OpenRouter > Together > Meta > Gemini > Manual)"
echo "  2. 9Router LOCAL (http://localhost:20128)"
echo "  3. Groq (gratuito, rápido)"
echo "  4. Gemini (Google)"
echo "  5. OpenRouter"
echo "  6. Together AI"
echo "  7. Manual (copiar/colar)"
echo
read -p "Escolha provedor [1]: " PROV_NUM
PROV_NUM=${PROV_NUM:-1}

case $PROV_NUM in
    2) PROVIDER="9router" ;;
    3) PROVIDER="groq" ;;
    4) PROVIDER="gemini" ;;
    5) PROVIDER="openrouter" ;;
    6) PROVIDER="together" ;;
    7) PROVIDER="manual" ;;
    *) PROVIDER="auto" ;;
esac

while true; do
    clear
    echo "========================================"
    echo "  REUNIAO IA - Preparando: $PROVIDER"
    echo "========================================"
    echo

    # Ano/Semana - PERGUNTA A CADA VEZ
    read -p "Ano [padrão=atual]: " ANO
    ANO=${ANO:-auto}

    read -p "Semana [padrão=atual]: " SEMANA
    SEMANA=${SEMANA:-auto}

    echo
    read -p "Escolha a parte (0-6): " PARTE
    case $PARTE in
        0|1|2|3|4|5|6) ;;
        *) echo "Parte inválida. Digite 0-6."; sleep 1; continue ;;
    esac

    echo
    echo "[>>] Executando: Parte $PARTE | Provedor: $PROVIDER | Ano: $ANO | Semana: $SEMANA"
    echo

    ARGS=(--provider "$PROVIDER" --parte "$PARTE")
    if [ "$ANO" != "auto" ]; then ARGS+=(--year "$ANO"); fi
    if [ "$SEMANA" != "auto" ]; then ARGS+=(--week "$SEMANA"); fi

    python orchestrator.py "${ARGS[@]}"

    echo
    echo "========================================"
    read -p "Preparar OUTRA parte? (s/n) [s]: " CONT
    CONT=${CONT:-s}
    case ${CONT,,} in
        s|sim|y|yes) continue ;;
        *) echo "Encerrando. Até a próxima!"; break ;;
    esac
done