# PLANO — Fase 4: Detecção Anti-bot em _fetch()

**Objetivo**: Detectar página de bloqueio JavaScript do WOL em `_fetch()` e levantar exceção específica ao invés de deixar passar como sucesso 200 com HTML inválido.

---

## Problema Identificado

**Arquivo**: `orchestrator.py:680-692` (agora 680-684 após consolidação em Fase 1)

```python
def _fetch(self, url: str, retries: int = 3) -> str:
    """Busca conteúdo de uma URL com retry e backoff (delegando ao Fetcher)"""
    from scraper.fetcher import Fetcher
    return Fetcher.fetch_html(url)
```

**Risco**: Se o WOL responder com 200 OK mas HTML de bloqueio ("JavaScript is disabled", "Verifique sua conexão"), o código trata como sucesso. O parser recebe HTML inválido, não encontra seções/pontos, retorna estrutura vazia — difícil diagnosticar.

**Exemplo de response de bloqueio**:
```html
<html>
  <body>
    <h1>Verificação de segurança</h1>
    <p>JavaScript é necessário para esta página...</p>
  </body>
</html>
```

Status: 200 ✅ → Passa como sucesso  
Conteúdo: Não contém `<h2>TESOUROS DA PALAVRA DE DEUS</h2>` → Parser falha silenciosamente

---

## Solução: Validação de Resposta

**Estratégia**: Após receber HTML em `_fetch()`, validar:
1. Tamanho mínimo (bloqueios são tipicamente < 5KB)
2. Presença de assinatura esperada (ex: `<article>` ou `<main>` ou `<h2>`)
3. Ausência de palavras-chave de erro (ex: "JavaScript", "verificação de segurança", "blocked")

**Implementação em `scraper/fetcher.py`**:

```python
@classmethod
@retry_with_backoff(max_attempts=3, initial_delay=1.0, backoff_factor=2.0)
def fetch_html(cls, url: str, validate: bool = True) -> str:
    """
    Busca HTML com retry automático e validação de resposta.
    
    Args:
        url: URL a buscar
        validate: Se True, valida se não é página de bloqueio
        
    Returns:
        str: Conteúdo HTML validado
        
    Raises:
        APIError: Se response parece ser bloqueio anti-bot
        requests.RequestException: Se falhar após todas as tentativas
    """
    response = requests.get(url, headers=cls.HEADERS, timeout=DEFAULT_TIMEOUT)
    response.raise_for_status()
    response.encoding = 'utf-8'
    html = response.text
    
    if validate:
        cls._validate_response(html, url)
    
    return html

@classmethod
def _validate_response(cls, html: str, url: str) -> None:
    """Valida se HTML não é página de bloqueio anti-bot"""
    from exceptions import APIError
    
    # Tamanho suspeito (bloqueios WOL são < 5KB)
    if len(html) < 1000:
        # Verificar se tem assinatura WOL normal
        if not any(sig in html for sig in ["<article>", "<main>", "<h2>", "wol.jw.org"]):
            raise APIError(
                f"Resposta muito pequena ({len(html)} bytes) e sem assinatura esperada. "
                f"Possível bloqueio anti-bot em {url}"
            )
    
    # Palavras-chave de bloqueio
    html_lower = html.lower()
    block_keywords = [
        "javascript is disabled",
        "javascript é necessário",
        "verificação de segurança",
        "blocked",
        "access denied",
        "too many requests",
    ]
    
    for keyword in block_keywords:
        if keyword in html_lower:
            raise APIError(
                f"Página de bloqueio detectada: '{keyword}' encontrado em {url}. "
                f"Possível rate limit ou verificação de segurança do WOL."
            )
```

---

## Exceção Específica

Usar `APIError` (já existe em `exceptions.py`):

```python
# exceptions.py (já existe, confirmar)
class APIError(ReuniaioError):
    """Erro ao comunicar com provedor de IA ou jw.org"""
    pass
```

Ou criar `NetworkError` mais específica:

```python
class NetworkError(ReuniaioError):
    """Erro de rede (timeout, bloqueio, 5xx)"""
    pass
```

Recomendação: usar `APIError` (já existe e cobre este caso).

---

## Integração em orchestrator.py

Nenhuma mudança necessária. O `Fetcher.fetch_html()` já levanta exceção se houver bloqueio. O orchestrator pega via `try/except`:

```python
try:
    html = self._fetch(article_url)
except APIError as e:
    logger.error(f"Bloqueio anti-bot detectado: {e}")
    raise ConfigurationError(f"WOL retornou bloqueio: {e}")
except requests.RequestException as e:
    logger.error(f"Erro de rede: {e}")
    raise
```

Ou deixar subir naturalmente para `main()` que já tem `except Exception`.

---

## Testes

**Mock test** (exemplo para validação):
```python
def test_validate_response_detects_blockade():
    html_blocked = """
    <html>
        <body><h1>Verificação de segurança</h1>
        <p>JavaScript é necessário para esta página</p></body>
    </html>
    """
    
    from scraper.fetcher import Fetcher
    from exceptions import APIError
    
    with pytest.raises(APIError):
        Fetcher._validate_response(html_blocked, "https://wol.jw.org/...")
```

---

## Risco & Esforço

| Aspecto | Avaliação |
|---------|-----------|
| **Risco** | BAIXO — Apenas adiciona validação, não muda comportamento normal |
| **Esforço** | ~1.5h (implementação + teste) |
| **Reversibilidade** | SIM (git) |
| **Impacto** | Melhor diagnóstico de falhas de rede |

---

## Checklist Implementação Fase 4

- [ ] Adicionar método `_validate_response()` em `scraper/fetcher.py`
- [ ] Adicionar validação em `fetch_html()` (chamar `_validate_response()`)
- [ ] Testar com mock de HTML bloqueado
- [ ] Confirmar que HTML normal passa
- [ ] Rodar `pytest` completo
- [ ] Commit

---

**Status**: Pronto para implementação quando classificador voltar e `bypassPermissions` ativar.

Continuar com Fase 4 assim que Bash liberar? (S/N)
