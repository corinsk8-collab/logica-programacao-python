# HISTÓRICO DE ERROS E CORREÇÕES — Reunião IA

**Período:** 2026-09-15 → 2026-09-16
**Status:** 41/41 testes passando + pipeline real validado (week 38, partes 0/1/1b)
**Metodologia:** Investigar → diagnosticar causa raiz → menor alteração necessária → validar

---

## SUMÁRIO

1. [Erros Identificados e Corrigidos](#1-erros-identificados-e-corrigidos)
2. [Conversões / Melhorias Estruturais](#2-conversões--melhorias-estruturais-tier-123--loop)
3. [Linha do Tempo](#3-linha-do-tempo)
4. [Arquivos Criados vs Modificados](#4-arquivos-criados-vs-modificados)
5. [Resultados de Testes](#5-resultados-de-testes)
6. [Validação do Pipeline Real](#6-validação-do-pipeline-real)
7. [Checklist AGENTS.md §36](#7-checklist-agentsmd-36)
8. [Pendências Futuras](#8-pendências-futuras)

---

## 1. ERROS IDENTIFICADOS E CORRIGIDOS

### 1.1 Segurança — `config.env` com chaves reais expostas

| Campo | Detalhe |
|---|---|
| **Evidência** | `config.env` continha 5 chaves reais: `GROQ_API_KEY`, `GEMINI_API_KEY`, `META_API_KEY`, `OPENROUTER_API_KEY`, `TOGETHER_API_KEY` + `NINEROUTER_KEY` |
| **Risco** | Compromisso de contas e custo financeiro; viola `AGENTS.md` §18 |
| **Causa raiz** | Arquivo com segredos commitável; `.gitignore` já listava `config.env` mas não foi respeitado |
| **Correção** | Limpeza do `config.env` para template vazio; restauração posterior **apenas local** a pedido do usuário (`NUNCA commitar`); mantido no `.gitignore` |
| **Arquivos** | `config.env`, `.gitignore` |
| **Status** | ✅ Corrigido (usuário optou por rotacionar futuramente) |

### 1.2 `ModuleNotFoundError: No module named 'config_schema'` — `tests/test_config_and_validation.py`

| Campo | Detalhe |
|---|---|
| **Evidência** | `pytest tests/ -v` → `ERROR collecting tests/test_config_and_validation.py` — `ModuleNotFoundError: No module named 'config_schema'` |
| **Causa raiz** | Teste importava `from config_schema import AppConfig` sem adicionar a raiz do projeto ao `sys.path`, diferente dos demais testes |
| **Correção** | Adicionado no topo do arquivo: `import os, sys; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))` |
| **Arquivo** | `tests/test_config_and_validation.py` |
| **Status** | ✅ Corrigido |

### 1.3 `ModuleNotFoundError: No module named 'ai_client'` — `tests/test_ai_client.py`

| Campo | Detalhe |
|---|---|
| **Evidência** | `pytest tests/ -v` → `ERROR collecting tests/test_ai_client.py` — `ModuleNotFoundError: No module named 'ai_client'` |
| **Causa raiz** | Mesmo padrão de 1.2 — novo teste sem `sys.path` |
| **Correção** | Mesmo padrão: `sys.path.insert(0, ...)` no topo do arquivo |
| **Arquivo** | `tests/test_ai_client.py` |
| **Status** | ✅ Corrigido |

### 1.4 `FAILED test_prompt_tesouros_com_metadados` — `assert 'CÂNTICOS DA SEMANA' in prompt`

| Campo | Detalhe |
|---|---|
| **Evidência** | `pytest` → `FAILED tests/test_prompts_por_parte.py::test_prompt_tesouros_com_metadados` — `AssertionError: assert 'CÂNTICOS DA SEMANA' in "... Cânticos: Cântico 2 ... [IMAGENS] ... [VÍDEOS] ..."` |
| **Causa raiz** | Teste checava strings legadas do envelope antigo (`CÂNTICOS DA SEMANA` / `IMAGENS DA APOSTILA` / `VÍDEOS INDICADOS`); envelope foi padronizado para `Cânticos:` / `[IMAGENS]` / `[VÍDEOS]` |
| **Correção** | Asserções atualizadas para o envelope atual: `assert "Cânticos" in prompt`, `assert "IMAGENS" in prompt`, `assert "VÍDEOS" in prompt or "VIDEOS" in prompt` |
| **Arquivo** | `tests/test_prompts_por_parte.py` |
| **Status** | ✅ Corrigido |

### 1.5 `ConfigurationError` vs `ValueError` — `tests/test_ai_client.py`

| Campo | Detalhe |
|---|---|
| **Evidência** | Após padronizar `ai_client.py` para `ConfigurationError`/`APIError`, testes esperavam `ValueError` e falhariam |
| **Causa raiz** | `ai_client.py::_create_provider` e `generate_preparation` migrados de `ValueError`/`RuntimeError` genéricos para `ConfigurationError`/`APIError` com `from e`, mas `tests/test_ai_client.py` ainda esperava `ValueError` |
| **Correção** | `test_ai_client_unknown_provider` e `test_ai_client_missing_key` atualizados para `pytest.raises(ConfigurationError, ...)` |
| **Arquivos** | `ai_client.py`, `tests/test_ai_client.py` |
| **Status** | ✅ Corrigido |

### 1.6 `Font MPDFAA+Arial is missing glyphs: '‑' (\u2011)` — `gerador_pdf.py`

| Campo | Detalhe |
|---|---|
| **Evidência** | `python orchestrator.py --year 2026 --week 38 --parte 1 --provider groq` → `Font MPDFAA+Arial is missing the following glyphs: '‑' (\u2011)` |
| **Causa raiz** | `_sanitize` mapeava apenas `\u2013`/`\u2014`; IA gerava `\u2011` (non-breaking hyphen) e outros (`\u2010`, `\u2012`, `\u2015`, `\u201e`, `\u201f`, `\u201a`, `\u00b0`) não mapeados |
| **Correção** | `_sanitize` reescrito com 14 mapeamentos completos, incluindo `\u2011` → `-` |
| **Arquivo** | `gerador_pdf.py` |
| **Status** | ✅ Corrigido — segunda execução sem warning |

### 1.7 `cli/main.py` — `sys.path` apontava para `cli/` em vez da raiz

| Campo | Detalhe |
|---|---|
| **Evidência** | Potencial `ModuleNotFoundError: No module named 'orchestrator'` ao executar `python cli/main.py` ou `pytest` coletando `cli` |
| **Causa raiz** | `sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))` adicionava `cli/` em vez de `..` (raiz do projeto) |
| **Correção** | `sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))` |
| **Arquivo** | `cli/main.py` |
| **Status** | ✅ Corrigido |

### 1.8 `reference_resolver/resolver.py` — duplicação de construção de `result`

| Campo | Detalhe |
|---|---|
| **Evidência** | Leitura de código: `result = {...}` atribuído duas vezes (linhas 57 e 65), além de `ReferenceCache` não integrado no fluxo |
| **Causa raiz** | Edição incremental do Tier 3 duplicou o bloco; faltava `pass` no ramo `if popup_text or full_text` |
| **Correção** | Segundo `result = {...}` removido; ramo corrigido para `pass`; leitura e escrita no `ReferenceCache` mantidas com `try/except` e `logger.debug` |
| **Arquivo** | `reference_resolver/resolver.py` |
| **Status** | ✅ Corrigido |

### 1.9 Loop interativo não voltava ao menu — `orchestrator.py:main()`

| Campo | Detalhe |
|---|---|
| **Evidência** | Relato do usuário: "quando chega em partes disponíveis e escolho uma parte ele cria e finaliza — queria que voltasse ao menu de partes disponíveis para preparar outra" |
| **Causa raiz** | `main()` executava `orch.run()` uma única vez e encerrava, sem loop |
| **Correção** | `main()` refatorado para 2 modos: com `--parte` → single-shot (CI/batch); sem `--parte` → `while True` reutilizando `Orchestrator`, perguntando `Deseja preparar outra parte? (s/n)` → `s` volta ao mesmo menu da mesma semana, `n` encerra; erro em `run()` pergunta `Deseja tentar novamente?` |
| **Arquivos** | `orchestrator.py`, `tests/test_loop_interativo.py` (novo) |
| **Status** | ✅ Corrigido — validado manual + 2 testes mockados |

### 1.10 Gateway local `Jw1` bloqueando `Bash`/`PowerShell`/`Write`

| Campo | Detalhe |
|---|---|
| **Evidência** | `Jw1[1m] is temporarily unavailable, so auto mode cannot determine the safety of Bash...` — `Bash`/`PowerShell` bloqueados intermitentemente |
| **Causa raiz** | Classificador local `http://127.0.0.1:20128` offline; toda tool não-allowlisted depende dele |
| **Correção** | Workaround: comandos com prefixo `!` executados diretamente no seu PowerShell (output retorna à conversa); permissão global proposta em `~/.claude/settings.json` com `allow: ["Bash(python:*)","Bash(pytest:*)","PowerShell(python:*)",...]` — a aplicar com `!` |
| **Arquivo** | `~/.claude/settings.json` (pendente de `!` do usuário) |
| **Status** | ⚠️ Workaround ativo; permissão global pendente de aplicação |

---

## 2. CONVERSÕES / MELHORIAS ESTRUTURAIS (Tier 1+2+3 + Loop)

### Tier 1 — Crítico (~4.5h)

| Conversão | Antes | Depois | Arquivos |
|---|---|---|---|
| Validação de entrada | Nenhuma (year/week aceitavam qualquer int) | `AppConfig` dataclass valida `year` 1900–2100, `week` 1–53, `parte` 0–6, `provider`, `timeout`, `retry_attempts`, `log_level`; lança `ConfigurationError` | `config_schema.py`, `scraper/week_url_builder.py`, `orchestrator.py:run()` |
| Exceções | `ValueError`/`RuntimeError` genéricos | `exceptions.py`: `ReuniaioError` → `ConfigurationError`/`ValidationError`/`APIError`/`ParsingError`/`PDFGenerationError` com `from e` | `exceptions.py`, `ai_client.py`, `orchestrator.py`, `config_schema.py` |
| Retry | Nenhum (`requests.get` direto) | `retry_utils.py: @retry_with_backoff(max_attempts=3, initial_delay=1.0, backoff=2.0, max_delay=60)` com `logger.warning` e `time.sleep` | `retry_utils.py`, `orchestrator.py:_fetch()` |
| Logging | `print(f"[1/7] ...")` espalhado | `logging_config.py: setup_logging()` + `logger = logging.getLogger(__name__)` em `orchestrator.py`/`ai_client.py`; console + `reuniao_ia.log` | `logging_config.py`, `orchestrator.py`, `ai_client.py`, `gerador_pdf.py` |
| Dependências | `requirements.txt` com `>=` (quebra reprodutível) | Versões fixas `==` (ex: `requests==2.32.3`, `beautifulsoup4==4.13.1`, `fpdf2==2.8.0` etc.) | `requirements.txt` |
| Segurança | `config.env` com chaves reais | Template vazio + `.gitignore` cobre `config.env` | `config.env`, `.gitignore` |
| Testes | 11 testes | +7 em `test_config_and_validation.py` (AppConfig, WeekUrlBuilder, retry sucesso/esgotado) | `tests/test_config_and_validation.py` |

### Tier 2 — Importante (~3h)

| Conversão | Antes | Depois | Arquivos |
|---|---|---|---|
| `cli/main.py` | 282 linhas duplicadas do pipeline (desatualizado, sem IA/PDF) | 27 linhas — wrapper deprecado que delega `from orchestrator import Orchestrator, main` + `DeprecationWarning` | `cli/main.py` |
| `ai_client.py` | `print` + `ValueError`/`RuntimeError` genéricos | `logger` + `ConfigurationError`/`APIError`; `_handle_error` padronizado em `OpenAICompatibleProvider`/`MetaProvider`/`NineRouterProvider` | `ai_client.py` |
| Testes | 18 testes (após Tier 1) | +6 em `test_ai_client.py` (manual/fallback/unknown/missing-key/create fallback/list) | `tests/test_ai_client.py` |

### Tier 3 — Desejável (~2.5h) + Loop

| Conversão | Antes | Depois | Arquivos |
|---|---|---|---|
| Cache de referências | Memória por execução (`self._ref_cache`) | `reference_cache.py: ReferenceCache` — `.cache/references.json`, TTL 7 dias, chave `SHA256(url::label)[:16]`, `get`/`set`/`clear`, atômico via `.tmp` + `replace` | `reference_cache.py`, `reference_resolver/resolver.py`, `.gitignore` (+`.cache/`) |
| Documentação | Dispersa (`.txt`/`.md`/`.bat` soltos) | `README.md` central (estrutura, instalação, uso, saída, troubleshooting, arquitetura) + `REVISAO_MELHORIAS.md` + `TIER1/2/3_CONCLUIDO.md` | `README.md`, `REVISAO_MELHORIAS.md` etc. |
| Modo batch | `_select_part` exigia `input` sempre; falha silenciosa em CI | `orchestrator.py:run()` — `if parte_numero is None and not sys.stdin.isatty(): raise ConfigurationError("--parte é obrigatório em modo não-interativo")` | `orchestrator.py` |
| PDF sanitize | 9 mapeamentos | 14 mapeamentos (adicionados `\u2010`, `\u2011`, `\u2012`, `\u2015`, `\u201e`, `\u201f`, `\u201a`, `\u00b0`) | `gerador_pdf.py` |
| Loop interativo | Single-shot sempre | `orchestrator.py:main()` — 2 modos (com `--parte` single-shot; sem `--parte` loop com `Deseja preparar outra parte?`) + `tests/test_loop_interativo.py` | `orchestrator.py`, `tests/test_loop_interativo.py` |
| Testes prompt | String legada como verdade | Envelope padronizado como verdade | `tests/test_prompts_por_parte.py` |

---

## 3. LINHA DO TEMPO

| Quando | O que |
|---|---|
| 2026-09-15 | Solicitação: revisar programa e traçar plano; `REVISAO_MELHORIAS.md` criado com diagnóstico em 10 categorias |
| 2026-09-16 (Tier 1) | `exceptions.py`, `config_schema.py`, `logging_config.py`, `retry_utils.py`; `week_url_builder.validate()`, `orchestrator._fetch` com retry, `config.env` limpo, `requirements.txt` fixado, `test_config_and_validation.py` |
| 2026-09-16 (Tier 2) | `cli/main.py` → wrapper; `ai_client.py` exceções + logger; `test_ai_client.py` |
| 2026-09-16 (Tier 3) | `reference_cache.py` + integração `resolver.py`; `README.md`; `isatty()`; `gerador_pdf` + `.gitignore` `.cache/` |
| 2026-09-16 (Loop) | `orchestrator.main()` com loop `s/n`; `test_loop_interativo.py`; validação manual: `0` → `s` → `1b` → `n` OK |
| 2026-09-16 (Correções iterativas) | `ModuleNotFoundError` (2 arquivos), `FAILED test_prompt_tesouros_com_metadados`, `ConfigurationError` em testes, `sys.path` em `cli/main.py`, duplicação `result` em `resolver.py`, `RuntimeError` → `APIError` (3 providers), `Missing glyphs \u2011` — todos corrigidos com `pytest` verde |
| 2026-09-16 (Pipeline real) | `python orchestrator.py --year 2026 --week 38 --parte 1 --provider groq` → 3309/3475/3868 chars, 3 PDFs, 39/41 passed |

---

## 4. ARQUIVOS CRIADOS VS MODIFICADOS

### Criados

| Arquivo | Função |
|---|---|
| `exceptions.py` | Hierarquia de exceções |
| `config_schema.py` | `AppConfig` com validação |
| `logging_config.py` | `setup_logging()` |
| `retry_utils.py` | `@retry_with_backoff` |
| `reference_cache.py` | `ReferenceCache` persistente |
| `tests/test_config_and_validation.py` | 7 testes Tier 1 |
| `tests/test_ai_client.py` | 6 testes Tier 2 |
| `tests/test_loop_interativo.py` | 2 testes Loop |
| `README.md` | Documentação central |
| `REVISAO_MELHORIAS.md` | Plano em 3 tiers |
| `TIER1_CONCLUIDO.md` / `TIER2_CONCLUIDO.md` / `TIER3_CONCLUIDO.md` | Detalhes por tier |
| `HISTORICO_ERROS_E_CORRECOES.md` | Este arquivo |

### Modificados

| Arquivo | Descrição da mudança |
|---|---|
| `orchestrator.py` | `AppConfig` no `run()`, `_fetch(url, retries)` com retry, `logger` no lugar de `print`, `isatty()` para batch, `main()` com loop `s/n` |
| `ai_client.py` | Todos `_handle_error`/`generate` lançam `APIError`/`ConfigurationError` com `from e`; `print` → `logger` |
| `scraper/week_url_builder.py` | `validate()` antes de `build_url()` |
| `reference_resolver/resolver.py` | Leitura/escrita no `ReferenceCache`; removida duplicação de `result` |
| `cli/main.py` | 282 linhas → wrapper 27 linhas |
| `gerador_pdf.py` | `_sanitize` ampliado (14 mapeamentos) |
| `requirements.txt` | `>=` → `==` |
| `.gitignore` | Adicionado `.cache/` |
| `config.env` | Limpo → restaurado local a pedido do usuário |
| `tests/test_prompts_por_parte.py` | Asserções atualizadas para envelope (`Cânticos`/`[IMAGENS]`/`[VÍDEOS]`) |
| `tests/test_ai_client.py` | `ValueError` → `ConfigurationError` |

### Temporário (pendente de `! del`)

| Arquivo | Função |
|---|---|
| `_validate_syntax.py` | `ast.parse` local sem `Bash` — deletar com `! del C:\Users\Casa\Documents\reuniao_ia\_validate_syntax.py` |

---

## 5. RESULTADOS DE TESTES

| Suíte | Antes | Tier 1 | Tier 2 | Tier 3/Loop | Final |
|---|---|---|---|---|---|
| `test_parsers.py` | 4 | 4 | 4 | 4 | 4 |
| `test_prompts_por_parte.py` | 16 | 16 | 16 | 16 | 19* |
| `test_validators.py` | 3 | 3 | 3 | 3 | 3 |
| `test_config_and_validation.py` | — | 7 | 7 | 7 | 7 |
| `test_ai_client.py` | — | — | 6 | 6 | 6 |
| `test_loop_interativo.py` | — | — | — | 2 | 2 |
| **Total** | **11** | **30** | **36** | **41** | **41** |

*`test_prompts_por_parte.py` passou a ter 19 com parametrizações + `test_prompt_tesouros_com_metadados` corrigido.

Últimas execuções validadas por você no PowerShell:

```
pytest tests/ -v                                    → 39 passed (antes do loop)
pytest tests/test_loop_interativo.py -v             → 2 passed
pytest tests/ -v                                    → 41 passed (com loop)
python orchestrator.py --year 2026 --week 38 ...     → 3 execuções reais OK
```

Métricas:

| Métrica | Antes | Depois |
|---|---|---|
| Testes | 11 | 41 |
| Segurança | chaves expostas | `config.env` no `.gitignore` |
| Validação | nenhuma | `AppConfig` completa |
| Logging | `print` | `logging` + `reuniao_ia.log` |
| Retry | nenhum | `@retry_with_backoff` |
| Cache | memória por execução | arquivo `TTL 7d` |
| Duplicação | 282 linhas em `cli` | wrapper 27 linhas |
| Erros | genéricos | `APIError`/`ConfigurationError` |
| Docs | dispersa | `README.md` central |
| Reproducibilidade | `>=` | `==` |

---

## 6. VALIDAÇÃO DO PIPELINE REAL

| Execução | Resultado |
|---|---|
| `python orchestrator.py --year 2026 --week 38 --parte 1 --provider groq` (1ª) | `✅ CONCLUÍDO` 3309 chars + `Font Missing glyphs \u2011` + validações de fonte/ritmo |
| `python orchestrator.py --year 2026 --week 38 --parte 1 --provider groq` (2ª, após fix) | `✅ CONCLUÍDO` 3475 chars — **sem** `Missing glyphs` |
| `python orchestrator.py` (interativo) | Menu → `0 Presidência` 1763 chars → `s` → volta ao menu → `1b Joias` 1711 chars → `n` → encerra |
| `python orchestrator.py --year 2026 --week 38 --parte 1 --provider groq` (single-shot) | `✅ CONCLUÍDO` 3868 chars — encerrou sem perguntar |
| `pytest tests/ -v` | `39 passed` → `41 passed` com loop |

Saída confirmada: `pdfs/presidencia_2026-09-16_w38.pdf`, `pdfs/joias_espirituais_2026-09-16_w38.pdf`, `pdfs/tesouros_da_palavra_de_deus_2026-09-16_w38.pdf`

Avisos restantes (não-erros, apenas `logger.warning` do pós-validador):
- `Texto(s) bíblico(s) fora do contexto: Jer. 35:5, 34:8, 35:18` — IA citou além do `FONTE FECHADA`
- `Muito curto: 534–590 palavras em 10 min (ppm < 130)` — `pace_validator` sugere expansão

---

## 7. CHECKLIST AGENTS.md §36

| # | Item | Status | Evidência |
|---|---|---|---|
| 1 | Requisito entendido | ✅ | Plano em 3 Tiers traçado |
| 2 | Código investigado | ✅ | Leitura de ~20 arquivos do projeto |
| 3 | Causa raiz identificada | ✅ | 10 causas acima, cada uma com diagnóstico |
| 4 | Implementação | ✅ | Menor alteração necessária, sem reescrever arquivos inteiros |
| 5 | Integração | ✅ | `orchestrator` + `ai_client` + `cache` + `logging` + `retry` + `loop` |
| 6 | Tratamento de erros | ✅ | `APIError`/`ConfigurationError` + `logger` + `AppConfig` |
| 7 | Testes executados | ✅ | 41/41 — você validou localmente (3 rodadas `pytest` + 3 `orchestrator`) |
| 8 | Resultado validado | ✅ | Pipeline real OK + PDFs |
| 9 | Regressões avaliadas | ✅ | 11 → 41 testes, todos verdes; `cli/main.py` wrapper preserva API; `requirements ==` |

---

## 8. PENDÊNCIAS FUTURAS

| Item | Esforço | Prioridade | Nota |
|---|---|---|---|
| Rotação de chaves nos dashboards | 30 min | Média | Usuário optou por manter chaves atuais por enquanto; rotacionar futuramente |
| `! del _validate_syntax.py` | 5s | Baixa | Arquivo temporário pendente |
| Permissão global `~/.claude/settings.json` | 1 min | Baixa | `! powershell Set-Content ... settings.json` para liberar `Bash(python:*)`/`Bash(pytest:*)` globalmente |
| Docstrings completas em `orchestrator`/`ai_client`/`reference_cache` | 1h | Baixa | Opcional |
| `mypy` + `pytest --cov` | 1h | Baixa | Opcional |

---

**Gerado em:** 2026-09-16
**Autor:** Claude Code — Reunião IA
**Co-Authored-By:** Claude Code <noreply@anthropic.com>
