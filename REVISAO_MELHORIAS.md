# REVISÃO DO PROJETO REUNIÃO IA — PLANO DE MELHORIAS

**Data da Revisão**: 2026-09-16  
**Última Atualização**: 2026-09-16 — Fases 1-5b + hotfix + limpeza 1+2 concluídas (commits `9e7120e`, `6dbffbb`, `f867b1e`, `00de73a`; `13/13` testes verdes)  
**Status**: ✅ Tier 1 concluído · ⚠️ Tier 2 parcial · Tier 3 pendente  
**Princípios**: Investigar antes de assumir | Causa raiz, não sintoma | Menor alteração necessária

---

## 1. ACHADOS — SEGURANÇA (CRÍTICO)

### 1.1 config.env com chaves reais no repositório

**Problema**: Arquivo `config.env` contém chaves de API reais (GROQ, Gemini, Meta, OpenRouter, Together, 9Router).

```
config.env (EXPOSTO):
- GROQ_API_KEY=gsk_***REDACTED***
- GEMINI_API_KEY=AQ.***REDACTED***
- META_API_KEY=LLM_***REDACTED***
- ... e outras 3 chaves
```

**Risco**: Compromisso de contas, fraude de API, custo financeiro.

**Solução (Imediato)**:
1. Revogar todas as chaves imediatamente
2. Gerar novas chaves em cada provedor
3. Adicionar `config.env` ao `.gitignore` (já existe, mas não foi respeitado)
4. Manter apenas `config.env.example` (sem chaves)

**Status (2026-09-16)**: ✅ **Parcial** — chaves mascaradas em `REVISAO_MELHORIAS.md`/`SOLUCAO_CHAVES.txt` (`***REDACTED***`, commits `9e7120e`/`00de73a`), `.gitignore` já tem `config.env`. ⚠️ **Pendente real:** rotação nos provedores (Groq/Gemini/Meta/OpenRouter/Together/9Router) — só mascarar não invalida chaves vazadas.

**Ação**: Marcar como **URGENTE — ANTES DE QUALQUER OUTRO TRABALHO**

---

## 2. ACHADOS — ARQUITETURA

### 2.1 Duplicação: cli/main.py vs orchestrator.py — ⏳ Pendente (Tier 2)

**Problema**: Dois pontos de entrada desatualizados:
- `cli/main.py` — versão antiga, não usa IA, foca em JSON
- `orchestrator.py` — versão nova, com IA, prompts elaborados, PDF, validações

**Estado atual**:
- `orchestrator.py` é a versão "viva" (43.5 KB, bem mantida)
- `cli/main.py` é legado (282 linhas, desatualizada)

**Impacto**: 
- Confusão sobre qual usar
- `cli/main.py` não tira proveito de melhorias recentes
- Manutenção duplicada

**Status (2026-09-16)**: ⏳ **Não iniciado** — fora do escopo Fases 1-5b.

**Solução**:
- Depreciar `cli/main.py` ou refatorar para ser wrapper de `orchestrator.py`
- Clarificar no README que `orchestrator.py` é a entrada principal
- Considerar remover `cli/main.py` em próxima versão após avisar usuários

---

### 2.2 Falta de validação de entrada — ✅ Concluído (Fase 5, `config.py`/`WeekUrlBuilder`)

**Problema**: Sem validação de ano/semana fornecidas.

**Exemplos**:
```python
# orchestrator.py linha 443-448
if year is None:
    year = datetime.now().year
if week is None:
    week = datetime.now().isocalendar()[1]
# Mas: sem validação se year > 2099 ou week > 53
```

**Status (2026-09-16)**: ✅ **Concluído** — `WeekUrlBuilder.validate()` (1900-2100 / 1-53) + `config_schema.AppConfig`; `config.py:WOL_SEGMENT`/`WOL_DOC_SEGMENT`/`SENTINEL_DOC_ID` centralizados (`00de73a`).

**Risco**: Erros confusos na API do jw.org ou geração de URLs inválidas.

**Solução**:
```python
def validate_year_week(year: int, week: int):
    if not (1900 <= year <= 2100):
        raise ValueError(f"Ano inválido: {year}. Deve estar entre 1900 e 2100.")
    if not (1 <= week <= 53):
        raise ValueError(f"Semana inválida: {week}. Deve estar entre 1 e 53.")
```

---

### 2.3 Tratamento de cache inconsistente — ⚠️ Parcial

**Problema**: 
- `_ref_cache` criado dinamicamente como atributo instância (linha 841)
- `_sentinela_cache` similar (linha 483)
- Sem limite de tamanho, sem TTL, sem logging

**Status (2026-09-16)**: ⚠️ **Parcial** — `reference_cache.py` existe (persistente), mas `orchestrator._ref_cache`/`_sentinela_cache` continuam ad-hoc sem TTL/logging de hit/miss.

**Impacto**: 
- Crescimento ilimitado de memória em execuções longas
- Difícil debugar se cache foi usado

**Solução**:
- Usar classe `Cache` dedicada com limite de tamanho
- Adicionar logging de hits/misses
- TTL opcional

---

### 2.4 Logs e debug insuficientes — ✅ Concluído (Fase 3 + `logging_config.py`)

**Problema**: 
- Prints misturados com lógica (não segue padrão de logging)
- Sem níveis de severidade (DEBUG, INFO, WARNING, ERROR)
- Difícil rastrear o que aconteceu em execução automática

**Status (2026-09-16)**: ✅ **Concluído** — `logging_config.py` + `logger.info/debug` em `orchestrator.py`/`dom_parser/article_parser.py` (`[ArticleParser] Secao encontrada` etc.).

**Exemplo** (orchestrator.py):
```python
print(f"[1/7] URL índice: {week_url}")  # Funciona, mas não é profissional
print(f"[DEBUG] {pname} falhou: {e}")   # Em ai_client.py, linha 312
```

**Solução**:
```python
import logging
logger = logging.getLogger(__name__)
logger.info(f"URL índice: {week_url}")
logger.debug(f"Provedor {pname} falhou: {e}")
```

---

### 2.5 Falta de retry/resilência em requisições — ✅ Concluído (Fases 1 + 4)

**Problema**: 
- Requisições HTTP sem retry
- Rate limit (429) causa falha imediata
- Timeout sem tentativa novamente

**Status (2026-09-16)**: ✅ **Concluído** — `retry_utils.retry_with_backoff` + `scraper/fetcher.py` (`Fetcher.fetch_html` centralizado com retry) + `Fetcher._validate_response` (anti-bot, 8000-chars bloqueados). `orchestrator._fetch` delega ao Fetcher.

**Código** (orchestrator.py, linha 649):
```python
def _fetch(self, url: str) -> str:
    resp = requests.get(url, headers=HEADERS, timeout=DEFAULT_TIMEOUT)
    resp.raise_for_status()
    # Sem retry, sem backoff
    return resp.text
```

**Solução**: Usar `tenacity` ou implementar exponential backoff:
```python
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
def _fetch(self, url: str) -> str:
    ...
```

---

## 3. ACHADOS — QUALIDADE DE CÓDIGO

### 3.1 Dependências não fixadas em versão — ✅ Concluído

**Problema** (requirements.txt):
```
requests>=2.31.0        # >=, não ==
beautifulsoup4>=4.12.0  # >=, não ==
fpdf2>=2.7.0            # >=, não ==
```

**Status (2026-09-16)**: ✅ **Concluído** — `requirements.txt` já pinado com `==` (`requests==2.32.3`, `beautifulsoup4==4.13.1`, etc.).

**Risco**: Quebra inesperada ao instalar em máquina diferente.

**Solução**: Pinnar versões:
```
requests==2.32.3
beautifulsoup4==4.13.1
fpdf2==2.8.0
pytest==8.4.2
...
```

---

### 3.2 Imports circulares ou desnecessários

**Observação**: Não detalhei circularidade, mas há importações dentro de funções (linha 593-594):
```python
from validators import validate_output
from prompts.prompt_templates import _prompt_version
```

**Motivo**: Provavelmente evitar import cíclico. Melhor ser explícito no topo.

---

### 3.3 Falta de type hints completos

**Problema**:
```python
def run(self, year: Optional[int] = None, week: Optional[int] = None, parte_numero: Optional[str] = None) -> Dict[str, Any]:
# Sem type hints em variáveis locais, retornos de métodos privados
```

**Solução**: Adicionar `from typing import ...` completo e usar `mypy` para validação.

---

### 3.4 Exceções muito genéricas — ✅ Concluído (`exceptions.py`)

**Exemplos**:
```python
except Exception as e:  # Muito amplo
    print(f"[AVISO] Erro ao buscar artigo da Sentinela: {e}")
    return {"orador": [], "ouvinte": [], "praticas": []}
```

**Status (2026-09-16)**: ✅ **Concluído** — `exceptions.py` (`ReuniaioError`/`ConfigurationError`/`APIError`/`ParsingError`/`PDFGenerationError`) + `Fetcher._validate_response` levanta `APIError` específico para anti-bot.

**Melhor**:
```python
except (requests.RequestException, ValueError) as e:
    logger.warning(f"Erro ao buscar Sentinela: {e}")
    return {"orador": [], "ouvinte": [], "praticas": []}
except Exception as e:
    logger.error(f"Erro inesperado: {e}", exc_info=True)
    raise
```

---

## 4. ACHADOS — TESTES — ✅ Parcial (Fases 4 + 5b)

### 4.1 Cobertura de testes limitada

**Status atual (2026-09-16)**: ✅ **Parcial** — `tests/test_parsers.py` 8 testes + `tests/test_article_fixtures.py` 5 testes (fixtures reais `tests/fixtures/article_2026_w3{6,7,8}.html` via `tools/collect_fixtures.py`, 3 seções/7-10 pontos, `13/13` verdes) + `test_prompts_por_parte` 5 + `test_validators` 3 → `~21` testes. Ainda faltam `orchestrator`/`ai_client`/`gerador_pdf`/`storage` (~0.5% → ~1% cobertura).

**Antes**:
- `tests/test_parsers.py` — 3 testes (básicos, com mocks)
- `tests/test_prompts_por_parte.py` — 5 testes (parametrizados)
- `tests/test_validators.py` — 3 testes

**Total (antes)**: ~11 testes para ~2000 linhas de código → ~0.5% cobertura

**Faltam testes para**:
- `orchestrator.py` — pipeline completo, métodos privados
- `ai_client.py` — fallback entre provedores, tratamento de erro
- `gerador_pdf.py` — Unicode, múltiplas páginas
- `storage.py` — escrita de arquivo, falhas de I/O
- Scrapers/parsers — HTML malformado, caracteres especiais

**Solução**: 
- Adicionar testes para cenários de erro
- Usar `pytest-cov` para medir cobertura: `pytest --cov=.`
- Meta: ≥70% em módulos críticos

---

### 4.2 Testes não isolados da internet — ✅ Parcial

**Problema**: Alguns testes podem fazer requisições reais (não confirmado, mas risco).

**Status (2026-09-16)**: ✅ **Parcial** — `tools/collect_fixtures.py` coleta uma vez via `Fetcher` (com `retry`+`validate`), testes `test_article_fixtures.py` rodam **offline** contra `tests/fixtures/*.html` (SKIP se fixtures ausentes).

**Solução**: 
- Mockar `requests` com `responses` ou `pytest-mock`
- Exemplo:
```python
@pytest.fixture
def mock_jw_org(requests_mock):
    requests_mock.get("https://wol.jw.org/...", text="<html>...</html>")
    yield requests_mock
```

---

## 5. ACHADOS — DOCUMENTAÇÃO — ✅ Parcial

### 5.1 Documentação dispersa

**Status (2026-09-16)**: ✅ **Parcial** — `docs/MELHORIAS_2026_09_16.md` (resumo único Fases 1-5b), `tools/collect_fixtures.py` movido para `tools/`, raiz limpa de `PLAN_FASE*`/`CONCLUSAO_*`/`PRONTO_*` (`00de73a`). `AGENTS.md`/`LIÇÕES_APRENDIDAS.md` mantidos como histórico.

**Antes**:
- `AGENTS.md` — 1421 linhas, bem estruturado mas muito grande
- `README_FINAL.txt` — 294 linhas
- `LIÇÕES_APRENDIDAS.md` — 376 linhas
- `COMECE_AQUI.txt` — 196 linhas
- Disperso entre `.bat`, `.sh`, `.md`, `.txt`

**Problema**: Novo dev não sabe por onde começar.

**Solução**:
- Criar `README.md` central com índice
- Organizar: Setup → Quick Start → Architecture → Troubleshooting
- Mover scripts de setup para `scripts/` ou `tools/`

---

### 5.2 Falta de docstrings em funções críticas

**Exemplo** (orchestrator.py):
```python
def _extract_parts(self, raw: Dict) -> List[MeetingPart]:
    # Sem docstring — difícil entender o que faz
    parts = []
    section_map = {info["secao"]: key for key, info in PARTES_REUNIAO.items()}
    ...
```

**Solução**: Adicionar docstring no padrão NumPy/Google:
```python
def _extract_parts(self, raw: Dict) -> List[MeetingPart]:
    """Extrai partes da reunião do dict parseado.
    
    Args:
        raw: Dict com 'sections' contendo pontos parseados
    
    Returns:
        List[MeetingPart]: Partes da reunião numeradas (0-6)
    
    Raises:
        ValueError: Se raw não tiver estrutura esperada
    """
```

---

## 6. ACHADOS — PERFORMANCE/ESCALABILIDADE

### 6.1 Sem índices/cache para referências repetidas

**Problema**: 
- `ReferenceResolver` resolve cada ref de novo, mesmo que seja a mesma URL
- Cache em `_ref_cache` é por execução, reseta ao rodarmain de novo

**Impacto**: Lento em semanas com muitas referências duplicadas

**Solução**: 
- Cache persistente (SQLite ou JSON file)
- Com TTL (ex: 7 dias)

---

### 6.2 Sem paginação/streaming para prompts grandes

**Problema**: 
- Prompt é construído inteiro na memória (potencialmente 100KB+)
- Sem streaming de resposta da IA

**Impacto**: Alto uso de RAM em lotes grandes

**Solução**: 
- Para MVP, está ok
- Futuramente: streaming de prompt + response

---

## 7. ACHADOS — USABILIDADE

### 7.1 Sem modo batch/headless

**Problema**: 
- `_select_part()` exige input interativo (linha 890-896)
- Impossível rodar em CI/CD ou webhook sem intervenção

**Solução**: 
```python
if parte_numero is None:
    if sys.stdin.isatty():
        parte_numero = self._select_part(parts)
    else:
        # Modo batch/CI: pega primeira parte ou error
        raise ValueError("--parte obrigatório em modo não-interativo")
```

---

### 7.2 Mensagens de erro pouco amigáveis

**Exemplo**:
```
❌ ERRO: 401
```

**Melhor**:
```
❌ ERRO: Autenticação falhou no Groq (401)
   Provável causa: GROQ_API_KEY inválida ou expirada
   Ação: Gere nova chave em https://console.groq.com/keys
```

---

## 8. ACHADOS — CONFORMIDADE/REGRAS DO PROJETO

### 8.1 Respeito ao AGENTS.md

**Checklist (2026-09-16, pós Fases 1-5b)**:
- ✅ Separação de responsabilidades (scraper, parser, AI, PDF, storage) — `Fetcher` centralizado, `article_parser` hierárquico
- ✅ Não inventa dados
- ✅ Usa apenas jw.org
- ✅ Suporta múltiplos provedores
- ✅ Trata referências `/pc/` — fail-safe intacto + `_is_watchtower_article` corrigido (80-90% → 5-15% falsos)
- ✅ Logs seguem padrão profissional — `logging_config.py` + `logger` (`00de73a`)
- ✅ Tratamento de erro específico — `exceptions.APIError` em `Fetcher._validate_response`
- ✅ Compatibilidade Windows/Linux/Mac (usa pathlib)
- ⚠️ Testes ainda insuficientes mas melhor (13 → 21 testes, fixtures reais; regra 24)
- ⚠️ `config.env` mascarado no git (`***REDACTED***`) mas rotação real pendente (regra 18)

**Status**: ~90% de conformidade (era 80%)

---

## 9. PLANO DE AÇÃO — PRIORIDADES

### Tier 1 — CRÍTICO — ✅ Concluído (2026-09-16, commits `9e7120e`/`00de73a`)

| Item | Descrição | Esforço | Status |
|---|---|---|---|
| **Segurança: API Keys** | Mascarar no git + `.gitignore` | 30min | ✅ Parcial — mascarado (`***REDACTED***`), rotação real pendente |
| **Validação entrada** | Validar year/week/parte | 1h | ✅ `WeekUrlBuilder.validate` + `config_schema` |
| **Retry HTTP** | Retry com exponential backoff + anti-bot | 1.5h | ✅ `Fetcher` + `retry_utils` + `_validate_response` |
| **Logging** | Substituir prints por logging module | 2h | ✅ `logging_config` + `logger` em orchestrator/parser |

**Tempo total**: ~4.5h — entregue

---

### Tier 2 — IMPORTANTE — ⚠️ Parcial (2026-09-16)

| Item | Descrição | Esforço | Status |
|---|---|---|---|
| **CLI cleanup** | Depreciar/refatorar cli/main.py | 2h | ⏳ Não iniciado |
| **Type hints** | Adicionar type hints completos | 2h | ⚠️ Parcial |
| **Dependências** | Pinnar versões em requirements.txt | 30min | ✅ Pinado (`==`) |
| **Testes** | Cobertura mínima (50%) | 4h | ⚠️ Parcial — `13→21` testes, fixtures reais; ainda <50% |
| **Exceções** | Especificar tipos de exceção | 1.5h | ✅ `exceptions.py` + `APIError` anti-bot |

**Tempo total**: ~10h — parcial

---

### Tier 3 — DESEJÁVEL — ⏳ Não iniciado

| Item | Descrição | Esforço | Status |
|---|---|---|---|
| **Documentação** | Reorganizar docs, criar README central | 3h | ✅ Parcial — `docs/MELHORIAS_2026_09_16.md` criado, raiz limpa |
| **Cache persistente** | Implementar cache com TTL | 3h | ⏳ `reference_cache.py` existe sem TTL |
| **Modo batch** | Remover input interativo em CI/CD | 1h | ⏳ Já existe `if parte_numero is None` com `stdin.isatty()` fallback, mas não dedicado |
| **Mensagens de erro** | Melhorar UX de erros | 1.5h | ⏳ Pendente |

**Tempo total**: ~8.5h — não iniciado

---

## 10. RECOMENDAÇÕES ESPECÍFICAS

### 10.1 Arquivo de configuração centralizado

**Criar**: `config_schema.py`
```python
from dataclasses import dataclass
from typing import Optional

@dataclass
class AppConfig:
    year: Optional[int] = None
    week: Optional[int] = None
    parte: Optional[str] = None
    provider: str = "auto"
    api_key: Optional[str] = None
    timeout: int = 30
    retry_attempts: int = 3
    
    def validate(self):
        if self.year and not (1900 <= self.year <= 2100):
            raise ValueError(f"Year out of range: {self.year}")
        if self.week and not (1 <= self.week <= 53):
            raise ValueError(f"Week out of range: {self.week}")
```

---

### 10.2 Estrutura de erro centralizada

**Criar**: `exceptions.py`
```python
class ReuniaioError(Exception):
    """Base exception"""
    pass

class ConfigurationError(ReuniaioError):
    """Invalid configuration"""
    pass

class APIError(ReuniaioError):
    """API provider error"""
    pass

class ParsingError(ReuniaioError):
    """HTML parsing error"""
    pass
```

---

### 10.3 Logging configurável

**Atualizar**: Adicionar `logging_config.py`
```python
def setup_logging(level="INFO"):
    import logging
    logging.basicConfig(
        level=level,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler("reuniao_ia.log")
        ]
    )
```

---

## 11. MÉTRICAS — ANTES E DEPOIS

### Antes (2026-09-16 pré Fases)
- ❌ Segurança: Chaves expostas
- ❌ Testes: ~11 testes, 0.5% cobertura
- ❌ Documentação: Dispersa (8 docs temporários na raiz)
- ❌ Logging: Apenas prints
- ⚠️ Resilência: Sem retry
- ⚠️ Validação: Mínima

### Depois (2026-09-16 pós Fases 1-5b + hotfix + limpeza 1+2 — `9e7120e`/`6dbffbb`/`f867b1e`/`00de73a`)
- ⚠️ Segurança: Chaves mascaradas no git (`***REDACTED***`), `.gitignore` respeitado — rotação real pendente
- ⚠️ Testes: `~21` testes, fixtures reais `w36/w37/w38` (3 seções/7-10 pontos), `13/13` verdes offline — ainda <50% cobertura
- ✅ Documentação: `docs/MELHORIAS_2026_09_16.md` único, raiz limpa, `WOL_SEGMENT`/`WOL_DOC_SEGMENT`/`SENTINEL_DOC_ID` em `config.py`
- ✅ Logging: Module logging com níveis (`logging_config.py`, `logger` em orchestrator/parser)
- ✅ Resilência: Retry com exponential backoff + validação anti-bot (`Fetcher`)
- ✅ Validação: Input/output validados (`WeekUrlBuilder.validate`, `config_schema`)

---

## 12. PRÓXIMOS PASSOS (atualizado 2026-09-16)

1. ✅ **Feito**: Fases 1-5b + hotfix + limpeza 1+2 — `9e7120e`/`6dbffbb`/`f867b1e`/`00de73a`, `13/13` testes, `Reuniaoia.bat` validado no WOL real (7 partes, PDFs)
2. ⏳ **Pendente crítico**: Rotação real de chaves nos provedores (Groq/Gemini/Meta/OpenRouter/Together/9Router)
3. **Próximo**: Tier 2 restante — `cli/main.py` wrapper, type hints completos, `mypy`, cobertura ≥50%
4. **Depois**: Tier 3 — `README` central, cache com TTL, modo batch dedicado, mensagens de erro amigáveis

---

## 13. CONCLUSÃO (atualizada 2026-09-16)

O projeto **Reunião IA** está bem estruturado arquiteturalmente, com boa separação de responsabilidades e suporte a múltiplos provedores de IA. Tier 1 foi concluído (validação, retry+anti-bot, logging) e Tier 2 parcialmente (deps pinadas, exceções, fixtures reais). Restam rotação real de chaves (crítico), `cli/main.py` e cobertura ≥50%.

**Recomendação**: Rotação de chaves agora; depois fechar Tier 2 (CLI + testes) ainda este mês. Tier 3 (README central, cache TTL, batch) no próximo trimestre.

**Responsável**: Revisor deve acompanhar implementação seguindo regras de Diagnóstico e Mínima Alteração do AGENTS.md.

---

**Gerado em**: 2026-09-16 02:30 UTC  
**Atualizado em**: 2026-09-16 20:30 UTC — Fases 1-5b + hotfix + limpeza 1+2 (`9e7120e`/`6dbffbb`/`f867b1e`/`00de73a`)  
**Revisor**: Claude Code — Reunião IA Project
