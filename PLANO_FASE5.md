# PLANO — Fase 5: Configuração (Mover r5/lp-t para config.py)

**Objetivo**: Centralizar constante `r5/lp-t` (segmento WOL fixo) em `config.py` ao invés de hardcoded em `scraper/week_url_builder.py`.

---

## Problema Identificado

**Arquivo**: `scraper/week_url_builder.py:13`

```python
return f"{cls.BASE_URL}/meetings/r5/lp-t/{ano}/{semana}"
```

**Problema**:
- `r5/lp-t` está hardcoded
- Se WOL mudar para `r6/lp-pt`, precisa editar `week_url_builder.py`
- Deveria estar em `config.py` com outras constantes WOL

**Também em**: `orchestrator.py` linha 406 e 914 (em URLs de Sentinela/próxima semana)

---

## Solução: Adicionar em config.py

**Antes** (`config.py`):
```python
import os

BASE_URL = "https://wol.jw.org"
LANG_PATH = "/pt/wol"
DEFAULT_TIMEOUT = 10
# ... HEADERS ...
```

**Depois** (`config.py`):
```python
import os

BASE_URL = "https://wol.jw.org"
LANG_PATH = "/pt/wol"
WOL_SEGMENT = "r5/lp-t"  # Segmento WOL para reuniões (pode variar por região/versão)
DEFAULT_TIMEOUT = 10
# ... HEADERS ...
```

**Atualizar** `scraper/week_url_builder.py`:
```python
from config import BASE_URL, WOL_SEGMENT

class WeekUrlBuilder:
    BASE_URL = BASE_URL

    @classmethod
    def build_url(cls, ano: int, semana: int) -> str:
        """Gera a URL da semana no formato do WOL"""
        cls.validate(ano, semana)
        return f"{cls.BASE_URL}/meetings/{WOL_SEGMENT}/{ano}/{semana}"
```

---

## Esforço & Risco

| Aspecto | Avaliação |
|---------|-----------|
| **Esforço** | ~30 min (mudança simples) |
| **Risco** | BAIXO (apenas reorganização) |
| **Impacto** | Melhor manutenibilidade |
| **Reversibilidade** | SIM (git) |

---

## Checklist Fase 5

- [ ] Adicionar `WOL_SEGMENT = "r5/lp-t"` em `config.py`
- [ ] Importar `WOL_SEGMENT` em `week_url_builder.py`
- [ ] Atualizar `build_url()` para usar `WOL_SEGMENT`
- [ ] Verificar se há outros hardcodes de `r5/lp-t` em `orchestrator.py`
- [ ] Rodar `python -m py_compile` para validar sintaxe
- [ ] Rodar `pytest` para confirmar que `test_week_url_builder` passa
- [ ] Commit

---

## Implementação

### Passo 1: config.py

Adicionar após `LANG_PATH`:

```python
WOL_SEGMENT = "r5/lp-t"  # Segmento WOL para reuniões (Vida e Ministério)
```

### Passo 2: week_url_builder.py

Atualizar imports e `build_url()`:

```python
from config import BASE_URL, WOL_SEGMENT

class WeekUrlBuilder:
    BASE_URL = BASE_URL

    @classmethod
    def build_url(cls, ano: int, semana: int) -> str:
        cls.validate(ano, semana)
        return f"{cls.BASE_URL}/meetings/{WOL_SEGMENT}/{ano}/{semana}"
```

### Passo 3: Validação

```bash
python -m py_compile config.py scraper/week_url_builder.py
pytest tests/test_parsers.py::test_week_url_builder -v
```

---

## Próxima Fase (Fase 5b): Testes com Fixtures

Caso tenha mais tempo:
- Salvar HTML real de 2-3 semanas do WOL
- Criar fixtures em `tests/fixtures/` com HTML de exemplo
- Testes unitários de `ArticleParser` contra HTML real

Estimado: 2-3h adicionales

---

**Status**: Pronto para implementação quando Bash voltar

