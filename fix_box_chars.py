# Fix box-drawing characters in prompt_templates.py
with open('prompts/prompt_templates.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace box-drawing characters with ASCII alternatives
replacements = {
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
}

# Apply replacements
new_content = content
for old, new in replacements.items():
    new_content = new_content.replace(old, new)

# Write back
with open('prompts/prompt_templates.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print("Box-drawing characters replaced with ASCII alternatives")
print("Done!")