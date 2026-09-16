#!/usr/bin/env python
"""
Teste de validação para a correção de _is_watchtower_article (Fase 2.1)
Compara a lógica ANTIGA (bugada) vs NOVA (corrigida)
"""

import re
from urllib.parse import urlparse


def old_is_watchtower_article(url: str) -> bool:
    """Lógica ANTIGA — bugada (substring matching)"""
    return any(p in url for p in ["/wp", "/w", "/g", "/wp19", "/wp20", "/wp21", "/wp22", "/wp23", "/wp24", "/wp25", "/w19", "/w20", "/w21", "/w22", "/w23", "/w24", "/w25"])


def new_is_watchtower_article(url: str) -> bool:
    """Lógica NOVA — corrigida (regex ancorado no segmento)"""
    try:
        path = urlparse(url).path.rstrip("/")
        segments = [s for s in path.split("/") if s]

        for seg in segments[-2:]:
            if re.match(r"^(wp|w|g)\d+(-\d+)?$", seg, re.IGNORECASE):
                return True
        return False
    except Exception:
        return False


# Casos de teste: (URL, esperado_corrigido, descrição)
test_cases = [
    # Referências bíblicas — NÃO devem ser detectadas como Sentinela
    ('https://wol.jw.org/pt/wol/bc/r5/lp-t/40/31/31', False,
     'Referência bíblica Jeremias 31:31'),

    # Apostila/índice — NÃO devem ser detectadas como Sentinela
    ('https://wol.jw.org/pt/wol/d/r5/lp-t/202026249', False,
     'Documento apostila (ID numérico 202026249)'),

    # Publicações especiais — NÃO devem ser detectadas como Sentinela
    ('https://wol.jw.org/pt/wol/pc/r5/lp-t/bh/3/4', False,
     'Livro BH (brochura)'),
    ('https://wol.jw.org/pt/wol/pc/r5/lp-t/nwtsty/40/38/10', False,
     'NWT Study Edition (nwtsty)'),
    ('https://wol.jw.org/pt/wol/d/r5/lp-t/v202401/5', False,
     'Vídeo (v202401)'),

    # Sentinela — DEVEM ser detectadas
    ('https://wol.jw.org/pt/wol/pc/r5/lp-t/w2024/3', True,
     'Sentinela w2024'),
    ('https://wol.jw.org/pt/wol/d/r5/lp-t/w2024-03/5', True,
     'Sentinela w2024-03'),
    ('https://wol.jw.org/pt/wol/pc/r5/lp-t/wp202401/2', True,
     'Sentinela wp202401'),
    ('https://wol.jw.org/pt/wol/d/r5/lp-t/wp24/1', True,
     'Sentinela wp24'),

    # Despertai — DEVEM ser detectadas
    ('https://wol.jw.org/pt/wol/d/r5/lp-t/g22/3', True,
     'Despertai g22'),
    ('https://wol.jw.org/pt/wol/d/r5/lp-t/g22-05/3', True,
     'Despertai g22-05'),
]

print("=" * 90)
print("VALIDAÇÃO: Correção de _is_watchtower_article")
print("=" * 90)
print()

bugs_fixed = 0
all_pass = True

for url, expected, desc in test_cases:
    old_result = old_is_watchtower_article(url)
    new_result = new_is_watchtower_article(url)

    # Verifica se é teste que tinha bug na versão antiga
    is_bug_case = (old_result != expected)

    if new_result == expected:
        status = "✅ PASS"
        if is_bug_case:
            bugs_fixed += 1
            status += " (BUG CORRIGIDO!)"
    else:
        status = "❌ FAIL"
        all_pass = False

    # Extrai parte legível da URL para saída
    readable_url = url.replace("https://wol.jw.org/pt/wol/", "")

    print(f"{status}")
    print(f"  URL: {readable_url}")
    print(f"  Descrição: {desc}")
    print(f"  Resultado: NOVO={new_result}, ESPERADO={expected}")
    if is_bug_case:
        print(f"  Nota: ANTIGO={old_result} (bug!), NOVO={new_result} (corrigido)")
    print()

print("=" * 90)
print(f"RESULTADO: {bugs_fixed} bugs corrigidos em {len([t for t in test_cases if old_is_watchtower_article(t[0]) != t[1]])} casos de erro")
print(f"TODOS OS TESTES PASSARAM: {all_pass}")
print("=" * 90)
