# PLANO — Fase 3: DOM Traversal + Logging

**Objetivo**: Melhorar parser de artigos para evitar duplicação de conteúdo por aninhamento DOM.

---

## Problema Atual (Linhas 181-278 de article_parser.py)

```python
relevant_elements = article.find_all(["h2", "h3", "p", "li", "div"])  # Achatado!

for elem in relevant_elements:
    # ... lógica ...
    if not current_point["body"] or current_point["body"][-1] != elem_text:
        current_point["body"].append(elem_text)  # Dedup só de consecutivas idênticas
```

**Problema**:
- `find_all()` retorna lista plana sem respeitar hierarquia
- Um `<div>` pai contendo `<p>corpo1</p>` aparece separado
- Se há `<div><p>corpo</p><p>corpo</p></div>`, o texto pode aparecer 2-3x
- Deduplicação atual (`body[-1] != elem_text`) só pega duplicatas consecutivas

**Exemplo real**:
```html
<h3><strong>1. Título</strong></h3>
<p>Corpo parágrafo 1</p>
<div class="infobox">
  <p>Corpo parágrafo 1</p>  <!-- Repetido! -->
  <ul><li>Item 1</li></ul>
</div>
```

Output ATUAL: `["1. Título", "Corpo parágrafo 1", "Corpo parágrafo 1", "Item 1"]` (duplicado)

---

## Solução: Travessia por Irmãos (Siblings)

Após encontrar um título (h3 com `<strong>`), pegar todos os elementos **irmãos** seguintes até encontrar o próximo título ou cabeçalho de seção.

```python
# Encontra o título
if elem.name == "h3" and elem.find("strong"):
    # ... processar título ...
    
    # Agora pega os irmãos até o próximo título
    sibling = elem.find_next_sibling()
    while sibling:
        if sibling.name == "h3" and sibling.find("strong"):
            break  # Próximo ponto encontrado
        if is_section_header(sibling):
            break  # Próxima seção
        
        # Processar sibling
        text = get_text_content(sibling)
        if text and text != current_point["title"]:
            current_point["body"].append(text)
        
        sibling = sibling.find_next_sibling()
```

**Vantagens**:
1. ✅ Respeita hierarquia — não pega `<div>` pai + filhos
2. ✅ Evita duplicação — cada irmão processado uma única vez
3. ✅ Ordem garantida — irmãos em ordem de aparição
4. ✅ Mais eficiente — não varre todo o artigo múltiplas vezes

---

## Estrutura de Implementação

### 3.1 Refatorar `parse_article()` — Linhas 181-289

**Antes**:
```python
relevant_elements = article.find_all(["h2", "h3", "p", "li", "div"])
for elem in relevant_elements:
    # ... lógica monolítica ...
```

**Depois**:
```python
# Passa os cabeçalhos de seção como âncoras
for h2 in article.find_all("h2"):
    if is_section_header(get_text_content(h2)):
        # Processa seção encontrando h3 irmãos
        for h3 in h2.find_next_siblings("h3"):
            if h3.find("strong"):
                # Processa pontos por irmãos até próximo h3/h2
                # ...
```

Ou: criar método privado `_process_section_by_siblings()` para clareza.

### 3.2 Adicionar Logging DEBUG

Em cada passo significativo:
```python
logger.debug(f"Seção encontrada: {sec}")
logger.debug(f"Ponto {numero}: '{titulo}' ({duracao} min, {len(refs)} refs)")
logger.debug(f"  Corpo: {len(body)} parágrafos")
```

---

## Arquivos Alterados

| Arquivo | Mudanças | Esforço |
|---------|----------|---------|
| `dom_parser/article_parser.py` | Refatorar `parse_article()` (linhas 181-289) + adicionar método `_process_section_by_siblings()` + logging DEBUG | ~2h |
| `logging_config.py` | Já existe; verificar se DEBUG está ativo | ~15min |

---

## Risco & Validação

| Aspecto | Avaliação |
|---------|-----------|
| **Risco de regressão** | MÉDIO — muda lógica principal de parsing |
| **Reversibilidade** | SIM (git) |
| **Testes necessários** | SIM — executar `test_parsers.py` contra HTML real/mock |
| **Validação** | Comparar `output/reuniao_*.json` antes/depois — quantos parágrafos duplicados foram eliminados |

---

## Próximas Fases (após Fase 3)

- **Fase 4**: Detectar página de bloqueio anti-bot do WOL em `_fetch()`
- **Fase 5**: Mover `r5/lp-t` para `config.py` + criar fixtures + testes

---

**Status**: Pronto para implementação

Continuar? (S/N, em resposta)
