@echo off
title Preparacao Reuniao IA - Pipeline Completo

cd /d "%~dp0"

where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERRO] Python nao encontrado no PATH.
    pause
    exit /b 1
)

echo [1/4] Verificando dependencias...
pip install -q -r requirements.txt >nul 2>&1

set CONFIG_FILE=%~dp0config.env

if exist "%CONFIG_FILE%" (
    for /f "usebackq eol=# tokens=1,* delims==" %%a in ("%CONFIG_FILE%") do (
        if not "%%a"=="" if not "%%b"=="" set "%%a=%%b"
    )
)

echo [1/4] Verificando dependencias... OK

echo.
echo ========================================
echo  ESCOLHA PROVEDOR DE IA
echo ========================================
echo  1. Auto (9Router ^> Groq ^> OpenRouter ^> Together ^> Meta ^> Gemini ^> Manual)
echo  2. 9Router LOCAL (http://localhost:20128) - NINEROUTER_KEY
echo  3. Groq (gratuito, rapido) - GROQ_API_KEY
echo  4. OpenRouter - OPENROUTER_API_KEY
echo  5. Together AI - TOGETHER_API_KEY
echo  6. Meta (Llama API) - META_API_KEY
echo  7. Gemini (Google) - GEMINI_API_KEY
echo  8. Manual (copiar/colar)
echo.
set /p PROV_NUM="Escolha (1-8) [1]: "
if "%PROV_NUM%"=="" set PROV_NUM=1

if "%PROV_NUM%"=="1" set PROVIDER=auto
if "%PROV_NUM%"=="2" set PROVIDER=9router
if "%PROV_NUM%"=="3" set PROVIDER=groq
if "%PROV_NUM%"=="4" set PROVIDER=openrouter
if "%PROV_NUM%"=="5" set PROVIDER=together
if "%PROV_NUM%"=="6" set PROVIDER=meta
if "%PROV_NUM%"=="7" set PROVIDER=gemini
if "%PROV_NUM%"=="8" set PROVIDER=manual

echo.
:: Chaves carregadas (sem [DEBUG] para nao poluir)
echo   Provedor escolhido: %PROVIDER%
echo.

:: --- Verificacao de chaves: evita nidificar "if defined" dentro de "if ( )" ---
:: Cada provedor usa GOTO para nao depender de parser de parenteses aninhados
if "%PROVIDER%"=="9router" goto :check_9router
if "%PROVIDER%"=="groq" goto :check_groq
if "%PROVIDER%"=="meta" goto :check_meta
if "%PROVIDER%"=="gemini" goto :check_gemini
if "%PROVIDER%"=="openrouter" goto :check_openrouter
if "%PROVIDER%"=="together" goto :check_together
if "%PROVIDER%"=="anthropic" goto :check_anthropic
if "%PROVIDER%"=="manual" goto :check_manual
goto :after_checks

:check_9router
if defined NINEROUTER_KEY (
    echo [OK] NINEROUTER_KEY ja em config.env
) else (
    echo.
    echo [AVISO] NINEROUTER_KEY nao definida. Obtenha em: http://localhost:20128
    set /p NINEROUTER_KEY="Cole sua chave 9Router (Enter=manual): "
    if defined NINEROUTER_KEY (
        call :save_key NINEROUTER_KEY "%NINEROUTER_KEY%"
        echo [OK] NINEROUTER_KEY salva em config.env
    ) else (
        set PROVIDER=manual
    )
)
if defined NINEROUTER_URL (
    echo [OK] NINEROUTER_URL: %NINEROUTER_URL%
) else (
    set NINEROUTER_URL=http://localhost:20128
    call :save_key NINEROUTER_URL "%NINEROUTER_URL%"
    echo [OK] NINEROUTER_URL configurada como %NINEROUTER_URL%
)
goto :after_checks

:check_groq
if defined GROQ_API_KEY (
    echo [OK] GROQ_API_KEY ja em config.env
) else (
    echo.
    echo [AVISO] GROQ_API_KEY nao definida. Obtenha em: https://console.groq.com/keys
    set /p GROQ_API_KEY="Cole sua chave (Enter=manual): "
    if defined GROQ_API_KEY (
        call :save_key GROQ_API_KEY "%GROQ_API_KEY%"
        echo [OK] GROQ_API_KEY salva em config.env
    ) else (
        set PROVIDER=manual
    )
)
goto :after_checks

:check_meta
if defined META_API_KEY (
    echo [OK] META_API_KEY ja em config.env
) else (
    echo.
    echo [AVISO] META_API_KEY nao definida. Obtenha em: https://dev.meta.ai/docs/quickstart
    set /p META_API_KEY="Cole sua chave (Enter=manual): "
    if defined META_API_KEY (
        call :save_key META_API_KEY "%META_API_KEY%"
        echo [OK] META_API_KEY salva em config.env
    ) else (
        set PROVIDER=manual
    )
)
goto :after_checks

:check_gemini
if defined GEMINI_API_KEY (
    echo [OK] GEMINI_API_KEY ja em config.env
) else (
    echo.
    echo [AVISO] GEMINI_API_KEY nao definida. https://aistudio.google.com/apikey
    set /p GEMINI_API_KEY="Cole sua chave (Enter=manual): "
    if defined GEMINI_API_KEY (
        call :save_key GEMINI_API_KEY "%GEMINI_API_KEY%"
        echo [OK] GEMINI_API_KEY salva
    ) else (
        set PROVIDER=manual
    )
)
goto :after_checks

:check_openrouter
if defined OPENROUTER_API_KEY (
    echo [OK] OPENROUTER_API_KEY ja em config.env
) else (
    echo.
    echo [AVISO] OPENROUTER_API_KEY nao definida. https://openrouter.ai/keys
    set /p OPENROUTER_API_KEY="Cole sua chave (Enter=manual): "
    if defined OPENROUTER_API_KEY (
        call :save_key OPENROUTER_API_KEY "%OPENROUTER_API_KEY%"
        echo [OK] OPENROUTER_API_KEY salva
    ) else (
        set PROVIDER=manual
    )
)
goto :after_checks

:check_together
if defined TOGETHER_API_KEY (
    echo [OK] TOGETHER_API_KEY ja em config.env
) else (
    echo.
    echo [AVISO] TOGETHER_API_KEY nao definida. https://api.together.xyz/settings/api-keys
    set /p TOGETHER_API_KEY="Cole sua chave (Enter=manual): "
    if defined TOGETHER_API_KEY (
        call :save_key TOGETHER_API_KEY "%TOGETHER_API_KEY%"
        echo [OK] TOGETHER_API_KEY salva
    ) else (
        set PROVIDER=manual
    )
)
goto :after_checks

:check_anthropic
echo [ERRO] Provider anthropic foi substituido por 9router. Use opcao 2.
set PROVIDER=manual
goto :after_checks

:check_manual
echo.
echo [INFO] Modo manual - sera gerado prompt para copiar/colar.
echo.
goto :after_checks

:after_checks
if "%PROVIDER%"=="manual" (
    echo.
    echo [INFO] Modo manual selecionado.
    echo.
)

echo.
echo [2/4] Executando pipeline com provedor: %PROVIDER%...
echo.

if exist "%CONFIG_FILE%" (
    for /f "usebackq eol=# tokens=1,* delims==" %%a in ("%CONFIG_FILE%") do (
        if not "%%a"=="" if not "%%b"=="" set "%%a=%%b"
    )
)

if exist "%~dp0venv\Scripts\activate.bat" (
    call "%~dp0venv\Scripts\activate.bat"
)

python orchestrator.py --provider %PROVIDER%
if %errorlevel% neq 0 (
    echo.
    echo [ERRO] Falha na execucao do pipeline (codigo: %errorlevel%)
    echo.
    echo Dicas de solucao:
    echo - Se pediu chave mesmo com config.env preenchido, rode VERIFICAR_CHAVES.bat
    echo - Verifique a conexao com a internet
    echo - Verifique se a chave de API esta valida
    echo - Tente outro provedor (ex: Groq opcao 3)
    echo - Veja python-dotenv instalado: pip install python-dotenv
    pause
    exit /b %errorlevel%
)

echo.
echo [3/4] Verificando saida...
dir /b output\reuniao_*.json 2>nul
dir /b pdfs\*.pdf 2>nul

echo.
echo ============================
echo  CONCLUIDO
echo ============================
pause
goto :eof

:: ============================================================
:: Subroutine: save_key
:: ============================================================
:save_key
set "KEY_NAME=%~1"
set "KEY_VALUE=%~2"
set "TMP_FILE=%~dp0config.env.tmp"
if exist "%CONFIG_FILE%" (
    findstr /v /b /c:"%KEY_NAME%=" "%CONFIG_FILE%" > "%TMP_FILE%" 2>nul
    if not exist "%TMP_FILE%" (type nul > "%TMP_FILE%")
) else (
    type nul > "%TMP_FILE%"
)
echo %KEY_NAME%=%KEY_VALUE%>> "%TMP_FILE%"
move /y "%TMP_FILE%" "%CONFIG_FILE%" >nul
goto :eof
