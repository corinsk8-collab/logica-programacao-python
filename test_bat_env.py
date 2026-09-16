import subprocess
import sys
import os

# Test if batch file passes environment variables
# Create a test batch file
batch_content = '''@echo off
set GROQ_API_KEY=test123
python -c "import os; print(os.getenv('GROQ_API_KEY'))"
'''

with open('test_env.bat', 'w') as f:
    f.write(batch_content)

result = subprocess.run(['cmd', '/c', 'test_env.bat'], capture_output=True, text=True)
print('stdout:', result.stdout)
print('stderr:', result.stderr)
print('returncode:', result.returncode)

# Clean up
os.remove('test_env.bat')