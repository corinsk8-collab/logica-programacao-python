import os
import subprocess
import sys

# Test if environment variables are passed to Python subprocess
test_env = dict(os.environ)
test_env['GROQ_API_KEY'] = 'test123'

result = subprocess.run([
    sys.executable, '-c', 'import os; print(os.getenv("GROQ_API_KEY"))'
], env=test_env, capture_output=True, text=True)

print('stdout:', result.stdout)
print('stderr:', result.stderr)
print('returncode:', result.returncode)