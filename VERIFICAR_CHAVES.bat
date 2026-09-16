@echo off
title Verificar chaves - Reuniao IA
cd /d "%~dp0"
if exist "%~dp0venv\Scripts\activate.bat" call "%~dp0venv\Scripts\activate.bat"
python "%~dp0verificar_chaves.py"
echo.
pause
