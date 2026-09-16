# Fix remaining non-ASCII characters
with open('prompts/prompt_templates.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix remaining non-ASCII characters
replacements = {
    '\u00c0': 'A',   # À
    '\u00aa': 'a',   # ª (feminine ordinal)
}

with open('prompts/prompt_templates.py', 'r', encoding='utf-8') as f:
    content = f.read()

new_content = content
for old, new in replacements.items():
    new_content = new_content.replace(old, new)

with open('prompts/prompt_templates.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print("Remaining non-ASCII characters replaced")
print("Done!")