import ast

# Test 1: box-drawing chars in triple-quoted string
test_code = '''
REGRAS = """
=== REGRAS ===
+-------------+
| Item 1      |
+-------------+
"""

if ctx.referencias:
    pass
'''

try:
    ast.parse(test_code)
    print('Test 1 (ASCII table): OK')
except SyntaxError as e:
    print(f'Test 1 Error: {e}')

# Test 2: box-drawing chars in triple-quoted string
test_code2 = '''
REGRAS = """
=== REGRAS ===
+-------------+
| Item 1      |
+-------------+
"""

if ctx.referencias:
    pass
'''

try:
    ast.parse(test_code2)
    print('Test 2 (with special chars): OK')
except SyntaxError as e:
    print(f'Test 2 Error: {e}')

# Test 3: actual box-drawing chars
test_code3 = '''
REGRAS = """
=== REGRAS ===
+-------------+
| Item 1      |
+-------------+
"""

if ctx.referencias:
    pass
'''

try:
    ast.parse(test_code3)
    print('Test 3: OK')
except SyntaxError as e:
    print(f'Test 3 Error: {e}')