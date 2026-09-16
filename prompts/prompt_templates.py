"""
Sistema de Prompts Modulares por Parte da Reuniao
Cada parte tem template especifico com estrutura e objetivo proprios.
"""
import re
import hashlib
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from abc import ABC, abstractmethod


@dataclass
class PartContext:
    """Contexto comum para todas as partes"""
    semana_titulo: str = ""
    tema_semana: str = ""
    numero_semana: int = 0
    ano: int = 0
    capitulos_biblicos: str = ""
    pontos_completos: List[Dict] = field(default_factory=list)
    referencias_resolvidas: List[Dict] = field(default_factory=list)
    sentinela: Dict = field(default_factory=dict)
    canticos: List[str] = field(default_factory=list)
    imagens: List[Dict] = field(default_factory=list)
    videos: List[Dict] = field(default_factory=list)
    duracao_alvo_min: Optional[int] = None
    leitura_biblica: str = ""
    semana_meta: Dict = field(default_factory=dict)
    parte_numero: Optional[str] = None
    titulo_parte: str = ""
    conteudo_ja_utilizado: List[Dict] = field(default_factory=list)
    instrucoes_apostila: List[str] = field(default_factory=list)
    proxima_semana_titulo: str = ""
    proxima_semana_tema: str = ""
    proxima_semana_leitura: str = ""
    # Joias — campos específicos (retrocompatíveis)
    leitura_restrita: str = ""
    tesouros_detalhes: List[Dict] = field(default_factory=list)


REGRAS_FUNDAMENTAIS = """=== REGRAS FUNDAMENTAIS (APLICAVEIS A TODAS AS PARTES) ===

REGRA FUNDAMENTAL - FONTES DE CONTEUDO vs ORIENTACAO DE APRESENTACAO:
+-------------------------------+----------------------------------+
| FONTE DE CONTEUDO             | ORIENTACAO DE APRESENTACAO       |
+-------------------------------+----------------------------------+
| Apostila da semana            | Define conteudo e estrutura      |
| Biblia                        | Fonte principal textos biblicos  |
| Publicacao vinculada          | Complementa ponto (nao substitui)|
| Video/Imagem da apostila      | Incorporar quando indicado       |
| S-38 (Manual)                 | Ensina COMO apresentar           |
+-------------------------------+----------------------------------+

REGRAS CRITICAS:
1. CONTEUDO EXCLUSIVO JW.ORG
2. S-38 APENAS COMO GUIA (estrutura, nao conteudo)
3. PUBLICACOES ADICIONAIS: so as listadas nesta parte
4. VIDEOS E IMAGENS: so os da apostila desta semana
5. NENHUM CONTEUDO INVENTADO
6. LINGUAGEM SIMPLES
7. ESTRUTURA S-38: Abertura -> Desenvolvimento -> Conclusao
8. SENTINELA APLICADA

FONTE FECHADA (OBRIGATORIO):
Use APENAS textos biblicos, publicacoes, imagens e videos listados em
"CONTEUDO EXATO" desta parte/semana. E PROIBIDO:
- Citar versiculo ou publicacao NAO listado abaixo.
- Inventar ilustracao, fato historico ou dado secular nao contido nas fontes.
- Reordenar pontos ou adicionar ponto extra.
"""


def _prompt_version() -> str:
    """Hash curto dos templates ativos (para rastrear prompt drift no JSON)."""
    h = hashlib.sha256()
    for cls in (TesourosTemplate, JoiasTemplate, MinisterioTemplate, VidaCristaTemplate, PresidencyTemplate):
        try:
            h.update(cls.__name__.encode())
            h.update(cls.__doc__.encode() if cls.__doc__ else b"")
            import inspect
            h.update(inspect.getsource(cls.build_prompt).encode())
        except Exception:
            pass
    return h.hexdigest()[:8]


def _agrupar_pontos(pontos_completos):
    """Agrupa itens brutos em pontos estruturados (titulo + corpo)"""
    pontos = []
    current = None
    for item in pontos_completos:
        if item.get("_is_point_title"):
            if current:
                pontos.append(current)
            current = {
                "numero": str(item.get("_point_number", "")),
                "titulo_completo": item.get("text", ""),
                "referencias": item.get("references", []),
                "corpo": [],
            }
        elif item.get("_is_point_body") and current:
            current["corpo"].append(item.get("text", ""))
    if current:
        pontos.append(current)
    return pontos


def _format_referencias_resolvidas(referencias, max_items=8):
    if not referencias:
        return ""
    linhas = ["=== CONTEUDO DAS PUBLICACOES REFERENCIADAS ==="]
    for ref in referencias[:max_items]:
        if ref.get("full_text"):
            linhas.append("  - [{url}] {text}".format(url=ref["url"], text=ref["full_text"][:2000]))
        elif ref.get("popup_text"):
            linhas.append("  - [{url}] {text}".format(url=ref["url"], text=ref["popup_text"][:600]))
    return "\n".join(linhas)


def _format_metadados_semana(ctx):
    linhas = []
    if getattr(ctx, "canticos", None) and ctx.canticos:
        linhas.append("CANTICOS DA SEMANA: " + ", ".join(ctx.canticos))
    if getattr(ctx, "imagens", None) and ctx.imagens:
        linhas.append("IMAGENS DA APOSTILA:")
        for img in ctx.imagens[:4]:
            legenda = img.get("legenda") or img.get("alt", "")
            if legenda:
                linhas.append("  - " + legenda)
    if getattr(ctx, "videos", None) and ctx.videos:
        linhas.append("VIDEOS INDICADOS:")
        for vid in ctx.videos[:4]:
            tit = vid.get("titulo", "")
            if tit:
                linhas.append("  - " + tit)
    return "\n".join(linhas) if linhas else ""


# ── Envelope padronizado (Spec #13 — separadores adaptáveis) ──────────────
_SEP_LINE = "-" * 40

def _sep(titulo: str) -> str:
    return f"{_SEP_LINE}\n{titulo}\n{_SEP_LINE}"


def _format_pontos_apostila(pontos) -> str:
    if not pontos:
        return ""
    linhas = ["[PONTOS DA APOSTILA]"]
    for p in pontos:
        linhas.append(f"  {p.get('titulo_completo','')}")
        for c in p.get("corpo", []):
            linhas.append(f"    - {c}")
    return "\n".join(linhas)


def _format_textos_biblicos(pontos, leitura_biblica: str = "") -> str:
    refs = []
    for p in pontos:
        for ref in p.get("referencias", []):
            label = ref.get("label", "") if isinstance(ref, dict) else str(ref)
            # Heurística: contém capítulo:versículo
            if re.search(r"\d+:\d+", label):
                if label not in refs:
                    refs.append(label)
    if leitura_biblica and leitura_biblica not in refs:
        # Leitura bíblica só se fizer parte do ponto (ex.: Tesouros não deve listar leitura semanal solta)
        pass
    if not refs:
        return ""
    linhas = ["[TEXTOS BÍBLICOS]"]
    for r in refs:
        linhas.append(f"  - {r}")
    linhas.append("  (Explique apenas os textos necessários para desenvolver os pontos; não faça comentário geral de todos os versículos.)")
    return "\n".join(linhas)


def _format_imagens_envelope(ctx, pontos) -> str:
    if not getattr(ctx, "imagens", None):
        return ""
    linhas = ["[IMAGENS]"]
    for img in ctx.imagens[:4]:
        legenda = (img.get("legenda") or img.get("alt", "")).strip()
        if not legenda:
            legenda = img.get("src", "")
        linhas.append(f"  - {legenda}")
    linhas.append("  Instrução (quando houver imagem associada à parte):")
    linhas.append("    1) identifique o que ela representa; 2) relacione-a ao ponto correspondente;")
    linhas.append("    3) utilize-a para reforçar a explicação; 4) não invente detalhes não identificáveis.")
    linhas.append("  A imagem deve fazer parte da lógica da apresentação quando a apostila indicar que ela deve ser considerada.")
    return "\n".join(linhas)


def _format_videos_envelope(ctx) -> str:
    if not getattr(ctx, "videos", None):
        return ""
    linhas = ["[VÍDEOS]"]
    for vid in ctx.videos[:4]:
        tit = vid.get("titulo", "") or vid.get("url", "")
        linhas.append(f"  - {tit}")
    linhas.append("  Instrução (quando houver vídeo): respeite a instrução da apostila; incorpore o vídeo")
    linhas.append("  na estrutura; não invente o conteúdo; não trate o vídeo como apenas ilustração.")
    return "\n".join(linhas)


def _format_perguntas_envelope(pontos) -> str:
    perguntas = []
    for p in pontos:
        titulo = p.get("titulo_completo", "")
        corpo_join = " ".join(p.get("corpo", []))
        if "?" in titulo or "PERGUNTE-SE" in corpo_join.upper() or "?" in corpo_join:
            perguntas.append(p)
    if not perguntas:
        return ""
    linhas = ["[PERGUNTAS]"]
    for p in perguntas:
        linhas.append(f"  - {p.get('titulo_completo','')}")
        for c in p.get("corpo", []):
            if "?" in c or "PERGUNTE-SE" in c.upper():
                linhas.append(f"      {c}")
    return "\n".join(linhas)


def _format_referencias_envelope(pontos) -> str:
    refs = []
    for p in pontos:
        for ref in p.get("referencias", []):
            label = ref.get("label", "") if isinstance(ref, dict) else str(ref)
            if label and label not in refs:
                refs.append(label)
    if not refs:
        return ""
    linhas = ["[REFERÊNCIAS E PUBLICAÇÕES]"]
    for r in refs:
        linhas.append(f"  - {r}")
    return "\n".join(linhas)


def _format_instrucoes_apostila(ctx) -> str:
    instr = getattr(ctx, "instrucoes_apostila", None) or []
    # Fallback: extrair duração/th lição do titulo_parte se não vier preenchido
    if not instr and getattr(ctx, "titulo_parte", ""):
        instr = [ctx.titulo_parte]
    if not instr:
        return ""
    linhas = ["[INSTRUÇÕES DA APOSTILA]"]
    for i in instr:
        linhas.append(f"  - {i}")
    return "\n".join(linhas)


def _format_conteudo_ja_utilizado(ctx) -> str:
    lista = getattr(ctx, "conteudo_ja_utilizado", None) or []
    if not lista:
        return ""
    linhas = ["Esse bloco serve SOMENTE para evitar repetição. Não desenvolva esse conteúdo."]
    for item in lista:
        nome = item.get("nome", "") if isinstance(item, dict) else str(item)
        titulo = item.get("titulo_parte", "") if isinstance(item, dict) else ""
        if titulo:
            linhas.append(f"  - {nome}: {titulo}")
        else:
            linhas.append(f"  - {nome}")
    return "\n".join(linhas)


def _parse_leitura_restrita(leitura_biblica: str) -> str:
    """Normaliza a leitura da semana para instrução explícita (ex: 'Jeremias 34–36' → 'Jeremias 34, 35 e 36')."""
    if not leitura_biblica:
        return ""
    t = leitura_biblica.strip()
    # Caso típico: "JEREMIAS 34-36" / "JEREMIAS 34–36" / "JEREMIAS 34" / "JEREMIAS 34, 35"
    # Apenas normaliza travessão e formata instrução clara
    t_norm = t.replace("–", "-").replace("—", "-")
    # Extrai livro + intervalo
    m = re.match(r"^\s*([A-Za-zÀ-ú°\s\.]+?)\s+(\d+)\s*-\s*(\d+)\s*$", t_norm)
    if m:
        livro = m.group(1).strip()
        a = int(m.group(2)); b = int(m.group(3))
        if a <= b and (b - a) <= 10:
            lista = ", ".join(f"{livro} {n}" for n in range(a, b + 1)[:-1])
            ultimo = f"{livro} {b}"
            if lista:
                return f"{lista} e {ultimo}"
            return ultimo
    return t


def _format_leitura_restrita_block(ctx) -> str:
    leitura = getattr(ctx, "leitura_restrita", "") or getattr(ctx, "leitura_biblica", "")
    if not leitura:
        return ""
    restrita = _parse_leitura_restrita(leitura)
    linhas = ["[LEITURA BÍBLICA DA SEMANA — RESTRIÇÃO OBRIGATÓRIA]"]
    linhas.append(f"  Designada: {leitura}")
    if restrita and restrita != leitura:
        linhas.append(f"  Expandida: {restrita}")
    linhas.append("  REGRA: As joias da Pergunta 2 DEVEM vir exclusivamente desta leitura. Nenhum capítulo fora dela.")
    return "\n".join(linhas)


def _format_tesouros_detalhes_block(ctx) -> str:
    detalhes = getattr(ctx, "tesouros_detalhes", None) or []
    if not detalhes:
        return ""
    linhas = ["[CONTEÚDO JÁ USADO EM TESOUROS — NÃO REPETIR A MESMA IDEIA]"]
    linhas.append("  Análise interna obrigatória: identifique versículos, ideias, temas, aplicações e publicações já usados em Tesouros.")
    linhas.append("  REGRA: Evitar repetição de IDEIA, não apenas de referência. Se o mesmo versículo tiver detalhe novo, pode usar com descoberta diferente.")
    for d in detalhes[:10]:
        titulo = d.get("titulo_completo", "") or d.get("titulo", "")
        refs = ", ".join(r.get("label","") for r in d.get("referencias", []) if r.get("label"))
        corpo = "; ".join(d.get("corpo", [])[:2])
        linha = f"  - {titulo}"
        if refs:
            linha += f" [{refs}]"
        if corpo:
            linha += f" — {corpo[:180]}"
        linhas.append(linha)
    linhas.append("  Objetivo: Joias devem complementar Tesouros com descobertas NOVAS da mesma leitura.")
    return "\n".join(linhas)


def _build_envelope(ctx, parte_numero: str, blocos: dict) -> str:
    """Monta o prompt final no envelope padronizado (omitindo blocos vazios)."""
    partes = []
    # CONTEXTO DA REUNIÃO
    partes.append(_sep("CONTEXTO DA REUNIÃO"))
    partes.append(f"Semana: {ctx.semana_titulo}")
    partes.append(f"Leitura bíblica: {ctx.leitura_biblica}")
    partes.append(f"Tema: {ctx.tema_semana}")
    if ctx.canticos:
        partes.append(f"Cânticos: {', '.join(ctx.canticos[:2])}")
    # PARTE SELECIONADA
    partes.append("")
    partes.append(_sep("PARTE SELECIONADA"))
    partes.append(f"Tipo: {blocos.get('tipo','')}")
    if blocos.get("titulo_parte"):
        partes.append(f"Título: {blocos['titulo_parte']}")
    if ctx.tema_semana:
        partes.append(f"Tema: {ctx.tema_semana}")
    if blocos.get("tempo"):
        partes.append(f"Tempo: {blocos['tempo']}")
    partes.append(f"Parte: {parte_numero}")
    # CONTEÚDO OFICIAL DA PARTE
    partes.append("")
    partes.append(_sep("CONTEÚDO OFICIAL DA PARTE"))
    for chave in ["pontos", "textos_biblicos", "referencias", "imagens", "videos", "perguntas", "instrucoes"]:
        val = blocos.get(chave, "")
        if val and val.strip():
            partes.append("")
            partes.append(val)
    # CONTEÚDO JÁ UTILIZADO
    ja_util = _format_conteudo_ja_utilizado(ctx)
    if ja_util:
        partes.append("")
        partes.append(_sep("CONTEÚDO JÁ UTILIZADO NA REUNIÃO"))
        partes.append(ja_util)
    # REGRAS ESPECÍFICAS
    if blocos.get("regras"):
        partes.append("")
        partes.append(_sep("REGRAS ESPECÍFICAS DA PARTE"))
        partes.append(blocos["regras"])
    # TAREFA
    if blocos.get("tarefa"):
        partes.append("")
        partes.append(_sep("TAREFA"))
        partes.append(blocos["tarefa"])
    return "\n".join(partes)


def _build_regras_fundamentais():
    return REGRAS_FUNDAMENTAIS


def _build_estrutura_saida_padronizada():
    return """=== ESTRUTURA DE SAIDA OBRIGATORIA ===
Sua resposta DEVE seguir exatamente esta estrutura:

OBJETIVO DA PARTE
[Uma frase descrevendo o objetivo central desta parte]

ESTRUTURA
[Resumo da estrutura: ex: 'Abertura -> 3 Pontos -> Conclusao']

INTRODUCAO
[Texto da introducao, se aplicavel]

PONTO 1
  Ideia principal: [Uma frase]
  Texto biblico: [Referencia e texto]
  Explicacao: [Explicacao baseada no texto biblico + publicacoes]
  Aplicacao: [Como aplicar na vida]
  Publicacao relacionada: [Citacao da publicacao, se houver]
  Imagem/video: [Descricao, se indicado na apostila]
  Transicao: [Frase de transicao para o proximo ponto]

PONTO 2
  ...

CONCLUSAO
[Recapitulacao + encorajamento + convite estudo/oracao]

CONTROLE DE TEMPO
[Ex: Abertura 1min | P1 3min | P2 3min | P3 2min | Conclusao 2min = 11min]
"""


class TesourosTemplate:
    """TESOUROS DA PALAVRA DE DEUS - 1 discurso com sub-topicos + pergunta final"""

    part_name = "Tesouros da Palavra de Deus"
    part_number = "1"

    def build_prompt(self, ctx):
        pontos = _agrupar_pontos(ctx.pontos_completos)

        discurso = None
        for ponto in pontos:
            titulo_lower = ponto.get("titulo_completo", "").lower()
            if any(k in titulo_lower for k in ["joias", "leitura da biblia", "leitura da bíblia"]):
                continue
            discurso = ponto
            break
        if discurso is None and pontos:
            discurso = pontos[0]

        pergunta_final = ""
        subtopicos = []
        if discurso:
            for c in discurso.get("corpo", []):
                if "PERGUNTE-SE" in c.upper():
                    pergunta_final = c.strip()
                elif c.strip():
                    subtopicos.append(c.strip())
            if not pergunta_final:
                for p in pontos:
                    for c in p.get("corpo", []):
                        if "PERGUNTE-SE" in c.upper() and "?" in c:
                            pergunta_final = c.strip()
                            break
                    if pergunta_final:
                        break

        seen = set()
        subtopicos = [s for s in subtopicos if not (s in seen or seen.add(s))]

        # Blocos estruturados para o envelope
        pontos_agrup = [discurso] if discurso else []
        # [PONTOS DA APOSTILA] customizado para Tesouros (titulo + sub-topicos)
        if discurso:
            pontos_txt_lines = ["[PONTOS DA APOSTILA]", f"  Título: {discurso.get('titulo_completo','')}"]
            if subtopicos:
                pontos_txt_lines.append("  Sub-tópicos:")
                for idx, st in enumerate(subtopicos, 1):
                    pontos_txt_lines.append(f"    {idx}. {st}")
            if pergunta_final:
                pontos_txt_lines.append(f"  {pergunta_final}")
            pontos_block = "\n".join(pontos_txt_lines)
        else:
            pontos_block = _format_pontos_apostila(pontos_agrup)

        textos_block = _format_textos_biblicos(pontos_agrup, ctx.leitura_biblica)
        referencias_block = _format_referencias_envelope(pontos_agrup)
        # Anexa publicações resolvidas ao bloco de referências (enriquece sem inventar)
        if ctx.referencias_resolvidas:
            resolvido_txt = _format_referencias_resolvidas(list(ctx.referencias_resolvidas)[:5], max_items=5)
            if resolvido_txt:
                referencias_block = (referencias_block + "\n\n" + resolvido_txt) if referencias_block else resolvido_txt
        imagens_block = _format_imagens_envelope(ctx, pontos_agrup)
        videos_block = _format_videos_envelope(ctx)
        perguntas_block = ""
        if pergunta_final:
            perguntas_block = f"[PERGUNTAS]\n  - {pergunta_final}"
        instrucoes_block = _format_instrucoes_apostila(ctx)

        regras = (
            REGRAS_FUNDAMENTAIS
            + "\n\nREGRAS EXTRAS — TESOUROS:\n"
            + "- INCLUIR APENAS o discurso de Tesouros (1 título + sub-tópicos + PERGUNTE-SE). Não citar Joias (1b) nem Leitura.\n"
            + "- Explique os textos bíblicos necessários para desenvolver os pontos; não transforme em comentário geral de todos os versículos.\n"
            + "- Quando houver imagem/vídeo associado à parte, integre conforme instruções acima (não invente detalhes).\n"
            + "- Formato esperado: '1. Título (10 min)' + sub-tópicos com (texto; material) + PERGUNTE-SE. Exemplo:\n"
            + "  '1. Jeová recompensa quem sempre é obediente a ele (10 min)' + 3 sub-tópicos (Jer. 34:8-11; jr…)\n"
            + "- Pesquisa: não realizar pesquisa ampla desnecessária; só pesquisar se explicitamente autorizado e quando a resposta não estiver no material."
        )

        tarefa = (
            "TAREFA — TESOUROS:\n"
            "1) Abertura (~1 min): saudação calorosa + tema '" + ctx.tema_semana + "' + expectativa. Não cite Joias/Leitura.\n"
            "2) Desenvolvimento (~7 min): apresente o TÍTULO, depois cada SUB-TÓPICO na ordem com (texto bíblico; material) exatamente como estão; explique em linguagem simples e faça aplicação prática breve.\n"
            "3) Conclusão (~2 min): faça a PERGUNTA PERGUNTE-SE, recapitule, encoraje e convide ao estudo pessoal.\n"
            "Saída: texto corrido, natural, pronto para FALAR (sem markdown, sem rótulos como 'Ponto:'). Termine com PERGUNTE-SE + convite a estudo."
        )

        blocos = {
            "tipo": self.part_name,
            "titulo_parte": ctx.titulo_parte or (discurso.get("titulo_completo","") if discurso else ""),
            "tempo": f"{ctx.duracao_alvo_min or 10} min" + (" (conforme apostila)" if ctx.duracao_alvo_min else ""),
            "pontos": pontos_block,
            "textos_biblicos": textos_block,
            "referencias": referencias_block,
            "imagens": imagens_block,
            "videos": videos_block,
            "perguntas": perguntas_block,
            "instrucoes": instrucoes_block,
            "regras": regras,
            "tarefa": tarefa,
        }
        return _build_envelope(ctx, ctx.parte_numero or "1", blocos)


class JoiasTemplate:
    """JOIAS ESPIRITUAIS - P1 da apostila + P2 fixa com 5 joias da leitura semanal, sem repetir Tesouros"""

    part_name = "Joias Espirituais"
    part_number = "1b"

    PERGUNTA_2_FIXA = "Que joias espirituais você encontrou na leitura da Bíblia desta semana?"

    def build_prompt(self, ctx):
        pontos = _agrupar_pontos(ctx.pontos_completos)

        pergunta1 = None
        for ponto in pontos:
            titulo = ponto.get("titulo_completo", "").lower()
            corpo_text = str(ponto.get("corpo", "")).lower()
            if "?" in titulo or "?" in corpo_text:
                pergunta1 = ponto
                break

        # Formato final pedido pelo usuário: cabeçalho + P1 + P2 com 5 opções de ~30s
        p1_pergunta_txt = (pergunta1.get("titulo_completo", "") if pergunta1 else "Pergunta conforme a programação desta semana")

        # Blocos para envelope
        if pergunta1:
            p1_lines = [f"[PONTOS DA APOSTILA]\n  Pergunta 1 (EXATA, NÃO MODIFICAR): {pergunta1.get('titulo_completo','')}"]
            for c in pergunta1.get("corpo", []):
                p1_lines.append(f"    {c}")
            pontos_block = "\n".join(p1_lines)
        else:
            pontos_block = _format_pontos_apostila(pontos)

        textos_block = _format_textos_biblicos(pontos, ctx.leitura_biblica)
        referencias_block = _format_referencias_envelope(pontos)
        if ctx.referencias_resolvidas:
            resolvido_txt = _format_referencias_resolvidas(list(ctx.referencias_resolvidas)[:5], max_items=5)
            if resolvido_txt:
                referencias_block = (referencias_block + "\n\n" + resolvido_txt) if referencias_block else resolvido_txt
        imagens_block = _format_imagens_envelope(ctx, pontos)
        videos_block = _format_videos_envelope(ctx)
        leitura_block = _format_leitura_restrita_block(ctx)
        tesouros_block = _format_tesouros_detalhes_block(ctx)
        # Perguntas: P1 exata + P2 fixa
        perguntas_lines = ["[PERGUNTAS]"]
        perguntas_lines.append(f"  P1 (DINÂMICA — exatamente da programação): {p1_pergunta_txt}")
        perguntas_lines.append(f"  P2 (FIXA — sempre igual): '{self.PERGUNTA_2_FIXA}' (aberta: pesquise pelo menos 5 joias diferentes dentro da leitura)")
        perguntas_block = "\n".join(perguntas_lines)
        instrucoes_block = _format_instrucoes_apostila(ctx)
        if leitura_block:
            instrucoes_block = (instrucoes_block + "\n\n" + leitura_block) if instrucoes_block else "[INSTRUÇÕES DA APOSTILA]\n" + leitura_block
        if tesouros_block:
            instrucoes_block = (instrucoes_block + "\n\n" + tesouros_block) if instrucoes_block else "[INSTRUÇÕES DA APOSTILA]\n" + tesouros_block

        regras = (
            REGRAS_FUNDAMENTAIS
            + "\n\nREGRAS EXTRAS — JOIAS ESPIRITUAIS:\n"
            + "- P1: use EXATAMENTE a pergunta da programação; não invente nem generalize. Identifique texto bíblico + publicação indicada; pesquise WOL/JW.ORG quando necessário; resposta fiel e simples.\n"
            + f"- P2 é SEMPRE: '{self.PERGUNTA_2_FIXA}'. Pesquise pelo menos 5 joias REALMENTE DIFERENTES dentro da leitura da semana (não forçar categorias; a passagem determina a joia).\n"
            + "- LEITURA RESTRITA: só versículos da leitura designada (bloco acima). Nenhum capítulo fora dela.\n"
            + "- NÃO REPETIÇÃO DE IDEIA: analise internamente o bloco de Tesouros acima. EVITE a MESMA IDEIA (não apenas a mesma referência; versículo repetido só com descoberta realmente nova).\n"
            + "- CADA JOIA com 3 elementos internos (texto mostra → joia → aplicação). Aplicação só se for consequência natural do texto ou da publicação; se não houver, prefira boa explicação a aplicação artificial.\n"
            + "- COMENTÁRIO ~30s (40–75 palavras), uma ideia principal, linguagem simples e natural, variedade (referências, fraseado, aplicações diferentes). Se genérico demais (serviria para qualquer versículo), descarte.\n"
            + "- TOM ESPONTÂNEO — ESSENCIAL (como fala real na reunião, NÃO como IA):\n"
            + "  • Cada comentário deve soar como uma pessoa real compartilhando de coração, não como redação de IA. Fale de forma natural, leve, pessoal.\n"
            + "  • Varie MUITO as aberturas. NUNCA comece as 5 opções do mesmo jeito. Alterne: 'Me chamou atenção...', 'Eu gostei de ver...', 'O que me tocou foi...', 'Achei interessante que...', 'Pensei em como...', 'Me ajudou ver que...'.\n"
            + "  • EVITE clichês de IA: 'Gostaria de comentar sobre...', 'Esse texto nos ensina que devemos...', 'Podemos aprender que...', 'Este versículo destaca a importância de...'. Soam artificiais.\n"
            + "  • Use 2 a 3 frases curtas, diretas, com emoção simples. Ex: 'Me chamou atenção em Jeremias 35:5 como os recabitas obedeceram sem questionar. Mesmo sendo difícil, eles foram leais. Isso me fez pensar em como posso ser mais obediente mesmo quando não entendo tudo.'\n"
            + "  • Fale em primeira pessoa quando natural ('me ajudou', 'me fez pensar'), não sempre de forma impessoal.\n"
            + "  • Nada de linguagem rebuscada, acadêmica ou frases longas. Priorize simplicidade e coração, não sofisticação.\n"
            + "- FIDELIDADE À FONTE: só cite publicação que trate do versículo; não atribuir conclusão que ela não dá.\n"
            + "- Prioridades: QUALIDADE > QUANTIDADE; FIDELIDADE > APLICAÇÃO; NOVA DESCOBERTA > REPETIÇÃO; SIMPLICIDADE > SOFISTICAÇÃO; ESPONTANEIDADE > FORMALIDADE.\n"
            + "- Fluxo interno: LEITURA → ANALISAR → PESQUISAR WOL → JOIAS → ANALISAR TESOUROS → ELIMINAR REPETIÇÕES → 5 JOIAS → FONTES → LIÇÃO → APLICAÇÃO → ~30s ESPONTÂNEO → VALIDAÇÃO FINAL."
        )

        tarefa = (
            "TAREFA — JOIAS:\n"
            f"P1: pergunta exata da programação ('{p1_pergunta_txt}') + comentário ~30s ESPONTÂNEO + fonte.\n"
            f"P2 ('{self.PERGUNTA_2_FIXA}'): 5 opções no formato '#### Opção N — [Referência]' + comentário ~30s ESPONTÂNEO + fonte cada; cada comentário com abertura DIFERENTE e tom pessoal/natural; saída organizada como:\n"
            "## 2. JOIAS ESPIRITUAIS / ### Pergunta 1 / [PERGUNTA EXATA] / Comentário / Fonte / ### Pergunta 2 / pergunta fixa / Opção 1..5.\n"
            "Saída: comentários prontos para FALAR na reunião — como se a pessoa tivesse acabado de descobrir a joia e estivesse compartilhando com naturalidade (sem markdown dentro dos comentários, sem 'Em conclusão' ou 'Portanto'). Termine com validação interna (perguntas corretas? leitura correta? 5 diferentes e espontâneas? sem repetição de Tesouros? fontes confirmadas? ~30s cada?)."
        )

        blocos = {
            "tipo": f"{self.part_name} — Perguntas e Respostas",
            "titulo_parte": ctx.titulo_parte or (pergunta1.get("titulo_completo","") if pergunta1 else ""),
            "tempo": f"{ctx.duracao_alvo_min or 10} min",
            "pontos": pontos_block,
            "textos_biblicos": textos_block,
            "referencias": referencias_block,
            "imagens": imagens_block,
            "videos": videos_block,
            "perguntas": perguntas_block,
            "instrucoes": instrucoes_block,
            "regras": regras,
            "tarefa": tarefa,
        }
        return _build_envelope(ctx, ctx.parte_numero or "1b", blocos)


class MinisterioTemplate:
    """FACA SEU MELHOR NO MINISTERIO - Apresentacoes/Demonstracoes variaveis"""

    part_name = "Faca Seu Melhor no Ministerio"
    part_number = "2"

    def build_prompt(self, ctx, parte_numero=None):
        pontos = _agrupar_pontos(ctx.pontos_completos)

        parte_numero = parte_numero or ctx.parte_numero or "2"
        # Isola por parte: 4,5,6 sao subpartes da mesma secao MINISTERIO
        if parte_numero in ("4", "5", "6"):
            titulos = {
                "4": ["iniciando conversa"],
                "5": ["iniciando conversa"],
                "6": ["explicando", "crenca", "crença", "discurso"],
            }
            keywords = titulos.get(parte_numero, [])
            filtrados = [p for p in pontos if any(k in p.get("titulo_completo", "").lower() for k in keywords)]
            if parte_numero == "4" and filtrados:
                pontos = [filtrados[0]]
            elif parte_numero == "5" and len(filtrados) >= 2:
                pontos = [filtrados[1]]
            elif parte_numero == "5" and filtrados:
                pontos = [filtrados[0]]
            elif parte_numero == "6" and filtrados:
                pontos = filtrados[:1]
            else:
                pontos = filtrados[:1] if filtrados else pontos[:1]

        subpartes = []
        for ponto in pontos:
            titulo = ponto.get("titulo_completo", "").lower()
            if "iniciando conversa" in titulo:
                subpartes.append(("INICIANDO CONVERSAS", ponto))
            elif "explicando" in titulo and "crenca" in titulo:
                subpartes.append(("EXPLICANDO CRENCAS", ponto))
            elif "cultivando" in titulo or "interesse" in titulo:
                subpartes.append(("CULTIVANDO O INTERESSE", ponto))
            elif "discipulo" in titulo or "fazendo disc" in titulo:
                subpartes.append(("FAZENDO DISCIPULOS", ponto))
            elif "discurso" in titulo:
                subpartes.append(("DISCURSO", ponto))
            else:
                subpartes.append(("APRESENTACAO", ponto))

        if not subpartes:
            subpartes = [("APRESENTACAO", p) for p in pontos[:1]]

        foco = ""
        if parte_numero == "4":
            foco = "FOCO: INICIANDO CONVERSAS (1a) - demonstre APENAS a 1a abordagem desta semana."
        elif parte_numero == "5":
            foco = "FOCO: INICIANDO CONVERSAS (2a) - demonstre APENAS a 2a abordagem, diferente da 1a."
        elif parte_numero == "6":
            foco = "FOCO: EXPLICANDO SUAS CRENCAS / DISCURSO - APENAS este ensino."

        # Blocos para envelope
        if subpartes:
            p_lines = ["[PONTOS DA APOSTILA]"]
            for tipo, ponto in subpartes:
                p_lines.append(f"  [{tipo}] {ponto.get('titulo_completo','')}")
                for c in ponto.get("corpo", []):
                    p_lines.append(f"    {c}")
            pontos_block = "\n".join(p_lines)
        else:
            pontos_block = _format_pontos_apostila(pontos)

        textos_block = _format_textos_biblicos(pontos, ctx.leitura_biblica)
        referencias_block = _format_referencias_envelope(pontos)
        if ctx.referencias_resolvidas:
            resolvido_txt = _format_referencias_resolvidas(list(ctx.referencias_resolvidas)[:5], max_items=5)
            if resolvido_txt:
                referencias_block = (referencias_block + "\n\n" + resolvido_txt) if referencias_block else resolvido_txt
        imagens_block = _format_imagens_envelope(ctx, pontos)
        videos_block = _format_videos_envelope(ctx)
        perguntas_block = _format_perguntas_envelope(pontos)
        instrucoes_block = _format_instrucoes_apostila(ctx)
        if foco and instrucoes_block:
            instrucoes_block += f"\n  {foco}"
        elif foco:
            instrucoes_block = f"[INSTRUÇÕES DA APOSTILA]\n  - {foco}"

        # Isola a parte pedida — não cite a outra subparte
        if parte_numero in ("4", "5", "6"):
            isolamento = "ISOLAMENTO: prepare APENAS a parte pedida. Não cite a outra subparte."
            if imagens_block:
                imagens_block += f"\n  {isolamento}"
            elif pontos_block:
                pontos_block += f"\n  {isolamento}"

        regras = (
            REGRAS_FUNDAMENTAIS
            + "\n\nREGRAS EXTRAS — MINISTÉRIO:\n"
            + "- Prepare APENAS a subparte pedida (FOCO acima); não misture 4/5/6.\n"
            + "- INICIANDO CONVERSAS: demonstrar prática curta + princípio bíblico + aplicação pessoal ('Imagine…', 'O que a Bíblia diz?', 'Como aplicar?').\n"
            + "- EXPLICANDO CRENÇAS / DISCURSO: discurso curto + texto base + ilustração prática + convite para usar a publicação indicada.\n"
            + "- Cite APENAS publicações e textos da parte pedida.\n"
            + "- Quando houver vídeo, incorpore conforme a instrução da apostila (assista → pause → pergunta); não trate como apenas ilustração.\n"
            + "- Pesquisa: não faça pesquisa ampla desnecessária; só pesquise se explicitamente autorizado."
        )

        tarefa = (
            "TAREFA — MINISTÉRIO:\n"
            "Gere demonstração/prática pronta para apresentar, no formato APENAS da parte pedida.\n"
            "Saída: texto corrido, natural, pronto para APRESENTAR/DEMONSTRAR (use 'Irmãos,', 'Vamos ver como…', 'Imagine…'). Sem markdown, sem rótulos 'Subparte:'."
        )

        blocos = {
            "tipo": f"{self.part_name} — {foco}" if foco else self.part_name,
            "titulo_parte": ctx.titulo_parte or (subpartes[0][1].get("titulo_completo","") if subpartes else ""),
            "tempo": f"{ctx.duracao_alvo_min or 4} min",
            "pontos": pontos_block,
            "textos_biblicos": textos_block,
            "referencias": referencias_block,
            "imagens": imagens_block,
            "videos": videos_block,
            "perguntas": perguntas_block,
            "instrucoes": instrucoes_block,
            "regras": regras,
            "tarefa": tarefa,
        }
        return _build_envelope(ctx, parte_numero, blocos)


class VidaCristaTemplate:
    """NOSSA VIDA CRISTA - Variavel: Q&A, video, estudo, necessidades"""

    part_name = "Nossa Vida Crista"
    part_number = "3"

    def build_prompt(self, ctx):
        pontos = _agrupar_pontos(ctx.pontos_completos)

        tem_video = any("video" in str(p.get("corpo", "")).lower() or "video" in p.get("titulo_completo", "").lower() for p in pontos)
        tem_qa = any("?" in str(p.get("corpo", "")).lower() or "?" in p.get("titulo_completo", "").lower() for p in pontos)
        tem_estudo = any("estudo" in str(p.get("corpo", "")).lower() or "estudo" in p.get("titulo_completo", "").lower() for p in pontos)
        tem_necessidades = any("necessidad" in str(p.get("corpo", "")).lower() for p in pontos)

        pontos_block = "\n".join([
            f"--- PONTO {p.get('numero','')} ---\nTITULO: {p.get('titulo_completo','')}\n"
            + ("\n".join([f"  - {ref.get('label','') if isinstance(ref, dict) else ref}" for ref in p.get('referencias',[])]) if p.get("referencias") else "")
            + ("\n  CONTEUDO:\n" + "\n".join([f"    {c}" for c in p.get("corpo",[])] ) if p.get("corpo") else "")
            for p in pontos
        ]) if pontos else "[PONTOS DA APOSTILA]\n  (sem pontos destacados nesta semana)"

        # Detecta formato para instrução adaptável
        formato_linhas = []
        if tem_video:
            formato_linhas.append("VIDEO DETECTADO: introduza com pergunta preparatória → assista → pause → pergunta de aplicação; não trate o vídeo como apenas ilustração.")
        if tem_qa:
            formato_linhas.append("PERGUNTAS E RESPOSTAS: apresente a pergunta do artigo → use material de apoio (publicação + versículos) → incentive participação ('O que você faria?').")
        if tem_estudo:
            formato_linhas.append("ESTUDO BÍBLICO CONGREGACIONAL: introdução breve → desenvolva pontos/parágrafos numerados → perguntas do parágrafo → conclusão com aplicação.")
        if tem_necessidades:
            formato_linhas.append("NECESSIDADES LOCAIS: mencione brevemente (só se no artigo) e conecte com o tema da semana.")
        formato_block = "\n".join(formato_linhas) if formato_linhas else "Formato: siga a ordem dos pontos do artigo."

        textos_block = _format_textos_biblicos(pontos, ctx.leitura_biblica)
        referencias_block = _format_referencias_envelope(pontos)
        if ctx.referencias_resolvidas:
            resolvido_txt = _format_referencias_resolvidas(list(ctx.referencias_resolvidas)[:5], max_items=5)
            if resolvido_txt:
                referencias_block = (referencias_block + "\n\n" + resolvido_txt) if referencias_block else resolvido_txt
        imagens_block = _format_imagens_envelope(ctx, pontos)
        videos_block = _format_videos_envelope(ctx)
        perguntas_block = _format_perguntas_envelope(pontos)
        instrucoes_block = _format_instrucoes_apostila(ctx)
        if formato_block:
            instrucoes_block = (instrucoes_block + "\n  " + formato_block) if instrucoes_block else f"[INSTRUÇÕES DA APOSTILA]\n  - {formato_block}"

        regras = (
            REGRAS_FUNDAMENTAIS
            + "\n\nREGRAS EXTRAS — NOSSA VIDA CRISTÃ:\n"
            + "- Parte adaptável: identifique no artigo se há vídeo, Q&A, estudo ou necessidades (detectado acima) e siga o formato correspondente.\n"
            + "- Vídeo: incorpore na estrutura (não apenas ilustração); quando houver imagem associada, ela faz parte da lógica da apresentação quando a apostila indicar que deve ser considerada (identifique o que representa, relacione ao ponto, reforce a explicação, sem inventar).\n"
            + "- Explique os textos bíblicos necessários para desenvolver os pontos; não transforme em comentário geral de todos os versículos.\n"
            + "- Pesquisa: só quando explicitamente autorizada; prefira o material da parte."
        )

        tarefa = (
            "TAREFA — NOSSA VIDA CRISTÃ:\n"
            "Abertura breve + desenvolvimento na ordem dos pontos + conclusão com recapitulação + encorajamento + convite.\n"
            "Saída: texto corrido, natural, pronto para CONDUZIR a parte (use 'Irmãos,', 'Vamos considerar,'). Sem markdown, sem rótulos 'Introdução:/Pergunta:'."
        )

        blocos = {
            "tipo": self.part_name,
            "titulo_parte": ctx.titulo_parte or (pontos[0].get("titulo_completo","") if pontos else ""),
            "tempo": f"{ctx.duracao_alvo_min or 15} min",
            "pontos": pontos_block,
            "textos_biblicos": textos_block,
            "referencias": referencias_block,
            "imagens": imagens_block,
            "videos": videos_block,
            "perguntas": perguntas_block,
            "instrucoes": instrucoes_block,
            "regras": regras,
            "tarefa": tarefa,
        }
        return _build_envelope(ctx, ctx.parte_numero or "3", blocos)


class PresidencyTemplate:
    """PRESIDENCIA - Comentarios iniciais (1 min) + finais (3 min)"""

    part_name = "Presidencia"
    part_number = "0"

    def build_prompt(self, ctx):
        cantico_txt = ctx.canticos[0] if ctx.canticos else "cântico inicial (conectar ao tema)"

        pontos = _agrupar_pontos(ctx.pontos_completos)
        pontos_block = _format_pontos_apostila(pontos) if pontos else "[PONTOS DA APOSTILA]\n  Comentários iniciais + finais (fixos, sem pontos numerados)."
        textos_block = _format_textos_biblicos(pontos, ctx.leitura_biblica)
        referencias_block = _format_referencias_envelope(pontos)
        imagens_block = _format_imagens_envelope(ctx, pontos)
        videos_block = _format_videos_envelope(ctx)
        perguntas_lines = [
            "[PERGUNTAS]",
            "  1. 'O que a assistência tirou de proveito do que aprendemos hoje?' [PAUSA]",
            "  2. 'Algo sobre Jeová que tocou o coração de vocês?' [PAUSA]",
            "  3. 'O que gostariam de colocar em prática durante a semana?' [PAUSA]",
            "  4. 'Algum comentário ou ponto que chamou especial atenção?' [PAUSA]",
        ]
        perguntas_block = "\n".join(perguntas_lines)
        instrucoes_block = _format_instrucoes_apostila(ctx)
        abertas = f"Cântico inicial: {cantico_txt} — conecte-o ao tema."
        instrucoes_block = (instrucoes_block + f"\n  - {abertas}") if instrucoes_block else f"[INSTRUÇÕES DA APOSTILA]\n  - {abertas}"
        # Próxima semana: criar expectativa a partir do tema da próxima reunião
        prox_tema = getattr(ctx, "proxima_semana_tema", "") or ""
        prox_titulo = getattr(ctx, "proxima_semana_titulo", "") or ""
        prox_leitura = getattr(ctx, "proxima_semana_leitura", "") or ""
        prox_block = ""
        if prox_tema:
            prox_block = (
                "[PRÓXIMA SEMANA — use nos comentários finais para criar expectativa]\n"
                f"  Título: {prox_titulo}\n"
                f"  Tema: {prox_tema}\n"
                + (f"  Leitura: {prox_leitura}\n" if prox_leitura else "")
                + "  Objetivo: destaque o tema da próxima reunião e diga o que vamos poder aprender — crie expectativa sem desenvolver o conteúdo."
            )

        regras = (
            REGRAS_FUNDAMENTAIS
            + "\n\nREGRAS EXTRAS — PRESIDÊNCIA:\n"
            + "- Estrutura fixa: COMENTÁRIOS INICIAIS (~1 min) + COMENTÁRIOS FINAIS (~3 min).\n"
            + "- Iniciais: boas-vindas + tema + expectativa + cântico conectado + lembrete prático.\n"
            + "- Finais: 4 perguntas COM PAUSA + destaque/Criar expectativa para a PRÓXIMA REUNIÃO usando o tema da próxima semana (abaixo) + ANÚNCIOS (deixar 'ANÚNCIOS' em branco) + encorajamento ao tema + convite à oração.\n"
            + "  Nos comentários finais, após as 4 perguntas, destaque o tema da próxima semana e diga brevemente o que vamos poder aprender — objetivo: criar expectativa.\n"
            + "- Não repita frases, cânticos ou pausas."
        )

        # Tarefa com expectativa para a próxima semana
        expectativa = ""
        if prox_tema:
            expectativa = f" Depois das perguntas, crie expectativa para a próxima semana: use o tema '{prox_tema}' ({prox_titulo}) para destacar o que vamos poder aprender na próxima reunião. "
        tarefa = (
            "TAREFA — PRESIDÊNCIA:\n"
            f"Iniciais: boas-vindas, tema '{ctx.tema_semana}' ({ctx.semana_titulo}) com expectativa, {abertas} "
            f"Finais: 4 perguntas com [PAUSA]{expectativa}+ ANÚNCIOS em branco, encorajamento ao tema + convite à oração.\n"
            "Saída: texto corrido, pronto para LER (use 'Boa noite, irmãos,', 'Sejam bem-vindos,'). Sem markdown, sem rótulos 'Iniciais:/Finais:'."
        )

        blocos = {
            "tipo": f"{self.part_name} — Comentários iniciais + finais",
            "titulo_parte": ctx.titulo_parte or "Comentários iniciais + finais",
            "tempo": "4 min (1 min iniciais + 3 min finais)",
            "pontos": pontos_block,
            "textos_biblicos": textos_block,
            "referencias": referencias_block,
            "imagens": imagens_block,
            "videos": videos_block,
            "perguntas": perguntas_block,
            "instrucoes": instrucoes_block + (f"\n\n{prox_block}" if prox_block else ""),
            "regras": regras,
            "tarefa": tarefa,
        }
        return _build_envelope(ctx, ctx.parte_numero or "0", blocos)


class PromptFactory:
    _templates = {
        "0": ("Presidencia", PresidencyTemplate()),
        "1": ("Tesouros da Palavra de Deus", TesourosTemplate()),
        "1b": ("Joias Espirituais", JoiasTemplate()),
        "2": ("Faca Seu Melhor no Ministerio", MinisterioTemplate()),
        "3": ("Nossa Vida Crista", VidaCristaTemplate()),
        "4": ("Iniciando conversas (1a)", MinisterioTemplate()),
        "5": ("Iniciando conversas (2a)", MinisterioTemplate()),
        "6": ("Explicando suas crencas / Discurso", MinisterioTemplate()),
    }

    @classmethod
    def get_template(cls, part_number):
        return cls._templates.get(part_number, (None, MinisterioTemplate()))[1]

    @classmethod
    def get_part_name(cls, part_number):
        return cls._templates.get(part_number, ("", None))[0]

    @classmethod
    def build_prompt(cls, part_number, ctx):
        template = cls.get_template(part_number)
        try:
            return template.build_prompt(ctx, part_number)
        except TypeError:
            return template.build_prompt(ctx)


def build_prompt_for_part(part_number, ctx):
    """Funcao principal para gerar prompt especifico da parte"""
    return PromptFactory.build_prompt(part_number, ctx)
