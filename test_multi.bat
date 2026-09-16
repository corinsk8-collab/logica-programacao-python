@echo off
set CONFIG_FILE=config.env
if exist "%CONFIG_FILE%" (
    for /f "usebackq tokens=1,* delims==" %%a in ("%CONFIG_FILE%") do (
        set %%a=%%b
    )
)
echo GROQ_API_KEY=%GROQ_API_KEY%
