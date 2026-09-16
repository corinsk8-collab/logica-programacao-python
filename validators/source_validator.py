import re
from typing import Any

class SourceValidator:
    """
    Verifica se as citações bíblicas e de publicações no discurso estão dentro do contexto fornecido.
    Apenas emite avisos se encontrar algo não listado — não bloqueia geração.
    """
    # Regex para livro bíblico + capítulo:versículo com acentos pt-BR
    BIBLICAS_RE = re.compile(r"\b[A-ZÁÃÂÉÊÍÓÔÕÇ ]+\s+\d+:\d+\b", re.IGNORECASE)
    # Publicações: wXX.XX pdp, g, lff, th, wp, etc.
    PUB_RE = re.compile(r"\b(?:w|g|lff|th|wp|wp\d+|g\d+|lff\d+)\s*\d*(?:\.\d+)?\s*(?:pá?g\.|p\.|par\.)?\s*\d*\b", re.IGNORECASE)

    @classmethod
    def validate(cls, discurso: str, ctx: Any) -> dict:
        if not discurso:
            return {"ok": True, "avisos": [], "refs_fora": [], "citacoes_fora": []}

        # Coleta referências permitidas do contexto
        permitidas_labels = set()
        for ponto in ctx.pontos_completos if hasattr(ctx, "pontos_completos") else []:
            if isinstance(ponto, dict):
                for ref in ponto.get("references", []):
                    if isinstance(ref, dict):
                        url = ref.get("url", "")
                        label = ref.get("label", "")
                        if label:
                            permitidas_labels.add(label.upper())
                            permitidas_labels.add(label.lower())
                        if url:
                            permitidas_labels.add(url.lower())
                    else:
                        ref_str = str(ref)
                        permitidas_labels.add(ref_str.upper())
                        permitidas_labels.add(ref_str.lower())

        # Também usar referencias_resolvidas
        if hasattr(ctx, "referencias_resolvidas"):
            for ref in ctx.referencias_resolvidas or []:
                url = ref.get("url", "")
                if url:
                    permitidas_labels.add(url.lower())
                # Alguns resolveds têm ref_label específico
                ref_label = ref.get("ref_label", "")
                if ref_label:
                    permitidas_labels.add(ref_label.lower())

        # Extrair citações do discurso
        refs_encontradas = []
        for m in cls.BIBLICAS_RE.finditer(discurso):
            refs_encontradas.append(m.group().strip())

        # Deduplica citações encontradas
        refs_unicas = list(set(refs_encontradas))

        # Indica se cada citação encontrada pertence ao contexto (heurística simples)
        citacoes_fora = []
        for c in refs_unicas:
            c_lower = c.lower()
            encontrado = any(c_lower in p or p in c_lower for p in permitidas_labels)
            if not encontrado:
                citacoes_fora.append(c)

        # Anti-contaminação entre partes: só vale para Tesouros (1) / Joias (1b)
        contaminacao = []
        parte_num = str(getattr(ctx, "parte_numero", "") or "")
        if parte_num in ("1", "1b"):
            discurso_lower = discurso.lower()
            titulos_ctx = " ".join(
                str(p.get("text", "")).lower() for p in (ctx.pontos_completos if hasattr(ctx, "pontos_completos") else [])
            )
            if parte_num == "1":
                # Tesouros não pode citar Joias/Leitura que não estão no contexto
                for termo in ["joias espirituais", "leitura da bíblia", "leitura da biblia", "th lição", "th licao"]:
                    if termo in discurso_lower and termo not in titulos_ctx:
                        contaminacao.append(f"Parte 1 com vestígio de '{termo}'")
            elif parte_num == "1b":
                for termo in ["leitura da bíblia", "leitura da biblia"]:
                    if termo in discurso_lower and termo not in titulos_ctx:
                        contaminacao.append(f"Parte 1b com vestígio de '{termo}'")

        refs_fora = []
        avisos = []
        if citacoes_fora:
            avisos.append(f"Texto(s) bíblico(s) fora do contexto: {', '.join(citacoes_fora[:6])}")
        if contaminacao:
            avisos.extend(contaminacao)

        ok = len(citacoes_fora) == 0 and len(contaminacao) == 0
        return {
            "ok": ok,
            "avisos": avisos,
            "refs_fora": refs_fora,
            "citacoes_fora": citacoes_fora,
            "contaminacao": contaminacao,
        }
