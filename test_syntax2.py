import ast

with open('prompts/prompt_templates.py', 'r', encoding='utf-8') as f:
    source = f.read()

# Find the REGRAS_FUNDAMENTAIS string
start = source.find('REGRAS_FUNDAMENTAIS =')
if start == -1:
    start = source.find('REGRAS_FUNDAMENTAIS =')
print('Found at:', start)

# Find the string literal
eq_pos = source.find('=', start)
quote_start = source.find('"""', eq_pos)
quote_end = source.find('"""', quote_start + 3)

print('String starts at:', quote_start, 'ends at:', quote_end)

# Extract the string content
string_content = source[quote_start+3:quote_end]
print('First 500 chars:', repr(string_content[:500]))

# Try to parse just the REGRAS string as a standalone assignment
test_code = 'REGRAS = """' + string_content + '"""'
try:
    ast.parse(test_code)
    print('REGRAS string parse: OK')
except SyntaxError as e:
    print(f'REGRAS parse error: {e}')
    print(f'Error at line {e.lineno}, offset {e.offset}')

# Now try to parse the whole file
try:
    ast.parse(source)
    print('Full file parse: OK')
except SyntaxError as e:
    print(f'Full file SyntaxError at line {e.lineno}: {e.msg}')
    lines = source.split('\n')
    start_line = max(0, e.lineno - 5)
    end_line = min(len(lines), e.lineno + 5)
    for i in range(start_line, end_line):
        marker = '>>> ' if i == e.lineno - 1 else '    '
        print(f'{marker}{i+1:4}: {lines[i]}')