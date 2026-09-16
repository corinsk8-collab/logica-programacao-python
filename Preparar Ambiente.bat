@echo off
title Preparador de Ambiente - Reuniao IA (Windows)

:: Detecta se está no Windows
if not "%OS%"=="Windows_NT" (
    echo Este script e para Windows. No Linux/macOS use: python3 setup_ambiente.py
    pause
    exit /b 1
)

cd /d "%~dp0"

echo ========================================
echo  PREPARADOR DE AMBIENTE - REUNIAO IA
echo  Windows Detectado
echo ========================================
echo.

:: Verifica Python
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERRO] Python nao encontrado!
    echo.
    echo Instale Python 3.10+ de: https://python.org/downloads
    echo IMPORTANTE: Marque "Add Python to PATH" na instalacao
    echo.
    pause
    exit /b 1
)

echo [OK] Python encontrado
python --version

:: Executa setup Python (multiplataforma)
echo.
echo [>>] Executando configuracao completa...
python setup_ambiente.py

echo.
echo ========================================
echo  CONFIGURACAO DE API KEYS PERMANENTES
echo ========================================
echo.
echo Se quiser salvar as chaves permanentemente no Windows,
echo digite-as abaixo (Enter para pular).
echo As chaves serao salvas com 'setx' para futuras execucoes.
echo.

:: Groq
if "%GROQ_API_KEY%"=="" (
    set /p GROQ_KEY="GROQ_API_KEY (https://console.groq.com/keys) [Enter=pular]: "
    if not "%GROQ_KEY%"=="" (
        setx GROQ_API_KEY "%GROQ_KEY%" >nul
        echo [OK] GROQ_API_KEY salva permanentemente
    )
) else (
    echo [OK] GROQ_API_KEY ja configurada no sistema
)

:: Gemini
if "%GEMINI_API_KEY%"=="" (
    set /p GEMINI_KEY="GEMINI_API_KEY (https://aistudio.google.com/apikey) [Enter=pular]: "
    if not "%GEMINI_KEY%"=="" (
        setx GEMINI_API_KEY "%GEMINI_KEY%" >nul
        echo [OK] GEMINI_API_KEY salva permanentemente
    )
) else (
    echo [OK] GEMINI_API_KEY ja configurada no sistema
)

:: OpenRouter
if "%OPENROUTER_API_KEY%"=="" (
    set /p OPENROUTER_KEY="OPENROUTER_API_KEY (https://openrouter.ai/keys) [Enter=pular]: "
    if not "%OPENROUTER_KEY%"=="" (
        setx OPENROUTER_API_KEY "%OPENROUTER_KEY%" >nul
        echo [OK] OPENROUTER_API_KEY salva permanentemente
    )
) else (
    echo [OK] OPENROUTER_API_KEY ja configurada no sistema
)

:: Together AI
if "%TOGETHER_API_KEY%"=="" (
    set /p TOGETHER_KEY="TOGETHER_API_KEY (https://api.together.xyz/settings/api-keys) [Enter=pular]: "
    if not "%TOGETHER_KEY%"=="" (
        setx TOGETHER_API_KEY "%TOGETHER_KEY%" >nul
        echo [OK] TOGETHER_API_KEY salva permanentemente
    )
) else (
    echo [OK] TOGETHER_API_KEY ja configurada no sistema
)

echo.
echo ========================================
echo  PRONTO! Chaves salvas permanentemente.
echo  Use executar.bat para rodar o programa.
echo ========================================
pause