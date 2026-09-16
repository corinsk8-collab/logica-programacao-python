# Como Comunicar — Projeto Reunião IA

> Guia de 1 página para reportar erros, pedir features e validar correções sem retrabalho.
> Linguagem padrão: **PT-BR técnico simples** (explico o que mudei, por que e o que você faz agora).

**Última atualização:** 2026-09-15

---

## 1) Quando algo quebrar — use este template (30s)

Copie e cole preenchido:

```
O QUE EU ESPERAVA:

O QUE ACONTECEU:

PASSOS PARA REPETIR:
1) 
2) 
3) 

PRINT/LOG (cole o bloco [DEBUG] ou mensagem de erro):

ARQUIVO QUE ABRI (atalho ou caminho):
```

**Exemplo real bom (seu último):**
```
O QUE EU ESPERAVA: escolher 2 (9Router) e ir direto para [2/4]
O QUE ACONTECEU: mostrou [OK] NINEROUTER_KEY mas pediu "Cole sua chave"
PASSOS: 1) duplo clique em Reuniaoia.bat 2) escolhi 2
LOG: [DEBUG] [OK] NINEROUTER_KEY / Provedor: 9router / Cole sua chave...
ARQUIVO: C:\Users\Casa\Documents\reuniao_ia\Reuniaoia.bat
```
> Foi assim que achei o bug de `if defined` dentro de `( )` em minutos.

---

## 2) Quando pedir feature/mudança — use este template

```
OBJETIVO (1 frase):

EXEMPLO EXATO DO ESPERADO (cole da apostila/print):
Formato e referências como devem sair:

O QUE NÃO PODE ENTRAR:

PRIORIDADE: [alta / média / baixa]
```

**Exemplo real bom (Tesouros):**
```
OBJETIVO: Tesouros só com discurso + sub-tópicos + PERGUNTE-SE
EXEMPLO: 1. Jeová recompensa... (10 min) / 3 sub-tópicos (Jer. 34:8-11; jr...) / PERGUNTE-SE: 'Estou decidido...'
NÃO PODE: Joias, Leitura da Bíblia, Adoração
```

---

## 3) Como vamos validar (sem perder tempo)

- **Eu valido sem gastar API:** gero `prompt_usado` e verifico se contém/nao contém termos.
- **Você valida em 1 clique:**
  1. `VERIFICAR_CHAVES.bat` → tem que dar `[OK]` (só len/prefixo, nunca valor)
  2. `Reuniaoia.bat` → não pode pedir chave se já está em `config.env`
  3. `output/reuniao_*_parte1.json` → `prompt_usado` sem `Leitura`/`Joias` quando for Tesouros

**Um problema por vez:** corrijo chaves primeiro, só depois ativo Tesouros. Evita quebrar o que já funciona.

---

## 4) Regras que já estão ativas (você não precisa pedir)

- **Auto-documentar todo fix** em `LIÇÕES_APRENDIDAS.md` (fato, causa, correção, como não repetir) + memória `licoes-aprendidas-reuniao-ia`.
- **Nunca logar valor de chave** — só `len` e `prefixo`.
- **Fonte única oficial:** `C:\Users\Casa\Documents\reuniao_ia` (a `Nova pasta` é só espelho até definirmos).
- **`config.env` sempre:** UTF-8 sem BOM, sem espaço no fim, sem linha vazia extra.

---

## 5) Como eu vou te responder (PT-BR técnico simples)

- Digo **o que era fato** e **o que é hipótese**.
- Digo **arquivo:linha** do que mudei.
- Digo **o que você faz agora** em 2-3 passos.
- Se for correção grande, pergunto antes; se for pequena, já aplico e mostro o teste.

---

## Checklist rápido antes de me chamar

- [ ] Colei o template preenchido (esperado vs acontecido + log)
- [ ] Disse qual arquivo/atalho abri
- [ ] Se for Tesouros, colei o exemplo exato da apostila

> Dúvida rápida? Só mande o log `[DEBUG]` + "o que eu esperava". Eu cuido do resto.
