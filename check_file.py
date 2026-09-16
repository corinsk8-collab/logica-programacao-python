with open('prompts/prompt_templates.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find the REGRAS_FUNDAMENTAIS assignment
start_line = -1
for i, line in enumerate(lines):
    if 'REGRAS_FUNDAMENTAIS =' in line:
        start_line = i
        print('Found at line {}: {}'.format(i+1, line.strip()))
        break

if start_line >= 0:
    # Find the closing triple quotes
    quote_count = 0
    for i in range(start_line, len(lines)):
        if '"""' in lines[i]:
            quote_count += lines[i].count('"""')
            if quote_count >= 2:
                print('Closing quotes at line {}: {}'.format(i+1, lines[i].strip()))
                break

# Check line 307
print('Line 307:', lines[306].strip() if len(lines) > 306 else 'N/A')
print('Line 306:', lines[305].strip() if len(lines) > 305 else 'N/A')
print('Line 308:', lines[307].strip() if len(lines) > 307 else 'N/A')

# Check for any non-ASCII chars in the REGRAS_FUNDAMENTAIS string
if 'REGRAS_FUNDAMENTAIS' in lines[start_line]:
    # Find the string content
    eq_pos = lines[start_line].find('=')
    # The string starts after the =
    # Find the triple quotes
    rest = ''.join(lines[start_line:])
    quote_start = rest.find('"""')
    quote_end = rest.find('"""', quote_start + 3)
    if quote_start >= 0 and quote_end >= 0:
        string_content = rest[quote_start+3:quote_end]
        print('String length:', len(string_content))
        # Check for non-ASCII
        non_ascii = [(i, c) for i, c in enumerate(string_content) if ord(c) > 127]
        print('Non-ASCII chars found:', len(non_ascii))
        for i, c in non_ascii[:20]:
            print('  Position {}: U+{:04X} ({})'.format(i, ord(c), c))