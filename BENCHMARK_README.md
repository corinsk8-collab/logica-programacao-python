# Benchmark: 9Router vs Groq

Script para comparar qualidade e performance entre os dois provedores de IA.

## Como usar

### Teste Padrão (Semana 37, Parte 1)
```bash
cd C:\Users\Casa\Documents\reuniao_ia
python benchmark_providers.py
```

### Teste Customizado
```bash
# Semana 38, Parte 2
python benchmark_providers.py --week 38 --parte 2

# Semana 36, Parte 3 (Nossa Vida Cristã)
python benchmark_providers.py --week 36 --parte 3

# Ano 2025, Semana 10, Parte 0 (Presidência)
python benchmark_providers.py --year 2025 --week 10 --parte 0
```

## O que é medido

### Tempo de Resposta
- ⏱️ Tempo total do pipeline (rede + IA + processamento)
- Qual provedor é mais rápido
- Percentual de diferença

### Tamanho do Discurso
- 📄 Caracteres gerados
- 📊 Palavras
- Comparação entre provedores

### Qualidade
- 🎯 Recomendação (qual é melhor)
- 📝 Observações sobre diferenças
- Heurística: tamanho + velocidade

## Saída

Exemplo de relatório:

```
============================================================
RELATÓRIO COMPARATIVO
============================================================

Semana: 37 | Parte: 1
Timestamp: 2026-09-15T01:00:57.426Z

✅ AMBOS OS PROVEDORES SUCESSO

TEMPO DE RESPOSTA:
  9Router: 3.45s
  Groq:    5.12s
  Diferença: -1.67s (32.6%)
  Mais rápido: 9ROUTER

TAMANHO DO DISCURSO:
  9Router: 2847 chars / 512 palavras
  Groq:    2956 chars / 531 palavras
  Diferença: 109 chars / 19 palavras

QUALIDADE:
  Recomendação: 9Router (melhor custo-benefício)
  Observações:
    • 9Router é significativamente mais rápido (3.45s vs 5.12s)
    • Ambos geraram discursos de tamanho comparável

📁 Relatório salvo: benchmarks/benchmark_w37_p1_20260915_010057.json
```

## Arquivos Gerados

Cada benchmark gera:
- `benchmarks/benchmark_w{semana}_p{parte}_{timestamp}.json` — Relatório completo em JSON

## Interpretação dos Resultados

### Se 9Router é mais rápido
- ✅ **Bom**: Usa menos recursos, economiza tempo
- 🤔 **Verificar**: Se a qualidade é comparable

### Se Groq é mais rápido
- ⚠️ **Considerar**: Talvez Groq seja melhor para este tipo de conteúdo
- 🔍 **Analisar**: Se 9Router falhou ou ficou lento

### Se tamanhos são similares
- ✅ **Bom**: Ambos geram conteúdo de qualidade comparable
- 📊 **Usar**: Aquele que é mais rápido

### Se um gera muito mais conteúdo
- 🤔 **Avaliar**: Se é completude ou redundância
- ✅ **Ideal**: Tamanho similar com qualidade equivalente

## Casos de Uso

**Use este script para:**
1. ✅ Validar se 9Router é realmente bom em produção
2. ✅ Detectar degradação de performance ao longo do tempo
3. ✅ Comparar diferentes partes da reunião
4. ✅ Decidir qual provedor usar em qual situação
5. ✅ Documentar performance para relatórios

## Próximos Passos

- [ ] Executar benchmark em diferentes partes (0-6)
- [ ] Testar semanas diferentes
- [ ] Compilar histórico de performance
- [ ] Gerar gráficos de tendência
- [ ] Avaliar ROI (tempo de execução vs qualidade)

## Relacionado

- `orchestrator.py` — Pipeline principal
- `ai_client.py` — Provedores de IA
- Memória: `9router-reuniao-ia-integration.md`
