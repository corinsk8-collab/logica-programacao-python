import ast

# Test 1: simple non-ASCII in string
code1 = '''
x = "café"
print(x)
'''
try:
    ast.parse(code1)
    print('Test 1 (simple non-ASCII): OK')
except SyntaxError as e:
    print(f'Test 1 Error: {e}')

# Test 2: accented chars in variable names
code2 = '''
café = 1
print(café)
'''
try:
    ast.parse(code2)
    print('Test 2 (non-ASCII var names): OK')
except SyntaxError as e:
    print(f'Test 2 Error: {e}')

# Test 3: box-drawing chars in string
code3 = '''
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
    ast.parse(code3)
    print('Test 3 (ASCII table): OK')
except SyntaxError as e:
    print(f'Test 3 Error: {e}')

# Test 4: actual box-drawing chars
code4 = '''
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
    ast.parse(code4)
    print('Test 4 (box chars): OK')
except SyntaxError as e:
    print(f'Test 4 Error: {e}')

# Test 5: actual REGRAS_FUNDAMENTAIS with box chars
code5 = '''REGRAS = """
=== REGRAS FUNDAMENTAIS ===
REGRA FUNDAMENTAL - FONTES DE CONTEÚDO vs ORIENTAÇÃO DE APRESENTAÇÃO:
+-------------------------------+----------------------------------+
| FONTE DE CONTEÚDO             | ORIENTAÇÃO DE APRESENTAÇÃO       |
+-------------------------------+----------------------------------+
| Apostila da semana            | Define conteúdo e estrutura      |
| Bíblia                        | Fonte principal textos bíblicos  |
| Publicação vinculada          | Complementa ponto (não substitui)|
| Vídeo/Imagem da apostila      | Incorporar quando indicado       |
| S-38 (Manual)                 | Ensina COMO apresentar           |
+-------------------------------+----------------------------------+

REGRAS CRÍTICAS:
1. CONTEÚDO EXCLUSIVO JW.ORG
2. S-38 APENAS COMO GUIA
3. PUBLICAÇÕES ADICIONAIS
4. VÍDEOS E IMAGENS
5. NENHUM CONTEÚDO INVENTADO
6. LINGUAGEM SIMPLES
7. ESTRUTURA S-38
8. SENTINELA APLICADA
"""

if ctx.referencias:
    pass
'''
try:
    ast.parse(code5)
    print('Test 5 (full REGRAS): OK')
except SyntaxError as e:
    print(f'Test 5 Error: {e}')