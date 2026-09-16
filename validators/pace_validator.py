import re

class PaceValidator:
    """
    Verifica ritmo de leitura estimado (~130–150 palavras/min) para duração alvo.
    """

    MIN_PPM = 130
    MAX_PPM = 150

    @classmethod
    def validate(cls, discurso: str, duracao_alvo_min: int | None) -> dict:
        if not discurso or not duracao_alvo_min:
            return {"ok": True, "avisos": [], "palavras": 0, "ppm": 0, "dentro_do_tempo": True}

        palavras = len(re.findall(r"[A-Za-zÀ-ÿ']+", discurso))
        ppm = round(palavras / duracao_alvo_min, 1) if duracao_alvo_min else 0

        avisos = []
        dentro = cls.MIN_PPM <= ppm <= cls.MAX_PPM
        if ppm < cls.MIN_PPM:
            avisos.append(f"Muito curto: ~{palavras} palavras em {duracao_alvo_min} min ({ppm} ppm < {cls.MIN_PPM}) — considera expansão.")
        elif ppm > cls.MAX_PPM:
            avisos.append(f"Muito longo: ~{palavras} palavras em {duracao_alvo_min} min ({ppm} ppm > {cls.MAX_PPM}) — considera concisão.")

        return {
            "ok": dentro,
            "avisos": avisos,
            "palavras": palavras,
            "ppm": ppm,
            "dentro_do_tempo": dentro,
            "duracao_alvo_min": duracao_alvo_min,
        }
