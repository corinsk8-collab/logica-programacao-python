@echo off
title Reuniao IA - Preparador de Partes
cd /d "%~dp0"

:: Ativa venv
call venv\Scripts\activate.bat >nul 2>&1

:: Configura provedor uma vez no inicio
echo ========================================
echo  REUNIAO IA - PREPARADOR DE PARTES
echo ========================================
echo.
echo Provedores de IA:
echo   1. Auto (Groq > Gemini > Ollama > Manual)
echo   2. Groq (gratuito, rapido)
echo   3. Gemini (Google)
echo   4. Ollama (local)
echo   5. OpenRouter
echo   6. Together AI
echo   7. Manual (copiar/colar)
echo.
set /p PROV_NUM="Escolha provedor [1]: "
if "%PROV_NUM%"=="" set PROV_NUM=1

set PROVIDER=auto
if "%PROV_NUM%"=="2" set PROVIDER=groq
if "%PROV_NUM%"=="3" set PROVIDER=gemini
if "%PROV_NUM%"=="4" set PROVIDER=ollama
if "%PROV_NUM%"=="5" set PROVIDER=openrouter
if "%PROV_NUM%"=="6" set PROVIDER=together
if "%PROV_NUM%"=="7" set PROVIDER=manual

:: Verifica/define API key se necessario
if "%PROVIDER%"=="groq" if "%GROQ_API_KEY%"=="" (
    echo.
    echo [AVISO] GROQ_API_KEY nao definida.
    echo Obtenha em: https://console.groq.com/keys
    echo.
    set /p GROQ_API_KEY="Cole sua chave aqui (ou Enter para modo manual): "
    if not "%GROQ_API_KEY%"=="" (
        setx GROQ_API_KEY "%GROQ_API_KEY%" >nul
        set GROQ_API_KEY=%GROQ_API_KEY%
        echo [OK] GROQ_API_KEY salva e definida.
    ) else (
        set PROVIDER=manual
    )
)

if "%PROVIDER%"=="gemini" if "%GEMINI_API_KEY%"=="" (
    echo.
    echo [AVISO] GEMINI_API_KEY nao definida.
    echo Obtenha em: https://aistudio.google.com/apikey
    echo.
    set /p GEMINI_API_KEY="Cole sua chave aqui (ou Enter para modo manual): "
    if not "%GEMINI_API_KEY%"=="" (
        setx GEMINI_API_KEY "%GEMINI_API_KEY%" >nul
        set GEMINI_API_KEY=%GEMINI_API_KEY%
        echo [OK] GEMINI_API_KEY salva e definida.
    ) else (
        set PROVIDER=manual
    )
)

if "%PROVIDER%"=="openrouter" if "%OPENROUTER_API_KEY%"=="" (
    echo.
    echo [AVISO] OPENROUTER_API_KEY nao definida.
    echo Obtenha em: https://openrouter.ai/keys
    echo.
    set /p OPENROUTER_API_KEY="Cole sua chave aqui (ou Enter para modo manual): "
    if not "%OPENROUTER_API_KEY%"=="" (
        setx OPENROUTER_API_KEY "%OPENROUTER_API_KEY%" >nul
        set OPENROUTER_API_KEY=%OPENROUTER_API_KEY%
        echo [OK] OPENROUTER_API_KEY salva e definida.
    ) else (
        set PROVIDER=manual
    )
)

if "%PROVIDER%"=="together" if "%TOGETHER_API_KEY%"=="" (
    echo.
    echo [AVISO] TOGETHER_API_KEY nao definida.
    echo Obtenha em: https://api.together.xyz/settings/api-keys
    echo.
    set /p TOGETHER_API_KEY="Cole sua chave aqui (ou Enter para modo manual): "
    if not "%TOGETHER_API_KEY%"=="" (
        setx TOGETHER_API_KEY "%TOGETHER_API_KEY%" >nul
        set TOGETHER_API_KEY=%TOGETHER_API_KEY%
        echo [OK] TOGETHER_API_KEY salva e definida.
    ) else (
        set PROVIDER=manual
    )
)

if "%PROVIDER%"=="ollama" (
    echo.
    echo [INFO] Verificando Ollama local...
    curl -s http://localhost:11434/api/tags >nul 2>&1
    if %errorlevel% neq 0 (
        echo [AVISO] Ollama nao esta rodando (ollama serve)
        echo [INFO] Alternando para modo manual
        set PROVIDER=manual
    )
)

:LOOP_PARTE
cls
echo ========================================
echo  REUNIAO IA - Preparando: %PROVIDER%
echo ========================================
echo.
echo Partes disponiveis:
echo   0. Presidência (comentários iniciais + finais)
echo   1. Tesouros da Palavra de Deus
echo   2. Faça Seu Melhor no Ministério
echo   3. Nossa Vida Cristã
echo   4. Iniciando conversas (1ª)
echo   5. Iniciando conversas (2ª)
echo   6. Explicando suas crenças
echo.

:: Ano/Semana (pergunta a CADA vez para poder mudar de semana)
set /p ANO="Ano [padrao=atual]: "
if "%ANO%"=="" set ANO=auto

set /p SEMANA="Semana [padrao=atual]: "
if "%SEMANA%"=="" set SEMANA=auto

echo.
set /p PARTE="Escolha a parte (0-6): "
if "%PARTE%"=="" goto LOOP_PARTE

:: Valida parte
if "%PARTE%"=="0" goto EXECUTAR
if "%PARTE%"=="1" goto EXECUTAR
if "%PARTE%"=="2" goto EXECUTAR
if "%PARTE%"=="3" goto EXECUTAR
if "%PARTE%"=="4" goto EXECUTAR
if "%PARTE%"=="5" goto EXECUTAR
if "%PARTE%"=="6" goto EXECUTAR
echo [ERRO] Parte invalida. Digite 0-6.
pause
goto LOOP_PARTE

:EXECUTAR
echo.
echo [>>] Executando: Parte %PARTE% | Provedor: %PROVIDER% | Ano: %ANO% | Semana: %SEMANA%
echo.

:: Monta comando
set CMD=python orchestrator.py --provider %PROVIDER% --parte %PARTE%
if not "%ANO%"=="auto" set CMD=%CMD% --year %ANO%
if not "%SEMANA%"=="auto" set CMD=%CMD% --week %SEMANA%

%CMD%

:PERGUNTA_CONTINUAR
echo.
echo ========================================
set /p CONT="Preparar OUTRA parte? (s/n) [s]: "
if "%CONT%"=="" set CONT=s
if /i "%CONT%"=="s" goto LOOP_PARTE
if /i "%CONT%"=="sim" goto LOOP_PARTE
if /i "%CONT%"=="y" goto LOOP_PARTE
if /i "%CONT%"=="yes" goto LOOP_PARTE

echo.
echo Encerrando. Ate a proxima!
pause