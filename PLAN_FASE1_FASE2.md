# Plano Execução — Fase 1 + 2

## Fase 1: Limpeza de Código Morto

### 1.1 Remover point_parser.py

**Status**: PointParser está importado em orchestrator.py:30 mas nunca usado
- Verificado: grep -n "PointParser" orchestrator.py → linha 30 only (import)
- Não há chamada em nenhum lugar do orchestrator

**Ação**:
1. Apagar `dom_parser/point_parser.py`
2. Remover import em `orchestrator.py:30`
3. Verificar `dom_parser/__init__.py` para remover se exportado

### 1.2 Consolidar Fetcher → Orchestrator._fetch

**Status**: Dois implementações HTTP:
- `scraper/fetcher.py:Fetcher.fetch_html()` — sem retry, não usada
- `orchestrator.py:Orchestrator._fetch()` — com retry via retry_utils.retry_with_backoff, em uso

**Ação**:
1. Reescrever `scraper/fetcher.py` para usar `retry_with_backoff` do `retry_utils.py`
2. Chamar `Fetcher.fetch_html()` de `orchestrator._fetch()` ao invés de duplicar lógica
3. Manter mesmo comportamento, só reorganizar camadas

### 1.3 Remover alias build_week_url

**Status**: `scraper/week_url_builder.py:34-38` define `build_week_url()` como alias idêntico a `build_url()`
- Verificado: grep -rn "build_week_url" → só em week_url_builder.py
- Nenhum chamador externo

**Ação**:
1. Remover método `build_week_url()` de `WeekUrlBuilder`
2. Verificar se há imports que o referenciam (improvável)

---

## Fase 2: Corrigir _is_watchtower_article

### 2.1 Problema Identificado

**Arquivo**: `reference_resolver/resolver.py:85-87`

```python
def _is_watchtower_article(cls, url: str) -> bool:
    """Verifica se é artigo da Sentinela/Despertai (wp, w, g prefixes)"""
    return any(p in url for p in ["/wp", "/w", "/g", "/wp19", "/wp20", "/wp21", "/wp22", "/wp23", "/wp24", "/wp25", "/w19", "/w20", "/w21", "/w22", "/w23", "/w24", "/w25"])
```

**Bug**: `/w` é substring de `/wol/...`, portanto TODA URL do WOL passa (`/wol/` contém `/w`).

**Consequência**:
- Quase toda referência ativa `_fetch_publication_content()`
- Tenta extrair até 8000 chars de "publicação" de páginas que podem ser capítulos bíblicos, vídeos, etc.
- Segunda requisição HTTP desnecessária por referência
- full_text enviado ao prompt pode ser lixo

**PUB_PATTERNS**: Dicionário existe mas não é usado. Tem seu próprio regex com bug:
```python
"watchtower": re.compile(r"/wol/(?:bc|pc)/.*/wp\d+|w\d+"),
# Sem parênteses: equivale a (/wol/.../wp\d+) | (w\d+)
# O segundo ramo (w\d+) casa QUALQUER "w" + dígito em qualquer lugar da URL
```

### 2.2 Solução

**Estratégia**: Extrair o segmento de código de publicação do path e validar com regex ancorado.

Formato WOL típico: `/wol/{bc|pc}/{idioma}/{código_publicação}/...`

Exemplos:
- `/wol/pc/pt/2026445/` — wp2026445 (Sentinela)
- `/wol/bc/pt/40/31/31/` — nenhum código, é referência bíblica
- `/wol/pc/pt/nwtsty/docs/...` — nwtsty (NWT Study Edition, não Sentinela)

**Código novo**:
```python
@classmethod
def _is_watchtower_article(cls, url: str) -> bool:
    """
    Verifica se é artigo da Sentinela/Despertai (wp, w, g prefixes).
    Extrai o segmento de código de publicação e valida com regex ancorado.
    """
    import re
    # Extrai segmentos do path entre /wol/ e próxima barra
    match = re.search(r'/wol/(?:bc|pc)/[a-z]{2}/([a-z0-9]+)', url)
    if not match:
        return False
    
    code = match.group(1)
    # Verifica se é uma publicação Watchtower/Despertai (wp, w, g seguidos de dígitos)
    return bool(re.match(r'^[wg]\d+$|^wp\d+$', code))
```

**Corrigir PUB_PATTERNS** (ou remover se redundante):
- Se usar: corrigir regex para ter parênteses corretos
- Se não usar: remover da classe

**Decisão**: Remover PUB_PATTERNS se _is_watchtower_article estiver corrigido e em uso. Código morto.

### 2.3 Validação

**Antes da mudança**: Rodar e salvar `output/` com referências resolvidas
**Depois da mudança**: Comparar quantos `full_text` foram preenchidos

Esperado:
- Antes: ~80-90% das referências têm full_text (falsamente)
- Depois: ~5-10% das referências têm full_text (apenas Sentinela real)

---

## Ordem Execução

1. **Fase 1.1**: Apagar point_parser.py + remover import
2. **Fase 1.2**: Reescrever Fetcher + atualizar Orchestrator._fetch
3. **Fase 1.3**: Remover build_week_url alias
4. **Fase 2.1**: Corrigir _is_watchtower_article
5. **Fase 2.2**: Remover ou corrigir PUB_PATTERNS
6. **Fase 2.3**: Validar

---

## Risco & Reversibilidade

| Fase | Risco | Reversível | Notas |
|------|-------|-----------|-------|
| 1.1 | BAIXO | SIM (git) | point_parser nunca foi usado; safe delete |
| 1.2 | BAIXO | SIM (git) | Reorganização de código, mesmo comportamento |
| 1.3 | NENHUM | SIM (git) | Alias não usado; safe delete |
| 2.1 | **MÉDIO** | SIM | Afeta conteúdo enviado para IA; testar antes |
| 2.2 | BAIXO | SIM | Remove código morto |
| 2.3 | N/A | N/A | Apenas observação |

---

**Status**: Pronto para começar Fase 1.1

