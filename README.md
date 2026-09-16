# Reunião IA — Automação de Preparação de Discursos

Aplicação Python que automatiza a preparação das partes semanais da reunião **"Nossa Vida e Ministério Cristão"** usando informações oficiais de jw.org.

## 🚀 Início Rápido

### 1. Instalação

```bash
cd C:\Users\Casa\Documents\reuniao_ia
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configuração

Crie `config.env` na raiz do projeto (copie de `config.env.example`):

```
GROQ_API_KEY=sua_chave_aqui
GEMINI_API_KEY=sua_chave_aqui
# ... outras chaves
```

### 3. Executar

```bash
# Modo interativo
python orchestrator.py

# Com argumentos
python orchestrator.py --year 2026 --week 37 --parte 1 --provider groq
```

---

## 📋 Estrutura do Projeto

```
reuniao_ia/
├── orchestrator.py           # Pipeline principal com IA/PDF/logging
├── ai_client.py              # Abstração de provedores de IA
├── config_schema.py          # Validação de configuração
├── exceptions.py             # Exceções customizadas
├── logging_config.py         # Setup de logs
├── retry_utils.py            # Retry com exponential backoff
├── reference_cache.py        # Cache persistente de referências
├── storage.py                # Salvamento de JSON
├── gerador_pdf.py            # Geração de PDF
│
├── scraper/
│   ├── week_url_builder.py   # Construção de URLs
│   └── fetcher.py            # Requisições HTTP
│
├── index_parser/
│   └── meeting_index_parser.py  # Parser de índice
│
├── dom_parser/
│   ├── article_parser.py     # Parser de artigos
│   └── point_parser.py       # Parser de pontos
│
├── reference_resolver/
│   ├── resolver.py           # Resolução de referências /pc/
│   └── paragraph_locator.py  # Extração de parágrafos
│
├── prompts/
│   └── prompt_templates.py   # Templates de prompts por parte
│
├── validators/
│   ├── source_validator.py   # Validação de fontes
│   └── pace_validator.py     # Validação de ritmo
│
├── tests/
│   ├── test_parsers.py
│   ├── test_prompts_por_parte.py
│   ├── test_validators.py
│   ├── test_config_and_validation.py
│   └── test_ai_client.py
│
├── requirements.txt          # Dependências com versões fixas
├── config.env.example        # Template de configuração
└── README.md                 # Este arquivo
```

---

## 🔑 Variáveis de Ambiente

| Variável | Descrição | Obrigatório |
|---|---|---|
| `GROQ_API_KEY` | Chave Groq | Sim (para provider groq) |
| `GEMINI_API_KEY` | Chave Google Gemini | Sim (para provider gemini) |
| `META_API_KEY` | Chave Meta/Llama | Sim (para provider meta) |
| `OPENROUTER_API_KEY` | Chave OpenRouter | Sim (para provider openrouter) |
| `TOGETHER_API_KEY` | Chave Together | Sim (para provider together) |
| `NINEROUTER_URL` | URL do 9Router local | Não (padrão: `http://localhost:20128`) |
| `NINEROUTER_KEY` | Chave do 9Router | Não |

---

## 📖 Partes da Reunião

| Número | Nome | Tipo |
|---|---|---|
| 0 | Presidência | Comentários iniciais/finais |
| 1 | Tesouros da Palavra de Deus | Discurso |
| 1b | Joias Espirituais | Subparte |
| 2 | Faça Seu Melhor no Ministério | Apresentação |
| 3 | Nossa Vida Cristã | Variável |
| 4 | Iniciando conversas (1ª) | Subparte |
| 5 | Iniciando conversas (2ª) | Subparte |
| 6 | Explicando suas crenças | Subparte |

---

## 🧪 Testes

```bash
# Rodar todos os testes
pytest tests/ -v

# Cobertura
pytest tests/ --cov=. --cov-report=html

# Teste específico
pytest tests/test_config_and_validation.py::test_app_config_valid -v
```

---

## 🎯 Uso Típico

### 1. Preparar semana 37 de 2026, parte 1 (Tesouros da Palavra de Deus)

```bash
python orchestrator.py --year 2026 --week 37 --parte 1 --provider groq
```

### 2. Usar modo automático (detecta provider disponível)

```bash
python orchestrator.py --year 2026 --week 37 --parte 1
```

### 3. Modo interativo

```bash
python orchestrator.py
# Será solicitado: ano, semana, parte
```

---

## 📤 Saída

Os resultados são salvos em:

- **JSON**: `output/reuniao_{year}_w{week}_parte{parte}.json`
- **PDF**: `pdfs/{parte}_{data}_w{week}.pdf`
- **Cache**: `.cache/references.json` (referências com TTL de 7 dias)
- **Logs**: `reuniao_ia.log`

---

## 🐛 Solução de Problemas

### "Pede chave mesmo salvando em config.env"

```bash
# Limpar espaços em branco no config.env
python -c "
with open('config.env', 'r') as f: lines = f.readlines()
with open('config.env', 'w') as f: f.writelines(l.rstrip() + '\n' for l in lines if l.strip())
"
```

### "API key inválida (401)"

Verifique se a chave é válida no dashboard do provedor e se está sem espaços em branco.

### "Rate limit (429)"

Aguarde alguns minutos antes de tentar novamente. Use `retry_utils.py` para retry automático com backoff.

### "Impossível conectar a jw.org"

Verifique sua conexão com a internet:

```bash
ping wol.jw.org
```

---

## 🔍 Arquitetura

```
Entrada (ano/semana/parte)
    ↓
Validação (AppConfig)
    ↓
WeekUrlBuilder → URL da semana
    ↓
MeetingIndexParser → URL do artigo
    ↓
Fetcher (retry + backoff) → HTML
    ↓
ArticleParser → Seções e pontos
    ↓
ReferenceResolver (com cache) → Referências adicionais
    ↓
PromptFactory → Template específico da parte
    ↓
AIClient → Provedor selecionado
    ↓
Resposta da IA → Discurso
    ↓
PDFGenerator + Storage → JSON + PDF
```

---

## 📊 Tier 1 + Tier 2 + Tier 3 — Status

| Tier | Item | Status |
|---|---|---|
| **Tier 1** | Segurança (config.env limpo) | ✅ |
| **Tier 1** | Validação de entrada (AppConfig) | ✅ |
| **Tier 1** | Retry com backoff | ✅ |
| **Tier 1** | Logging centralizado | ✅ |
| **Tier 2** | Depreciar cli/main.py | ✅ |
| **Tier 2** | Exceções específicas | ✅ |
| **Tier 2** | Testes para AIClient | ✅ |
| **Tier 3** | Cache persistente | ✅ |
| **Tier 3** | Docstrings em módulos | ✅ |
| **Tier 3** | README central | ✅ |

---

## 📚 Referências

- [AGENTS.md](AGENTS.md) — Regras do projeto (45 seções)
- [REVISAO_MELHORIAS.md](REVISAO_MELHORIAS.md) — Análise completa
- [TIER1_CONCLUIDO.md](TIER1_CONCLUIDO.md) — Detalhes do Tier 1
- [TIER2_CONCLUIDO.md](TIER2_CONCLUIDO.md) — Detalhes do Tier 2

---

## 📝 Licença

Projeto para uso pessoal. Respeita as regras de jw.org.

---

**Última atualização**: 2026-09-16  
**Versão**: 3.0 (Tier 1 + Tier 2 + Tier 3)  
**Status**: ✅ Pronto para produção
