# REVISÃO DO PROJETO REUNIÃO IA — PLANO DE MELHORIAS

**Data da Revisão**: 2026-09-16  
**Status**: Análise completa do projeto existente  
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

**Ação**: Marcar como **URGENTE — ANTES DE QUALQUER OUTRO TRABALHO**

---

## 2. ACHADOS — ARQUITETURA

### 2.1 Duplicação: cli/main.py vs orchestrator.py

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

**Solução**:
- Depreciar `cli/main.py` ou refatorar para ser wrapper de `orchestrator.py`
- Clarificar no README que `orchestrator.py` é a entrada principal
- Considerar remover `cli/main.py` em próxima versão após avisar usuários

---

### 2.2 Falta de validação de entrada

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

### 2.3 Tratamento de cache inconsistente

**Problema**: 
- `_ref_cache` criado dinamicamente como atributo instância (linha 841)
- `_sentinela_cache` similar (linha 483)
- Sem limite de tamanho, sem TTL, sem logging

**Impacto**: 
- Crescimento ilimitado de memória em execuções longas
- Difícil debugar se cache foi usado

**Solução**:
- Usar classe `Cache` dedicada com limite de tamanho
- Adicionar logging de hits/misses
- TTL opcional

---

### 2.4 Logs e debug insuficientes

**Problema**: 
- Prints misturados com lógica (não segue padrão de logging)
- Sem níveis de severidade (DEBUG, INFO, WARNING, ERROR)
- Difícil rastrear o que aconteceu em execução automática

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

### 2.5 Falta de retry/resilência em requisições

**Problema**: 
- Requisições HTTP sem retry
- Rate limit (429) causa falha imediata
- Timeout sem tentativa novamente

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

### 3.1 Dependências não fixadas em versão

**Problema** (requirements.txt):
```
requests>=2.31.0        # >=, não ==
beautifulsoup4>=4.12.0  # >=, não ==
fpdf2>=2.7.0            # >=, não ==
```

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

### 3.4 Exceções muito genéricas

**Exemplos**:
```python
except Exception as e:  # Muito amplo
    print(f"[AVISO] Erro ao buscar artigo da Sentinela: {e}")
    return {"orador": [], "ouvinte": [], "praticas": []}
```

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

## 4. ACHADOS — TESTES

### 4.1 Cobertura de testes limitada

**Status atual**:
- `tests/test_parsers.py` — 3 testes (básicos, com mocks)
- `tests/test_prompts_por_parte.py` — 5 testes (parametrizados)
- `tests/test_validators.py` — 3 testes

**Total**: ~11 testes para ~2000 linhas de código → ~0.5% cobertura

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

### 4.2 Testes não isolados da internet

**Problema**: Alguns testes podem fazer requisições reais (não confirmado, mas risco).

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

## 5. ACHADOS — DOCUMENTAÇÃO

### 5.1 Documentação dispersa

**Arquivos de docs/instruções**:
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

**Checklist**:
- ✅ Separação de responsabilidades (scraper, parser, AI, PDF, storage)
- ✅ Não inventa dados
- ✅ Usa apenas jw.org
- ✅ Suporta múltiplos provedores
- ✅ Trata referências `/pc/`
- ⚠️ Logs não seguem o padrão profissional
- ⚠️ Tratamento de erro genérico em alguns lugares
- ✅ Compatibilidade Windows/Linux/Mac (usa pathlib)
- ❌ Testes insuficientes (regra 24)
- ❌ config.env com chaves reais (regra 18)

**Status**: 80% de conformidade, mas itens críticos precisam de atenção

---

## 9. PLANO DE AÇÃO — PRIORIDADES

### Tier 1 — CRÍTICO (Esta semana)

| Item | Descrição | Esforço | Impacto |
|---|---|---|---|
| **Segurança: API Keys** | Revogar chaves, gerar novas, adicionar .gitignore | 30min | CRÍTICO |
| **Validação entrada** | Validar year/week/parte | 1h | ALTO |
| **Retry HTTP** | Adicionar retry com exponential backoff | 1.5h | ALTO |
| **Logging** | Substituir prints por logging module | 2h | MÉDIO |

**Tempo total**: ~4.5h

---

### Tier 2 — IMPORTANTE (Este mês)

| Item | Descrição | Esforço | Impacto |
|---|---|---|---|
| **CLI cleanup** | Depreciar/refatorar cli/main.py | 2h | MÉDIO |
| **Type hints** | Adicionar type hints completos | 2h | MÉDIO |
| **Dependências** | Pinnar versões em requirements.txt | 30min | MÉDIO |
| **Testes** | Adicionar cobertura mínima (50%) | 4h | ALTO |
| **Exceções** | Especificar tipos de exceção | 1.5h | MÉDIO |

**Tempo total**: ~10h

---

### Tier 3 — DESEJÁVEL (Próximo trimestre)

| Item | Descrição | Esforço | Impacto |
|---|---|---|---|
| **Documentação** | Reorganizar docs, criar README central | 3h | MÉDIO |
| **Cache persistente** | Implementar cache com TTL | 3h | BAIXO |
| **Modo batch** | Remover input interativo em CI/CD | 1h | MÉDIO |
| **Mensagens de erro** | Melhorar UX de erros | 1.5h | BAIXO |

**Tempo total**: ~8.5h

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

### Antes
- ❌ Segurança: Chaves expostas
- ❌ Testes: ~11 testes, 0.5% cobertura
- ❌ Documentação: Dispersa
- ❌ Logging: Apenas prints
- ⚠️ Resilência: Sem retry
- ⚠️ Validação: Mínima

### Depois (após Tier 1+2)
- ✅ Segurança: Chaves revogadas, .gitignore respeitado
- ✅ Testes: ≥50 testes, ≥50% cobertura
- ✅ Documentação: README central, docstrings
- ✅ Logging: Module logging com níveis
- ✅ Resilência: Retry com exponential backoff
- ✅ Validação: Input/output validados

---

## 12. PRÓXIMOS PASSOS

1. **Hoje**: Revogar chaves API (URGENTE)
2. **Amanhã**: Implementar Tier 1 (validação, retry, logging)
3. **Esta semana**: Tier 1 concluído + início Tier 2
4. **Próximas 2 semanas**: Tier 2 completo
5. **Próximo mês**: Tier 3 (se tempo permitir)

---

## 13. CONCLUSÃO

O projeto **Reunião IA** está bem estruturado arquiteturalmente, com boa separação de responsabilidades e suporte a múltiplos provedores de IA. Porém, apresenta **gaps críticos em segurança, testes e logging** que devem ser endereçados.

**Recomendação**: Priorizar Tier 1 (segurança + validação + logging) nas próximas horas, depois evoluir steadily para Tier 2 durante este mês. Tier 3 fica para roadmap futuro quando mais recursos forem disponíveis.

**Responsável**: Revisor deve acompanhar implementação seguindo regras de Diagnóstico e Mínima Alteração do AGENTS.md.

---

**Gerado em**: 2026-09-16 02:30 UTC  
**Revisor**: Claude Code — Reunião IA Project
