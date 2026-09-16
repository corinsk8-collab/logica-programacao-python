import subprocess

batch_content = b'''@echo off
set CONFIG_FILE=config.env
if exist "%CONFIG_FILE%" (
    for /f "usebackq tokens=1,* delims==" %%a in ("%CONFIG_FILE%") do (
        set %%a=%%b
    )
)
echo GROQ_API_KEY=%GROQ_API_KEY%
'''

with open('test_config.bat', 'wb') as f:
    f.write(batch_content)

with open('config.env', 'wb') as f:
    f.write(b'GROQ_API_KEY=test123\n')

result = subprocess.run(['cmd', '/c', 'test_config.bat'], capture_output=True)
print('stdout:', result.stdout.decode('utf-8', errors='replace'))
print('stderr:', result.stderr.decode('utf-8', errors='replace'))
print('returncode:', result.returncode)

import os
os.remove('config.env')
os.remove('test_config.bat')