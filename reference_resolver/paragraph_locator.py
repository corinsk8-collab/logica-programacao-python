import re
from bs4 import BeautifulSoup


class ParagraphLocator:
    # Padrões para detectar referência a parágrafo específico
    PAR_NUM_PATTERN = re.compile(r"par[áa]grafo\s*(\d+)|par\.\s*(\d+)|\b§\s*(\d+)", re.IGNORECASE)
    PAGE_PATTERN = re.compile(r"p[áa]g\.\s*(\d+)", re.IGNORECASE)

    @staticmethod
    def extract_popup_text(html_content: str) -> str:
        """
        Localiza e extrai apenas o texto relevante do DOM retornado do WOL.
        """
        soup = BeautifulSoup(html_content, "html.parser")

        # Procura o contêiner do parágrafo/artigo
        content_div = (
            soup.find("div", class_=re.compile(r"groupScrp|extract|pub-"))
            or soup.find("article")
            or soup.find("main")
        )

        if content_div:
            # Remove cabeçalhos, rodapés e navegações internas
            for unneeded in content_div.find_all(["header", "footer", "nav"]):
                unneeded.decompose()

            return content_div.get_text(separator=" ", strip=True)

        return None

    @staticmethod
    def extract_paragraph(html_content: str, ref_label: str = None) -> str:
        """
        Tenta extrair parágrafo específico quando ref_label contém 'par. X' ou 'pág. Y'.
        Fallback para extract_popup_text se não encontrar.
        """
        if not ref_label:
            return ParagraphLocator.extract_popup_text(html_content)

        # Detecta número do parágrafo na label
        par_match = ParagraphLocator.PAR_NUM_PATTERN.search(ref_label)
        if not par_match:
            return ParagraphLocator.extract_popup_text(html_content)

        # Extrai número do parágrafo (primeiro grupo não-None)
        par_num = next((g for g in par_match.groups() if g), None)
        if not par_num:
            return ParagraphLocator.extract_popup_text(html_content)

        soup = BeautifulSoup(html_content, "html.parser")

        # Estratégia 1: busca por data-pid ou id contendo o número
        for attr in ["data-pid", "id", "data-par"]:
            elem = soup.find(attrs={attr: re.compile(rf"\b{par_num}\b")})
            if elem:
                text = elem.get_text(" ", strip=True)
                if len(text) > 30:
                    return text
                # Se for container, pega o p dentro
                p = elem.find("p")
                if p:
                    text = p.get_text(" ", strip=True)
                    if len(text) > 30:
                        return text

        # Estratégia 2: busca por <p> cujo texto contenha "par. N" ou número no início
        for p in soup.find_all("p"):
            text = p.get_text(" ", strip=True)
            # Procura marcador de parágrafo no texto
            if re.search(rf"\b{par_num}\b", text) and len(text) > 30:
                # Verifica se há contexto de parágrafo (ex: número no início ou marcador)
                if re.match(rf"^\s*{par_num}[\.\)]\s+", text) or f"par. {par_num}" in text.lower() or f"parágrafo {par_num}" in text.lower():
                    return text

        # Estratégia 3: busca por cabeçalhos/strong com número do parágrafo
        for elem in soup.find_all(["h2", "h3", "h4", "strong"]):
            text = elem.get_text(" ", strip=True)
            if par_num in text and len(text) < 200:
                # Pega o parágrafo seguinte
                next_p = elem.find_next("p")
                if next_p:
                    text = next_p.get_text(" ", strip=True)
                    if len(text) > 30:
                        return text

        # Fallback: popup genérico
        return ParagraphLocator.extract_popup_text(html_content)
