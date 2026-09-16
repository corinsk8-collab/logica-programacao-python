# Replace ALL non-ASCII characters in prompt_templates.py with ASCII equivalents
with open('prompts/prompt_templates.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Comprehensive replacements for ALL non-ASCII characters
replacements = {
    # Box-drawing characters
    '\u250c': '+',  # ┌
    '\u2510': '+',  # ┐
    '\u2514': '+',  # └
    '\u2518': '+',  # ┘
    '\u251c': '+',  # ├
    '\u2524': '+',  # ┤
    '\u252c': '+',  # ┬
    '\u2534': '+',  # ┴
    '\u253c': '+',  # ┼
    '\u2500': '-',  # ─
    '\u2502': '|',  # │
    
    # Arrows
    '\u2192': '->',  # →
    '\u2190': '<-',  # ←
    '\u2191': '^',   # ↑
    '\u2193': 'v',   # ↓
    
    # Accented characters (Portuguese)
    '\u00c1': 'A',   # Á
    '\u00e1': 'a',   # á
    '\u00c9': 'E',   # É
    '\u00e9': 'e',   # é
    '\u00cd': 'I',   # Í
    '\u00ed': 'i',   # í
    '\u00d3': 'O',   # Ó
    '\u00f3': 'o',   # ó
    '\u00da': 'U',   # Ú
    '\u00fa': 'u',   # ú
    '\u00c7': 'C',   # Ç
    '\u00e7': 'c',   # ç
    '\u00d1': 'N',   # Ñ
    '\u00f1': 'n',   # ñ
    '\u00e3': 'a',   # ã
    '\u00c3': 'A',   # Ã
    '\u00f5': 'o',   # õ
    '\u00d5': 'O',   # Õ
    '\u00ea': 'e',   # ê
    '\u00ca': 'E',   # Ê
    '\u00ee': 'i',   # î
    '\u00ce': 'I',   # Î
    '\u00f4': 'o',   # ô
    '\u00d4': 'O',   # Ô
    '\u00fb': 'u',   # û
    '\u00db': 'U',   # Û
    
    # Section symbol
    '\u00a7': 'Sec.',  # §
    
    # Arrows
    '\u2192': '->',  # →
    '\u2190': '<-',  # ←
    '\u2191': '^',   # ↑
    '\u2193': 'v',   # ↓
    
    # Other special chars
    '\u2022': '*',   # •
    '\u2013': '-',   # –
    '\u2014': '--',  # —
    '\u2018': "'",   # '
    '\u2019': "'",   # '
    '\u201c': '"',   # "
    '\u201d': '"',   # "
    '\u2026': '...', # …
    '\u00a0': ' ',   # non-breaking space
    '\u00b0': 'o',   # °
    '\u2026': '...', # …
    '\u00a0': ' ',   # non-breaking space
    '\u00b0': 'o',   # °
    '\u2026': '...', # …
    '\u00ac': 'EUR', # €
    
    # Checkmarks and symbols
    '\u2713': '[OK]',   # ✓
    '\u2717': '[ERRO]', # ✗
    '\u26a0': '[AVISO]', # ⚠
    '\u2705': '[OK]',   # ✅
    '\u274c': '[ERRO]', # ❌
    '\u2192': '->',     # →
    
    # Specific words with accents
    'você': 'voce',
    'vocês': 'voces',
    'é': 'e',
    'á': 'a',
    'à': 'a',
    'ã': 'a',
    'â': 'a',
    'é': 'e',
    'ê': 'e',
    'í': 'i',
    'ó': 'o',
    'ô': 'o',
    'õ': 'o',
    'ú': 'u',
    'ç': 'c',
    'ç': 'c',
    'ã': 'a',
    'õ': 'o',
    'é': 'e',
    'í': 'i',
    'ó': 'o',
    'ú': 'u',
    'à': 'a',
    'â': 'a',
    'ê': 'e',
    'ô': 'o',
    'û': 'u',
    'ü': 'u',
    'ñ': 'n',
    'ñ': 'n',
    '§': 'Sec.',
    '→': '->',
    '←': '<-',
    '✓': '[OK]',
    '✗': '[ERRO]',
    '⚠': '[AVISO]',
    '✅': '[OK]',
    '❌': '[ERRO]',
    '•': '*',
    '…': '...',
    '°': 'o',
    '€': 'EUR',
}

# Read the file
with open('prompts/prompt_templates.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Apply replacements
new_content = content
for old, new in replacements.items():
    new_content = new_content.replace(old, new)

# Write back
with open('prompts/prompt_templates.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print("All non-ASCII characters replaced with ASCII equivalents")
print("Done!")