@echo off
REM Limpar espacos em branco no config.env
REM Problema: linhas como "KEY=valor   " (com espacos no fim) nao sao carregadas corretamente
REM Solucao: remover espacos ao final de cada linha

title Limpar config.env - Reuniao IA

cd /d "%~dp0"
set CONFIG_FILE=%~dp0config.env

if not exist "%CONFIG_FILE%" (
    echo [ERRO] config.env nao encontrado
    pause
    exit /b 1
)

echo [1/3] Lendo config.env...
type "%CONFIG_FILE%"
echo.
echo [2/3] Limpando espacos no final de cada linha...

REM Cria arquivo temporario sem espacos no fim
setlocal enabledelayedexpansion
(
    for /f "usebackq delims=" %%a in ("%CONFIG_FILE%") do (
        set "LINE=%%a"
        REM Remove espacos do final
        for /l %%b in (1,1,100) do (
            if "!LINE:~-1!"==" " (
                set "LINE=!LINE:~0,-1!"
            ) else (
                goto done_%%b
            )
        )
        :done_%%b
        echo !LINE!
    )
) > "%CONFIG_FILE%.clean"

if exist "%CONFIG_FILE%.clean" (
    move /y "%CONFIG_FILE%.clean" "%CONFIG_FILE%" >nul
    echo [OK] Espacos removidos
) else (
    echo [ERRO] Nao conseguiu criar arquivo limpo
    pause
    exit /b 1
)

echo.
echo [3/3] Resultado final:
type "%CONFIG_FILE%"
echo.
echo ============================
echo  Arquivo limpo com sucesso!
echo ============================
pause
