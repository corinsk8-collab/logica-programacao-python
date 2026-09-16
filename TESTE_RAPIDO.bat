@echo off
REM Teste rápido para validar se o programa funciona
REM Este script testa conectividade e a estrutura básica

title Teste Rapido - Reuniao IA

cd /d "%~dp0"

echo.
echo ======================================
echo  TESTE RAPIDO - REUNIAO IA
echo ======================================
echo.

REM 1. Teste Python
echo [1/5] Testando Python...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERRO] Python nao encontrado!
    pause
    exit /b 1
)
echo [OK] Python disponivel
echo.

REM 2. Teste dependências
echo [2/5] Testando dependências...
python -c "import requests, bs4, fpdf" >nul 2>&1
if %errorlevel% neq 0 (
    echo [AVISO] Faltam dependências. Instalando...
    pip install -q requests beautifulsoup4 fpdf2
)
echo [OK] Dependências OK
echo.

REM 3. Teste conectividade
echo [3/5] Testando conectividade com jw.org...
python -c "import requests; requests.head('https://wol.jw.org/pt/wol', timeout=5); print('[OK] Conectado a jw.org')" 2>&1
if %errorlevel% neq 0 (
    echo [ERRO] Nao consegue acessar jw.org. Verifique internet.
    pause
    exit /b 1
)
echo.

REM 4. Teste variáveis de config
echo [4/5] Testando variáveis de configuração...
if exist config.env (
    echo [OK] config.env encontrado
    for /f "usebackq tokens=1,* delims==" %%a in ("config.env") do (
        if "%%a"=="GROQ_API_KEY" echo   - GROQ_API_KEY definida
        if "%%a"=="GEMINI_API_KEY" echo   - GEMINI_API_KEY definida
        if "%%a"=="NINEROUTER_KEY" echo   - NINEROUTER_KEY definida
    )
) else (
    echo [AVISO] config.env nao encontrado
)
echo.

REM 5. Teste orchestrator.py
echo [5/5] Testando orchestrator.py...
python orchestrator.py --help >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERRO] orchestrator.py com problemas
    python orchestrator.py --help
    pause
    exit /b 1
)
echo [OK] orchestrator.py funcionando
echo.

echo ======================================
echo  ✅ TODOS OS TESTES PASSARAM!
echo ======================================
echo.
echo Proximos passos:
echo 1. Execute: Reuniaoia.bat
echo 2. Selecione um provedor (3=Groq recomendado)
echo 3. Aguarde a execução
echo.
pause
