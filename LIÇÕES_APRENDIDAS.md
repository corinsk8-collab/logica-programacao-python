# Lições Aprendidas — Projeto Reunião IA

> **Objetivo:** registrar os erros que realmente aconteceram (2026-09-14 e 2026-09-15) para não voltarem em futuras alterações. Se você vai mexer em `Reuniaoia.bat`, `config.env` ou `prompts/prompt_templates.py`, leia este arquivo antes.

> **Como reportar erro ou pedir mudança:** veja [COMO_COMUNICAR.md](COMO_COMUNICAR.md) — templates de 30s + checklist de validação.

**Última atualização:** 2026-09-15

---

## 1) Programa fecha sozinho após escolher o provedor

**Sintoma:** ao escolher `2` (9Router) ou outro provedor no menu, a janela some sem mensagem.

**Fato — causas reais encontradas:**
- `Reuniaoia.bat` chamava `python orchestrator.py --provider X` sem `if %errorlevel% neq 0` e sem `pause` no caminho de erro. Erros de API/rede viravam fechamento mudo.
- `orchestrator.py:main()` fazia `sys.exit(1)` imprimindo só `str(e)`, sem `traceback`. Impossível saber onde quebrou.
- Loader de `config.env` com `setlocal enabledelayedexpansion` + `goto` dentro de `for` quebrava e impedia o `set "%%a=%%b"`.

**Correção aplicada:**
- `Reuniaoia.bat` agora: verifica `where python`, faz `pip install -r requirements.txt >nul 2>&1`, carrega `config.env` com `for /f "usebackq eol=# tokens=1,* delims=="`, imprime bloco `[DEBUG]` com `[OK]/[FALTA]` por chave, evita `if defined` aninhado com `goto :check_*`, recarrega `config.env` antes do `python`, ativa `venv` se existir, captura `if %errorlevel% neq 0` com dicas e `pause`, e verifica `output\reuniao_*.json` / `pdfs\*.pdf`.
- `orchestrator.py:main()` agora: testa `requests.head("https://wol.jw.org/pt/wol")`, trata `KeyboardInterrupt → exit 130`, imprime `traceback.print_exc()` em erro.

**Como não repetir:**
- Nunca chame `python ...` no `.bat` sem capturar `%errorlevel%` e sem `pause` no erro.
- Nunca faça `sys.exit` sem `traceback` em `main()`.
- Teste o `.bat` escolhendo um provedor com chave inválida de propósito — tem que ficar parado no `pause`.

---

## 2) Tesouros cita "Leitura da Bíblia" / "Joias Espirituais"

**Sintoma:** discurso de Tesouros incluía leitura bíblica semanal e Joias, ou gerava 3 pontos quando deveria ser 1 discurso + sub-tópicos + `PERGUNTE-SE`. Exemplo correto desta semana (w38/2026):
```
1. Jeová recompensa quem sempre é obediente a ele (10 min)
   Muitos judeus obedeciam a Jeová só quando precisavam da ajuda dele. (Jer. 34:8-11; jr 49-50 §§ 13-14)
   Os recabitas fizeram exatamente o que Jonadabe tinha mandado. (Jer. 35:5, 6; jr 76 §§ 17-18)
   Jeová recompensou os recabitas pela obediência deles. (Jer. 35:18, 19; it “Recabitas” §§ 5-6)
   PERGUNTE-SE: 'Estou decidido a obedecer a Jeová mesmo quando parecer que a desobediência não vai me trazer problemas?'
```

**Fato — causa:**
- `dom_parser/article_parser.py:parse_article()` agrupa corretamente por seção `TESOUROS...` e cria 3 pontos numerados: `1. Jeová recompensa...`, `2. Joias espirituais`, `3. Leitura da Bíblia (th lição 5)`. Isso é o que a apostila publica.
- `orchestrator.py:_extract_parts()` converte cada `point` em `MeetingPart.itens` com `_is_point_title/_is_point_body`.
- `prompts/prompt_templates.py:TesourosTemplate` filtrava de forma fraca (só por keywords em título) e enviava os 3 pontos para a IA. A IA então incluía Leitura/Joias no discurso. `output/reuniao_2026_w38_parte1.json:prompt_usado` continha os 3.

**Correção aplicada (preparada em `prompts/prompt_templates.py.new`, a ativar):**
- Manter **apenas o primeiro ponto que NÃO contém** `joias` / `leitura da bíblia` → o discurso principal.
- Extrair `PERGUNTE-SE` do `body` desse discurso (ou, se não estiver nele, buscar em qualquer ponto).
- Deduplicar sub-tópicos mantendo ordem.
- Injetar `duration_minutes` (ex: 10 min) no título visível ao prompt.
- Prompt com seção `ESCOPO - O QUE INCLUIR E O QUE NÃO INCLUIR` explícita + exemplo exato da semana.

**Como não repetir:**
- Antes de alterar `TesourosTemplate`, abra `output/reuniao_YYYY_wWW_parte1.json` e verifique o campo `prompt_usado` — não pode conter `Leitura da Bíblia` nem `Joias`.
- Validação rápida: `python -c "from prompts.prompt_templates import build_prompt_for_part; ...; assert 'Leitura' not in prompt"` (sem chamar API).
- Se mudar `article_parser.py`, teste com HTML real da semana (via `WeekUrlBuilder` + `MeetingIndexParser`), não só com mock.

---

## 3) Pede chave mesmo com `config.env` preenchido

**Sintoma:** `[DEBUG]` mostra `[OK] NINEROUTER_KEY` mas logo depois `Cole sua chave 9Router (Enter=manual):`.

**Fato — 4 sub-causas encontradas (todas se aplicam a qualquer `*_API_KEY`):**
1. **BOM UTF-8** — arquivo salvo como `UTF-8 com BOM` (`EF BB BF`) faz a primeira chave virar `﻿GROQ_API_KEY`, e `for /f` não casa.
2. **Espaço no fim da linha** — `NINEROUTER_KEY=sk-...␣␣␣` (trailing space). `tokens=1,* delims==` carrega `sk-...␣␣␣`; `if defined` passa mas a API rejeita, ou o teste lógico falha.
3. **`setlocal` descartando vars** — `setlocal enabledelayedexpansion` sem `endlocal & set` descarta as vars antes do segundo load / `call python`.
4. **`if defined` aninhado dentro de `( )`** — `if "%PROVIDER%"=="9router" ( if not defined NINEROUTER_KEY (...) )` quebra no `cmd.exe` porque o parser expande tudo antes; o `defined` interno falha mesmo com var definida.

**Correção aplicada:**
- Reescrever `config.env` sem BOM e sem trailing space (8 linhas, `LF`).
- Loader simples e confiável:
  ```bat
  for /f "usebackq eol=# tokens=1,* delims==" %%a in ("%CONFIG_FILE%") do (
      if not "%%a"=="" if not "%%b"=="" set "%%a=%%b"
  )
  ```
- Remover `setlocal` do caminho de load ou, se usar, fazer `endlocal & set`.
- Trocar `if` aninhado por `goto :check_9router` / `:check_groq` etc. — sem parênteses.
- Recarregar `config.env` imediatamente antes de `python orchestrator.py`.
- Criar `verificar_chaves.py` + `VERIFICAR_CHAVES.bat` (mascara valor: só `len` e `prefixo`) e `LIMPAR_CONFIG.bat`.

**Como não repetir:**
- Salve `config.env` como **UTF-8 sem BOM**, sem linha vazia no fim, sem espaço após `=valor`.
- Nunca logue valor de chave. Use `verificar_chaves.py` (`[OK] GROQ_API_KEY: len=56 inicio=gsk_...`).
- Nunca aninhe `if defined` dentro de `( )` no `.bat` — use `goto` + rótulo.
- Sempre recarregue `config.env` antes de chamar `python`.

---

## 4) Duas pastas divergentes (`reuniao_ia` vs `Nova pasta/reuniao_ia`)

**Fato:** existem duas cópias do projeto. Em 2026-09-14, `Nova pasta\config.env` estava vazio enquanto `Documents\reuniao_ia\config.env` tinha as chaves. O atalho `Desktop\Reuniaoia.bat - Atalho.lnk` pode apontar para qualquer uma — não foi possível confirmar via `WScript.Shell` (PowerShell bloqueado temporariamente).

**Correção aplicada:** sincronizar `config.env` e `Reuniaoia.bat` nas duas pastas; adicionar `[DEBUG]` para revelar qual pasta/arquivo foi lido.

**Como não repetir:**
- Tratar `Documents\reuniao_ia` como **única fonte oficial**. Se precisar manter a cópia, documente o motivo ou remova-a.
- Antes de debugar "chave não carrega", verifique `TargetPath` do `.lnk` (clique direito → Propriedades → Destino) e o `[DEBUG]` impresso.

---

## 5) Ao corrigir um erro, outra parte sumiu (regressão)

**Sintoma:** ao corrigir Tesouros para não citar "Leitura da Bíblia", a parte **Joias Espirituais** sumiu — não aparecia no menu, no `--parte` e no JSON. Exatamente o caso relatado: "precisamos resolver algum erro e ele some com alguma parte".

**Fato — causa:**
- `dom_parser/article_parser.py` agrupa toda a seção `TESOUROS...` em `sections_data["TESOUROS..."]["points"]` com 3 pontos: `1. Jeová recompensa...`, `2. Joias...`, `3. Leitura...`.
- `orchestrator.py:PARTES_REUNIAO` tinha `"1"` como Tesouros e `"1b"` só em comentário, sem chave `subparte`. `argparse --parte` aceitava só `0,1,2,3,4,5,6` e `_extract_parts()` juntava os 3 pontos numa única `MeetingPart(1)`.
- O fix inicial de Tesouros filtrou `joias/leitura` **dentro da mesma parte** para o prompt não citar Leitura — correto para Tesouros, mas removeu Joias do pipeline inteiro. `prompts/prompt_templates.py:JoiasTemplate` existe, mas nunca era chamado.

**Correção aplicada (2026-09-15):**
- `PARTES_REUNIAO` agora tem `"1"` (Tesouros, discurso 10 min) **e** `"1b"` (`Joias Espirituais`, subparte de `TESOUROS...`, 10 min).
- `orchestrator.py:_extract_parts()` ignora `joia/leitura` ao montar `MeetingPart 1` e chama `parts.extend(_extract_joias(raw))`.
- Novo `orchestrator.py:_extract_joias()` cria `MeetingPart(1b)` só com os pontos cujo `title` contém `joia`.
- `argparse --parte` agora aceita `0,1,1b,2,3,4,5,6` e `_select_part()` aceita `1b` via `if escolha in PARTES_REUNIAO`.
- Teste: `python orchestrator.py --provider groq --year 2026 --week 38 --parte 1` → Tesouros sem Leitura/Joias; `--parte 1b` → Joias com `PERGUNTE-SE`.

**Como não repetir:**
- Nunca filtre pontos **removendo do `MeetingPart`** se outra parte depende deles — filtre só no prompt ou extraia como parte separada.
- Ao mexer em `PARTES_REUNIAO` ou `_extract_parts()`, verifique se todas as chaves `0,1,1b,2,3,4,5,6` continuam listadas no menu, no `argparse` e no `Reuniaoia.bat:PROV_NUM` quando aplicável.
- Checklist de regressão antes de commitar: rodar `python orchestrator.py --help` e confirmar `choices` + rodar `cli/main.py` e confirmar `1,1b,2,3...`.

---

## 6) Ao alterar algo, a parte preparada mistura vestígios de outras partes

**Sintoma:** seleciona Tesouros (1), mas o discurso vem com frases de Joias/Leitura; seleciona "Iniciando conversas (1ª)" (4) e vem conteúdo da 2ª ou de "Explicando crenças" (6). Relato do usuário: "você seleciona uma parte mas acaba tendo vestígio de outras partes dentro dela".

**Fato — causas mapeadas (2026-09-15):**

1. **`orchestrator.py:_extract_parts()` duplicava a seção** — `PARTES_REUNIAO` tinha `4,5,6` todos com `secao="FAÇA SEU MELHOR NO MINISTÉRIO"`. O loop criava 3 `MeetingPart` com **os mesmos `itens` (todos os points da seção)**. Filtrar só no prompt não basta se `pontos_completos` já está contaminado.

2. **Tesouros 1 continha Joias+Leitura** — `article_parser.py` agrupa `TESOUROS...` com 3 points (discurso+Joias+Leitura). `_extract_parts()` jogava os 3 em `MeetingPart(1)` até o fix da seção 5.

3. **`PartContext` sem `parte_numero`** — `prompts/prompt_templates.py` não sabia qual parte foi pedida; `MinisterioTemplate.build_prompt(ctx, parte_numero)` às vezes recebia `None`.

4. **`orchestrator.py:run()` injetou `_pertence_a_parte` inexistente** — chamada `if not _pertence_a_parte(...)` sem definir a função = `NameError` no pipeline.

5. **`prompts/prompt_templates.py.new` não ativado** — `Reuniaoia.bat`/`orchestrator.py` continuavam lendo o `.py` antigo (Tesouros com "3 pontos"), enquanto o fix correto estava só no `.new`.

**Correção aplicada (2026-09-15):**

- `PARTES_REUNIAO` mantém `"1"` (Tesouros discurso) e `"1b"` (Joias) separados; `_extract_parts()` agora:
  - Para `key=="1"` ignora `joia/leitura` ao montar `itens`.
  - Chama `parts.extend(_extract_joias(raw))` para `1b`.
  - Para `4,5,6` filtra `points` pelo título (`iniciando conversa` / `explicando crença` / posição) em vez de copiar a seção inteira.
- `prompts/prompt_templates.py:PartContext` ganha campo `parte_numero: Optional[str]`.
- `orchestrator.py:run()` remove helper inexistente; isolamento passa a ser feito **na extração**, não em filtro tardio; `ctx = PartContext(..., parte_numero=parte_numero)`.
- Ativa `prompts/prompt_templates.py.new` → `prompt_templates.py` (Tesouros 1 discurso + sub-tópicos + `PERGUNTE-SE`).
- Validação anti-contaminação em `validators/source_validator.py`: avisa se discurso de `1` contém "Joias"/"Leitura da Bíblia"/"th lição" que não estavam em `pontos_completos`.

**Como não repetir:**

- Nunca crie `MeetingPart` copiando a seção inteira quando a seção tem subpartes — filtre por `title`/`number`.
- Sempre valide que `PartContext.pontos_completos` contém **só** a parte pedida: `assert all("joia" not in p["title"].lower() for p in ctx...)` quando `parte=="1"`.
- Antes de commitar, gere os prompts sem chamar IA e verifique que `prompt_usado` de `1` não contém `Leitura` e o de `4` não contém texto de `5/6`.
- Não deixe `.new` pendente — ao criar fix, ative ou remova.

## 7) Partes preparadas não ficam de acordo com os prompts configurados (prompt drift)

**Sintoma:** altera `prompts/prompt_templates.py`, mas o discurso gerado parece ignorar a mudança — estrutura, abreviações (`Jer.`, `jr §§`) ou `PERGUNTE-SE` não aparecem.

**Fato — causas:**

1. **Template desatualizado em uso** — `.new` não ativado (seção 6.5) + `__pycache__/prompt_templates.cpython-*.pyc` com código antigo em cache.
2. **`PartContext` sem `parte_numero`** — `MinisterioTemplate` não recebia foco (`4` vs `5` vs `6`) e gerava prompt genérico.
3. **Sem teste de prompt** — pipeline só testado chamando a IA; prompt errado só aparece depois de gastar chamada.
4. **Sem versionamento do prompt no JSON** — `output/reuniao_*.json:prompt_usado` não tinha hash/versão para comparar com `prompt_templates.py`.

**Correção aplicada (2026-09-15):**

- Ativa `.new` e limpa `__pycache__` (`prompts/__pycache__/prompt_templates.*`, `orchestrator` cache).
- `PartContext.parte_numero` preenchido em `orchestrator.py:run()`.
- Novo helper `prompts/prompt_templates.py:_prompt_version()` (hash dos templates) gravado em `output/...json:prompt_version` e logado em `[8/8] Prompt v=...`.
- Teste rápido sem IA: `python -c "from prompts.prompt_templates import build_prompt_for_part; ...; assert 'PERGUNTE-SE' in prompt"` adicionado ao checklist.
- `validators/source_validator.py` avisa quando citações do discurso não estão em `pontos_completos` (prompt drift de fontes).

**Como não repetir:**

- Ao alterar `prompt_templates.py`: limpe `__pycache__`, rode teste de prompt sem IA e compare `prompt_version` no JSON.
- Nunca valide prompt só olhando PDF — abra `output/...json:prompt_usado` e `validacao`.
- Documente a mudança em `LIÇÕES_APRENDIDAS.md` nesta seção.

---

## Checklist antes de programar algo novo

- [ ] Li esta `LIÇÕES_APRENDIDAS.md` e a memória `licoes-aprendidas-reuniao-ia`.
- [ ] Rodei `VERIFICAR_CHAVES.bat` e confirmei `[OK]` sem trailing space/BOM.
- [ ] Testei `Reuniaoia.bat` escolhendo provedor com chave inválida — ficou no `pause` com dica.
- [ ] Se mexi em Tesouros: validei `prompt_usado` sem `Leitura`/`Joias` e com `PERGUNTE-SE`.
- [ ] Não commitei `config.env` (está no `.gitignore`); não loguei chaves.

## Referências

- `Reuniaoia.bat:16` — loader de `config.env`
- `orchestrator.py:13` — `load_dotenv(config.env)`
- `dom_parser/article_parser.py:108` — `parse_article()`
- `orchestrator.py:_extract_parts` + `prompts/prompt_templates.py:TesourosTemplate`
- `prompts/prompt_templates.py.new` — fix pendente de Tesouros (1 discurso + PERGUNTE-SE)
- `verificar_chaves.py` / `VERIFICAR_CHAVES.bat` / `LIMPAR_CONFIG.bat`
- `output/reuniao_2026_w38_parte1.json` — exemplo real com 3 pontos (discurso + Joias + Leitura)
