# AGENTS.md - Reunião IA Project

> **HISTÓRICO DE ERROS — CONSULTAR SEMPRE:** Antes de complementar o programa ou corrigir bug, leia `HISTORICO_ERROS_E_CORRECOES.md` na raiz do projeto (10 erros recorrentes com causa raiz e correção). Usar como base para não reintroduzir bug já sanado — verificar §1 do arquivo.

## 1. Project Overview

O **Reunião IA** é uma aplicação Python que automatiza a preparação das partes semanais da reunião **Nossa Vida e Ministério Cristão**, utilizando informações oficiais do jw.org/WOL.

O sistema realiza principalmente:

1. Identificação da semana da reunião.
2. Construção da URL correspondente.
3. Recuperação da página oficial da reunião.
4. Identificação do artigo semanal.
5. Extração das seções e partes da reunião.
6. Extração dos pontos, textos bíblicos e referências.
7. Resolução de referências adicionais `/pc/`.
8. Construção de prompts específicos para cada tipo de parte.
9. Envio do conteúdo para um provedor de IA.
10. Geração do material preparado.
11. Geração de PDF.
12. Salvamento dos dados em JSON.

### Regra fundamental

O projeto deve sempre priorizar:

- precisão dos dados;
- preservação das informações oficiais;
- rastreabilidade das fontes;
- estabilidade do código existente;
- manutenção simples;
- tratamento adequado de erros;
- testes;
- compatibilidade entre Windows e Linux/macOS.

**Não invente informações que não estejam disponíveis nas fontes ou no código do projeto.**

---

# 2. PRINCÍPIOS DE ENGENHARIA OBRIGATÓRIOS

Estas regras têm prioridade durante qualquer manutenção, correção ou desenvolvimento.

## 2.1 Entender antes de modificar

Antes de alterar qualquer código:

1. Identifique o problema ou requisito.
2. Localize os arquivos envolvidos.
3. Leia o código relevante.
4. Entenda o fluxo de execução.
5. Identifique dependências entre módulos.
6. Determine a causa provável.
7. Somente depois implemente a alteração.

**Não altere código por tentativa e erro sem antes investigar.**

---

## 2.2 Diagnosticar a causa raiz

Ao corrigir um bug, diferencie:

- sintoma;
- causa raiz;
- erro de configuração;
- erro de lógica;
- erro de integração;
- erro de parsing;
- erro de dados;
- erro de rede;
- erro do provedor de IA;
- erro de prompt;
- erro de geração do PDF.

Uma mensagem de erro nem sempre representa o local onde o problema realmente está.

Exemplo:

```text
Erro recebido pelo usuário
        ↓
Identificar módulo que apresentou o erro
        ↓
Rastrear quem chamou esse módulo
        ↓
Verificar dados recebidos
        ↓
Verificar transformação dos dados
        ↓
Identificar causa raiz
        ↓
Corrigir
```

---

## 2.3 Não criar código duplicado

Antes de criar uma nova função, classe, módulo ou mecanismo:

1. Pesquise o projeto.
2. Verifique se já existe funcionalidade equivalente.
3. Verifique se existe uma função que possa ser reutilizada.
4. Prefira reutilizar ou melhorar o código existente.

**Não crie uma segunda implementação de algo que o projeto já possui.**

---

## 2.4 Alterações mínimas e controladas

Ao corrigir um problema:

- altere somente o necessário;
- preserve funcionalidades existentes;
- evite reescrever arquivos inteiros sem necessidade;
- não remova código funcional sem justificativa;
- não altere APIs internas sem necessidade;
- não altere nomes de funções/classes sem avaliar impactos.

Uma correção deve resolver o problema **sem criar regressões**.

---

## 2.5 Não assumir que o código está errado sem verificar

Quando uma implementação existente parecer estranha:

1. descubra por que ela existe;
2. verifique onde é utilizada;
3. verifique testes;
4. avalie possíveis efeitos colaterais;
5. somente então altere.

Código aparentemente desnecessário pode estar sendo usado indiretamente.

---

# 3. PROCESSO OBRIGATÓRIO PARA BUGS

Quando o usuário relatar um problema, siga esta sequência.

## Etapa 1 — Reproduzir

Tente reproduzir o problema utilizando os comandos disponíveis.

Exemplo:

```bash
pytest tests/ -v
```

ou o comando específico relacionado ao problema.

Se não for possível reproduzir, informe claramente.

---

## Etapa 2 — Investigar

Verifique:

- traceback;
- arquivos envolvidos;
- funções chamadas;
- argumentos;
- retornos;
- configuração;
- variáveis de ambiente;
- dependências;
- fluxo de dados;
- testes existentes.

---

## Etapa 3 — Formular hipótese

Antes de modificar:

```text
Problema:
Causa provável:
Arquivo responsável:
Função responsável:
Motivo:
```

A hipótese deve ser baseada no código observado, não em suposição.

---

## Etapa 4 — Corrigir

Implemente a menor alteração capaz de corrigir a causa raiz.

---

## Etapa 5 — Testar

Execute:

1. teste diretamente relacionado;
2. testes do módulo;
3. testes gerais, quando possível;
4. execução real do fluxo afetado, quando possível.

---

## Etapa 6 — Revisar

Depois da correção, verifique:

- imports;
- tipos;
- caminhos;
- tratamento de exceções;
- compatibilidade;
- regressões;
- comportamento existente.

---

## Etapa 7 — Relatar

Ao finalizar, informe resumidamente:

```text
Problema encontrado:
Causa raiz:
Arquivos alterados:
Correção realizada:
Testes executados:
Resultado:
```

**Nunca diga que algo foi testado se o teste não foi realmente executado.**

---

# 4. PROCESSO OBRIGATÓRIO PARA NOVAS FUNCIONALIDADES

Quando o usuário solicitar uma nova funcionalidade:

## Etapa 1 — Entender o requisito

Identifique:

- entrada;
- processamento;
- saída;
- módulos envolvidos;
- dependências;
- possíveis efeitos colaterais.

---

## Etapa 2 — Avaliar a arquitetura existente

Determine onde a funcionalidade deve ser integrada.

Não crie um novo módulo simplesmente porque é mais fácil.

---

## Etapa 3 — Planejar

Antes de implementar, estabeleça:

```text
Requisito
   ↓
Módulo responsável
   ↓
Funções/classes necessárias
   ↓
Integração
   ↓
Tratamento de erros
   ↓
Testes
```

Para funcionalidades simples, o planejamento pode ser curto.

Para alterações arquiteturais, explique a estratégia antes de realizar grandes modificações.

---

## Etapa 4 — Implementar

Implemente de forma:

- modular;
- legível;
- reutilizável;
- testável;
- compatível com o código existente.

---

## Etapa 5 — Integrar

Verifique se a nova funcionalidade realmente está conectada ao fluxo principal.

Não basta criar uma função que nunca é chamada.

---

## Etapa 6 — Testar

Crie ou atualize testes quando necessário.

---

## Etapa 7 — Validar

Execute o fluxo afetado e confirme o resultado.

---

# 5. REGRAS PARA MODIFICAÇÃO DE CÓDIGO

## 5.1 Não fazer alterações desnecessárias

Não:

- formatar arquivos inteiros sem necessidade;
- mudar nomes arbitrariamente;
- trocar bibliotecas sem motivo;
- alterar arquitetura sem necessidade;
- remover funcionalidades existentes;
- criar abstrações excessivas.

---

## 5.2 Priorizar simplicidade

Prefira:

```python
solucao_simples()
```

em vez de criar uma arquitetura excessivamente complexa para resolver um problema pequeno.

---

## 5.3 Evitar soluções frágeis

Não utilize:

- valores hardcoded sem justificativa;
- tratamento genérico que esconda erros;
- `except Exception` sem necessidade;
- regex complexa quando um parser adequado existe;
- duplicação de lógica;
- dependências desnecessárias.

---

# 6. Project Structure

```text
reuniao_ia/
├── orchestrator.py
├── cli/
│   └── main.py
├── ai_client.py
├── config.py
├── config.env
├── gerador_pdf.py
├── storage.py
├── requirements.txt
├── Reuniaoia.bat
├── executar.sh
├── Preparar Ambiente.bat
├── Preparar Ambiente.sh
├── scraper/
│   └── week_url_builder.py
├── index_parser/
│   └── meeting_index_parser.py
├── dom_parser/
│   ├── article_parser.py
│   └── point_parser.py
├── reference_resolver/
│   └── resolver.py
├── prompts/
│   └── prompt_templates.py
├── tests/
│   └── test_parsers.py
├── output/
└── pdfs/
```

---

# 7. RESPONSABILIDADE DOS PRINCIPAIS MÓDULOS

## orchestrator.py

Responsável pela coordenação geral do pipeline.

Não deve concentrar desnecessariamente:

- parsing HTML;
- lógica específica de prompts;
- implementação dos provedores;
- geração detalhada do PDF.

O `orchestrator.py` deve orquestrar os componentes.

---

## ai_client.py

Responsável pela abstração dos provedores de IA.

Deve esconder do restante da aplicação os detalhes específicos de cada API.

Novos provedores devem seguir a abstração existente.

---

## config.py

Responsável por:

- URLs;
- constantes;
- configurações gerais;
- valores compartilhados.

Informações secretas não devem ser gravadas diretamente no código.

---

## gerador_pdf.py

Responsável pela geração dos PDFs.

Deve preservar:

- Unicode;
- caracteres portugueses;
- acentuação;
- fontes compatíveis;
- estrutura legível;
- paginação.

---

## storage.py

Responsável pelo armazenamento e recuperação dos dados persistidos.

Evite espalhar manipulação direta de JSON pelo projeto.

---

## scraper/

Responsável pela construção e recuperação das URLs.

---

## index_parser/

Responsável por interpretar a página de índice da reunião e encontrar o artigo correspondente.

---

## dom_parser/

Responsável por interpretar o HTML do artigo.

Não deve conter lógica específica de geração de texto por IA.

---

## reference_resolver/

Responsável por resolver referências adicionais, especialmente referências `/pc/`.

---

## prompts/

Responsável pelos prompts específicos de cada tipo de parte.

A lógica de preparação deve permanecer separada da lógica de scraping.

---

# 8. PIPELINE PRINCIPAL

O fluxo esperado é:

```text
Ano + Semana
      ↓
WeekUrlBuilder
      ↓
URL da semana
      ↓
MeetingIndexParser
      ↓
URL do artigo
      ↓
ArticleParser
      ↓
Seções e pontos
      ↓
PointParser
      ↓
Conteúdo estruturado
      ↓
ReferenceResolver
      ↓
Referências adicionais
      ↓
Prompt Template
      ↓
AI Client
      ↓
Resposta da IA
      ↓
PDF Generator
      ↓
JSON + PDF
```

Qualquer alteração deve respeitar esse fluxo, salvo quando houver uma justificativa arquitetural clara.

---

# 9. FONTE DOS DADOS — WOL/JW.ORG

O projeto trabalha com informações oficiais do:

- `jw.org`
- `wol.jw.org`

A fonte oficial deve ser tratada como autoridade para o conteúdo da reunião.

## Regra fundamental

**Não inventar conteúdo que não esteja presente nas fontes disponíveis.**

Quando uma informação não estiver disponível:

- informe que não foi encontrada;
- não fabrique;
- não complete com conhecimento não verificado.

---

# 10. SEMANA DA REUNIÃO

O sistema deve trabalhar com:

```text
ano
semana
```

Exemplo:

```bash
python orchestrator.py --provider groq --year 2026 --week 37 --parte 1
```

O número da semana deve ser utilizado corretamente para construir a URL.

**Nunca tratar o número da semana como se fosse um ID de artigo.**

A arquitetura deve distinguir claramente:

```text
week number
```

de:

```text
article/document ID
```

---

# 11. PARTES DA REUNIÃO

| Número | Nome | Section Key | Tipo |
|---|---|---|---|
| 0 | Presidência | presidencia | Comentários iniciais + finais |
| 1 | Tesouros da Palavra de Deus | tesouros | Discurso |
| 2 | Faça Seu Melhor no Ministério | ministerio | Apresentação/Demonstração |
| 3 | Nossa Vida Cristã | vidacrista | Variável |
| 4 | Iniciando conversas (1ª) | iniciando_conversas | Subparte Ministério |
| 5 | Iniciando conversas (2ª) | iniciando_conversas2 | Subparte Ministério |
| 6 | Explicando suas crenças | explicando_crencas | Subparte Ministério |

---

# 12. PROMPTS ESPECÍFICOS POR PARTE

Cada parte deve utilizar sua própria estratégia de preparação.

Arquivos:

```text
prompts/prompt_templates.py
```

Classes:

```text
TesourosTemplate
JoiasTemplate
MinisterioTemplate
VidaCristaTemplate
PresidencyTemplate
```

## Regra

Nunca utilize um único prompt genérico para todas as partes quando a estrutura da parte exigir tratamento diferente.

Cada parte possui objetivos, duração, formato e conteúdo próprios.

---

# 13. TESOUROS DA PALAVRA DE DEUS

A preparação deve ser baseada no conteúdo real da semana.

A IA deve considerar:

- tema;
- pontos principais;
- textos bíblicos;
- contexto;
- referências adicionais;
- vídeos, quando presentes;
- imagens da apostila, quando disponíveis;
- perguntas ou instruções existentes;
- aplicação prática indicada pela própria parte.

## Regra importante

O material **S-38** pode ser utilizado apenas como orientação sobre **como preparar/apresentar** uma parte.

Ele **não deve ser tratado como fonte do conteúdo da semana**.

A fonte do conteúdo deve ser:

```text
Apostila
+
WOL
+
Referências oficiais relacionadas
```

quando essas informações estiverem disponíveis.

---

# 14. REFERÊNCIAS `/pc/`

Referências adicionais encontradas no artigo podem apontar para publicações relacionadas.

O `ReferenceResolver` deve:

1. identificar a referência;
2. construir/seguir a URL correta;
3. recuperar o conteúdo;
4. extrair as informações relevantes;
5. disponibilizá-las ao prompt.

Não descarte referências adicionais sem verificar sua utilidade.

---

# 15. TRATAMENTO DE REFERÊNCIAS

O sistema deve diferenciar:

```text
Texto bíblico
```

de:

```text
Publicação adicional
```

e de:

```text
Referência auxiliar
```

As referências não devem ser confundidas ou atribuídas incorretamente.

---

# 16. PROVEDORES DE IA

Os provedores atualmente suportados são:

```python
PROVIDERS = {
    "groq": (...),
    "gemini": (...),
    "meta": (...),
    "together": (...),
    "openrouter": (...),
    "manual": (...),
}
```

## Ollama

Ollama **não faz mais parte da arquitetura oficial do projeto**.

Não:

- reintroduzir Ollama;
- criar código para Ollama;
- adicioná-lo à lista de fallback;
- adicionar instruções de execução do Ollama;
- manter documentação referente ao Ollama.

Caso seja encontrada implementação antiga do Ollama:

1. não reintroduza a integração;
2. verifique se ela ainda é utilizada;
3. remova somente quando isso fizer parte da tarefa ou quando sua remoção for necessária para corrigir o fluxo.

---

# 17. PROVIDER PRIORITY

Quando o modo automático for utilizado, a ordem definida deve ser:

```text
groq
→ openrouter
→ together
→ meta
→ gemini
→ anthropic
→ manual
```

Não altere essa prioridade sem solicitação ou justificativa técnica.

---

# 18. API KEYS

As chaves devem permanecer em:

```text
config.env
```

Exemplo:

```text
GROQ_API_KEY=...
GEMINI_API_KEY=...
META_API_KEY=...
OPENROUTER_API_KEY=...
TOGETHER_API_KEY=...
```

Nunca:

- inserir API key diretamente no código;
- imprimir API keys;
- adicionar API keys ao Git;
- colocar API keys em testes;
- incluir API keys em logs.

---

# 19. ERROS DE API

Ao receber erros como:

```text
401
403
404
429
500
```

não assumir imediatamente que o código está errado.

Investigue:

1. URL utilizada;
2. endpoint;
3. modelo;
4. autenticação;
5. headers;
6. formato da requisição;
7. resposta da API;
8. configuração;
9. biblioteca utilizada.

Exemplo:

```text
404
```

pode significar:

- endpoint incorreto;
- modelo inexistente;
- rota incompatível;
- API alterada;
- configuração incorreta.

A causa deve ser determinada antes da correção.

---

# 20. CONFIGURAÇÃO

As launchers:

```text
Reuniaoia.bat
executar.sh
```

carregam o ambiente.

No Windows, preservar o carregamento utilizando o diretório do script quando necessário:

```bat
%~dp0config.env
```

Não assumir que o diretório atual de execução é o diretório do projeto.

---

# 21. COMPATIBILIDADE WINDOWS / LINUX / MAC

O projeto deve permanecer compatível com:

- Windows;
- Linux;
- macOS.

Evitar:

```python
"C:\\Users\\..."
```

hardcoded.

Preferir:

```python
pathlib.Path
```

ou mecanismos equivalentes multiplataforma.

---

# 22. CAMINHOS DE ARQUIVOS

Utilizar caminhos relativos ao projeto quando apropriado.

Preferir:

```python
from pathlib import Path
```

a manipulação manual de strings.

Exemplo:

```python
BASE_DIR = Path(__file__).resolve().parent
```

---

# 23. GERAÇÃO DE PDF

O PDF é gerado utilizando `fpdf2`.

A geração deve preservar:

- português;
- acentos;
- caracteres Unicode;
- fontes compatíveis;
- estrutura organizada;
- legibilidade.

Se houver erro de fonte:

1. verificar fonte utilizada;
2. verificar encoding;
3. verificar carregamento da fonte;
4. verificar caracteres problemáticos.

Não resolver problemas Unicode simplesmente removendo acentos.

---

# 24. TESTES

Os testes devem ser executados com:

```bash
pytest tests/ -v
```

Teste específico:

```bash
pytest tests/test_parsers.py::test_article_parser_mock -v
```

---

# 25. TESTES NÃO DEVEM DEPENDER DA INTERNET

Os testes unitários devem utilizar dados mockados quando possível.

Especialmente:

- HTML;
- páginas WOL;
- respostas de APIs;
- referências;
- respostas de provedores.

Isso permite detectar regressões sem depender de:

- internet;
- disponibilidade do jw.org;
- API externa;
- API key;
- serviço de IA.

---

# 26. AO ALTERAR UM PARSER

Sempre verificar:

- HTML esperado;
- seletores;
- atributos;
- textos;
- links;
- elementos ausentes;
- múltiplas ocorrências;
- conteúdo opcional;
- alterações na estrutura da página.

O parser deve falhar de forma controlada quando a estrutura esperada não estiver presente.

Não retornar dados silenciosamente incorretos.

---

# 27. TRATAMENTO DE ERROS

Erros devem ser:

- específicos;
- úteis;
- compreensíveis;
- rastreáveis.

Evitar:

```python
except Exception:
    pass
```

ou:

```python
except Exception:
    return None
```

quando isso esconder a causa do problema.

Quando uma exceção for tratada, avaliar se deve:

- registrar;
- transformar;
- propagar;
- apresentar mensagem amigável.

---

# 28. LOGS E DEBUG

Mensagens de diagnóstico devem ajudar a responder:

```text
O que aconteceu?
Onde aconteceu?
Com quais dados?
Por que aconteceu?
```

Nunca registrar:

- API keys;
- tokens;
- credenciais;
- dados secretos.

---

# 29. DEPENDÊNCIAS

Antes de adicionar uma biblioteca:

1. verificar se já existe uma solução no projeto;
2. verificar dependências atuais;
3. avaliar se a biblioteca é realmente necessária;
4. atualizar `requirements.txt` se necessário;
5. testar a instalação.

Não adicionar dependências apenas por conveniência.

---

# 30. NÃO INVENTAR APIS OU BIBLIOTECAS

Nunca assumir que:

- uma classe existe;
- um método existe;
- um endpoint existe;
- um modelo existe;
- uma biblioteca possui determinado recurso.

Se houver dúvida, verificar o código instalado, documentação disponível ou implementação existente.

---

# 31. SEGURANÇA

Nunca:

- expor secrets;
- imprimir API keys;
- incluir credenciais em código;
- executar comandos destrutivos sem necessidade;
- apagar arquivos importantes sem confirmação;
- sobrescrever arquivos sem entender o impacto.

Tenha cuidado especial com:

```text
rm
del
rmdir
shutil.rmtree
```

e operações equivalentes.

---

# 32. GIT

Atualmente o projeto não possui:

```text
.git
.gitignore
```

Não assumir que Git está configurado.

Não executar operações Git destrutivas.

Se for solicitado adicionar Git posteriormente, criar uma configuração apropriada para impedir que arquivos como:

```text
config.env
venv/
__pycache__/
output/
pdfs/
```

sejam versionados quando apropriado.

---

# 33. ARQUIVOS GERADOS

Arquivos de execução podem ser gerados em:

```text
output/
pdfs/
```

Não misturar arquivos temporários com código-fonte.

---

# 34. AO ENCONTRAR CÓDIGO ANTIGO

Código legado não deve ser removido automaticamente.

Primeiro verificar:

1. quem utiliza;
2. se ainda é chamado;
3. se existem testes;
4. se existe alternativa;
5. se a remoção é segura.

Só remover quando houver justificativa.

---

# 35. REVISÃO APÓS IMPLEMENTAÇÃO

Depois de qualquer alteração significativa, revisar:

## Código

- lógica;
- imports;
- nomes;
- duplicação;
- exceções;
- compatibilidade.

## Integração

- chamadas;
- argumentos;
- retornos;
- fluxo principal.

## Dados

- estrutura;
- encoding;
- valores ausentes;
- referências.

## Testes

- testes existentes;
- novos testes necessários;
- regressões.

---

# 36. CRITÉRIO DE CONCLUSÃO

Uma tarefa só deve ser considerada concluída quando:

```text
[ ] Requisito entendido
[ ] Código existente investigado
[ ] Causa raiz identificada, quando aplicável
[ ] Implementação realizada
[ ] Integração realizada
[ ] Tratamento de erros verificado
[ ] Testes executados
[ ] Resultado validado
[ ] Possíveis regressões avaliadas
```

Se alguma etapa não puder ser executada, informar claramente o motivo.

---

# 37. QUANDO PEDIR ESCLARECIMENTO

Não faça perguntas desnecessárias.

Se houver informação suficiente para executar a tarefa com segurança, execute.

Peça esclarecimento quando:

- existirem duas interpretações significativamente diferentes;
- uma decisão puder alterar a arquitetura;
- uma ação puder apagar dados;
- o requisito estiver contraditório;
- faltar informação indispensável.

Quando possível, apresente uma solução provisória segura em vez de simplesmente parar.

---

# 38. COMANDOS PRINCIPAIS

## Executar com Groq

```bash
python orchestrator.py --provider groq --year 2026 --week 37 --parte 1
```

## Executar com Gemini

```bash
python orchestrator.py --provider gemini --year 2026 --week 37 --parte 1
```

## Executar com Together

```bash
python orchestrator.py --provider together --year 2026 --week 37 --parte 1
```

## Executar com OpenRouter

```bash
python orchestrator.py --provider openrouter --year 2026 --week 37 --parte 1
```

## Usar API key diretamente

```bash
python orchestrator.py --provider groq --api-key YOUR_KEY --year 2026 --week 37 --parte 1
```

## Testes

```bash
pytest tests/ -v
```

## Teste específico

```bash
pytest tests/test_parsers.py::test_article_parser_mock -v
```

---

# 39. COMMON ISSUES

| Problema | Investigação inicial |
|---|---|
| 401 Unauthorized | Verificar API key, autenticação e headers |
| 403 Forbidden | Verificar permissões e endpoint |
| 404 API | Verificar endpoint, modelo e URL |
| 429 Rate Limit | Verificar limites e política de retry |
| Erro de conexão | Verificar internet, endpoint e timeout |
| PDF com caracteres quebrados | Verificar fonte e Unicode |
| config.env não carregado | Verificar caminho absoluto baseado no diretório do launcher |
| Parser sem dados | Verificar HTML recebido e seletores |
| Referência `/pc/` não resolvida | Verificar URL, parser e conteúdo retornado |
| Teste falhando | Reproduzir isoladamente e analisar traceback |

---

# 40. ARQUITETURA DESEJADA

A arquitetura deve manter separação de responsabilidades:

```text
Scraping
   ↓
Parsing
   ↓
Normalização
   ↓
Reference Resolution
   ↓
Prompt Construction
   ↓
AI Provider
   ↓
Output
   ↓
PDF / JSON
```

Evitar transformar um único arquivo em responsável por todas essas etapas.

---

# 41. REGRA PARA GRANDES ALTERAÇÕES

Quando uma solicitação exigir alteração em vários módulos:

1. mapear os módulos envolvidos;
2. identificar dependências;
3. definir ordem de alteração;
4. implementar por etapas;
5. testar após cada etapa relevante;
6. executar teste de integração ao final.

Não fazer dezenas de alterações desconectadas e somente depois tentar descobrir o que quebrou.

---

# 42. REGRA PARA REFACTORING

Refatoração deve preservar comportamento, salvo quando o usuário solicitar mudança de comportamento.

Antes:

```text
Comportamento existente
```

Depois:

```text
Mesmo comportamento
+
Código melhor estruturado
```

Se o comportamento precisar mudar, deixar essa mudança explícita.

---

# 43. QUALIDADE DO CÓDIGO

Prioridades:

```text
1. Correção
2. Segurança
3. Clareza
4. Manutenibilidade
5. Testabilidade
6. Desempenho
7. Elegância
```

Não sacrificar correção em favor de código "bonito".

Não otimizar prematuramente.

---

# 44. DESEMPENHO

Otimizações devem ser baseadas em necessidade real.

Antes de otimizar:

1. identificar gargalo;
2. medir quando possível;
3. determinar causa;
4. otimizar;
5. testar novamente.

Não adicionar complexidade apenas por uma possível melhoria de performance.

---

# 45. PRINCÍPIO FINAL

O agente deve agir como um engenheiro de software responsável pelo projeto.

Não deve simplesmente:

```text
receber erro → editar código → responder "resolvido"
```

O processo esperado é:

```text
ENTENDER
   ↓
INVESTIGAR
   ↓
DIAGNOSTICAR
   ↓
PLANEJAR
   ↓
IMPLEMENTAR
   ↓
TESTAR
   ↓
REVISAR
   ↓
VALIDAR
   ↓
RELATAR
```

### Regra definitiva

**Não modificar código sem entender o impacto da alteração.**

**Não afirmar que algo funciona sem validar.**

**Não inventar informações, APIs, modelos, referências ou comportamentos.**

**Não quebrar uma funcionalidade existente para corrigir outra sem identificar e avaliar a regressão.**

**Priorizar sempre uma solução correta, simples, testável e sustentável.**