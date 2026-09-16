@echo off
REM Guia Prático - Como Testar as Correções
REM Salve como: GUIA_TESTE.bat

title Guia de Teste - Reuniao IA

echo.
echo ======================================
echo  GUIA PRATICO - TESTAR AS CORRECOES
echo ======================================
echo.
echo Este guia vai te ajudar a testar se tudo esta funcionando.
echo.

REM Passo 1
echo [PASSO 1/5] Verificar se Python esta disponivel...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERRO] Python nao encontrado. Instale Python 3.8+
    pause
    exit /b 1
)
for /f "tokens=*" %%i in ('python --version 2^>^&1') do set PYVER=%%i
echo [OK] %PYVER%
echo.

REM Passo 2
echo [PASSO 2/5] Testar conectividade com jw.org...
python -c "import requests; requests.head('https://wol.jw.org/pt/wol', timeout=5); print('[OK] Conectado')" 2>&1
if %errorlevel% neq 0 (
    echo [ERRO] Nao consegue acessar jw.org
    echo Verifique sua conexao de internet
    pause
    exit /b 1
)
echo.

REM Passo 3
echo [PASSO 3/5] Testar dependencias Python...
python -c "import requests, bs4, fpdf" >nul 2>&1
if %errorlevel% neq 0 (
    echo [AVISO] Faltam dependencias. Instalando...
    pip install -q requests beautifulsoup4 fpdf2 python-dotenv groq
)
echo [OK] Dependencias OK
echo.

REM Passo 4
echo [PASSO 4/5] Testar orchestrator.py...
cd /d "%~dp0"
python orchestrator.py --help >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERRO] orchestrator.py nao esta funcionando
    python orchestrator.py --help
    pause
    exit /b 1
)
echo [OK] orchestrator.py OK
echo.

REM Passo 5
echo [PASSO 5/5] Resumo da configuracao...
echo.
echo === AMBIENTE PRONTO ===
echo Python: %PYVER%
echo Conectividade: OK
echo Dependencias: OK
echo Orchestrator: OK
echo.
echo === PROXIMOS PASSOS ===
echo.
echo 1. Execute: Reuniaoia.bat
echo 2. Selecione o provedor (recomendado: 3 = Groq)
echo 3. Aguarde a execucao
echo.
echo Se der erro:
echo - Verifique sua conexao com internet
echo - Tente outro provedor
echo - Veja o arquivo de log (se disponivel)
echo.

pause
