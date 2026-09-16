with open('prompts/prompt_templates.py', 'rb') as f:
    content = f.read()

start = content.find(b'REGRAS_FUNDAMENTAIS =')
eq_pos = content.find(b'=', start)
quote_start = content.find(b'"""', eq_pos)
quote_end = content.find(b'"""', quote_start + 3)

string_bytes = content[quote_start+3:quote_end]
print('Length:', len(string_bytes))

# Check for box-drawing characters (Unicode code points)
box_chars_utf8 = {
    0x2500: b'\xe2\x94\x80',  # ─
    0x2502: b'\xe2\x94\x82',  # │
    0x250c: b'\xe2\x94\x8c',  # ┌
    0x2510: b'\xe2\x94\x90',  # ┐
    0x2514: b'\xe2\x94\x94',  # └
    0x2518: b'\xe2\x94\x98',  # ┘
    0x251c: b'\xe2\x94\x9c',  # ├
    0x2524: b'\xe2\x94\xa4',  # ┤
    0x252c: b'\xe2\x94\xac',  # ┬
    0x2534: b'\xe2\x94\xb4',  # ┴
    0x253c: b'\xe2\x94\xbc',  # ┼
}

for code, utf8_bytes in box_chars_utf8.items():
    count = string_bytes.count(utf8_bytes)
    if count > 0:
        print('Box char U+{:04X}: {} occurrences'.format(code, count))

# Check for other non-ASCII
non_ascii = [b for b in string_bytes if b > 127]
print('Total non-ASCII bytes:', len(non_ascii))