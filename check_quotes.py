with open('prompts/prompt_templates.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find REGRAS_FUNDAMENTAIS
for i, line in enumerate(lines):
    if 'REGRAS_FUNDAMENTAIS =' in line:
        print('Found at line {}: {}'.format(i+1, line.strip()))

# Check quotes
for i, line in enumerate(lines):
    if '"""' in line:
        print('Line {} (quotes): {}'.format(i+1, line.strip()))

# Check around line 72 (where REGRAS should end)
for i in range(70, 80):
    print('Line {}: {}'.format(i+1, lines[i].rstrip()))