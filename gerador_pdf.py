import json
import os
import sys
import platform
import logging
from pathlib import Path
from fpdf import FPDF

logger = logging.getLogger(__name__)

class PDFGenerator:
    def __init__(self):
        self.pdf = FPDF()
        self.using_unicode_font = False
        self._setup_unicode_font()
        self.pdf.add_page()
        self.pdf.set_font("DejaVu", size=14)

    def _setup_unicode_font(self):
        """Configura fonte Unicode (DejaVu ou Arial do sistema)"""
        candidates = []
        if platform.system() == "Windows":
            win_fonts = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
            candidates.extend([
                (win_fonts / "arial.ttf", win_fonts / "arialbd.ttf"),
                (win_fonts / "arialuni.ttf", win_fonts / "arialuni.ttf"),
                (win_fonts / "calibri.ttf", win_fonts / "calibrib.ttf"),
            ])
        else:
            linux_fonts = Path("/usr/share/fonts/truetype")
            candidates.extend([
                (linux_fonts / "dejavu" / "DejaVuSans.ttf", linux_fonts / "dejavu" / "DejaVuSans-Bold.ttf"),
                (linux_fonts / "liberation" / "LiberationSans-Regular.ttf", linux_fonts / "liberation" / "LiberationSans-Bold.ttf"),
            ])

        for font_path, bold_path in candidates:
            if font_path.exists():
                try:
                    self.pdf.add_font("DejaVu", "", str(font_path))
                    if bold_path.exists():
                        self.pdf.add_font("DejaVu", "B", str(bold_path))
                    else:
                        self.pdf.add_font("DejaVu", "B", str(font_path))
                    self.using_unicode_font = True
                    return
                except Exception as e:
                    logger.debug(f"Falha ao carregar fonte {font_path}: {e}")
                    continue

        # Fallback para fonte padrão helvetica (se nenhuma TTF estiver disponível)
        try:
            self.pdf.add_font("DejaVu", "", "helvetica")
            self.pdf.add_font("DejaVu", "B", "helvetica")
        except Exception:
            pass
        self.using_unicode_font = False

    def _sanitize(self, text: str) -> str:
        """Substitui caracteres tipográficos especiais preservando acentos PT-BR"""
        if not text:
            return ""

        replacements = {
            "\u2010": "-",   # hyphen
            "\u2011": "-",   # non-breaking hyphen (causava Missing glyph)
            "\u2012": "-",   # figure dash
            "\u2013": "-",   # en-dash
            "\u2014": "-",   # em-dash
            "\u2015": "-",   # horizontal bar
            "\u201c": '"',   # left double quote
            "\u201d": '"',   # right double quote
            "\u201e": '"',   # double low-9 quote
            "\u201f": '"',   # double high-reversed-9 quote
            "\u2018": "'",   # left single quote
            "\u2019": "'",   # right single quote
            "\u201a": "'",   # single low-9 quote
            "\u2026": "...", # ellipsis
            "\u00a0": " ",   # non-breaking space
            "\u2022": "-",   # bullet
            "\u00b7": "-",   # middle dot
            "\u00b0": "o",   # degree sign
        }
        for old, new in replacements.items():
            text = text.replace(old, new)

        # Se não estiver usando fonte TTF Unicode, normaliza para latin-1 seguro
        if not self.using_unicode_font:
            try:
                text.encode('latin-1')
            except UnicodeEncodeError:
                import unicodedata
                text = unicodedata.normalize('NFKD', text).encode('ASCII', 'ignore').decode('utf-8')

        return text

    def gerar(self, dados, titulo_semana, tema, parte_selecionada):
        """Gera o PDF formatado (compatibilidade - salva na raiz)"""
        return self.gerar_com_caminho(dados, titulo_semana, tema, parte_selecionada, None)

    def gerar_com_caminho(self, dados, titulo_semana, tema, parte_selecionada, output_path: str = None):
        """Gera o PDF formatado em caminho específico"""
        self.pdf = FPDF()
        self._setup_unicode_font()
        self.pdf.add_page()
        self.pdf.set_font("DejaVu", size=14)

        titulo_semana = self._sanitize(titulo_semana)
        tema = self._sanitize(tema)
        parte_selecionada = self._sanitize(parte_selecionada)

        # Título da reunião
        self.pdf.cell(0, 10, f"Reunião: {titulo_semana}", new_x="LMARGIN", new_y="NEXT", align="C")
        self.pdf.cell(0, 10, f"Tema: {tema}", new_x="LMARGIN", new_y="NEXT", align="C")
        self.pdf.ln(5)

        # Parte selecionada
        self.pdf.cell(0, 10, f"Parte Preparada: {parte_selecionada}", new_x="LMARGIN", new_y="NEXT", align="C")
        self.pdf.ln(5)

        # Conteúdo do JSON
        if isinstance(dados, str):
            dados = json.loads(dados)

        sections = dados.get("sections", [])
        for section in sections:
            self.pdf.set_font("DejaVu", "B", 14)
            self.pdf.cell(0, 10, self._sanitize(section.get("section_title", "")), new_x="LMARGIN", new_y="NEXT")
            self.pdf.ln(2)

            items = section.get("items", [])
            for item in items:
                texto = self._sanitize(item.get("text", ""))
                if texto:
                    self.pdf.set_font("DejaVu", size=12)
                    self.pdf.multi_cell(0, 7, texto)
                    self.pdf.ln(2)

        # Salvar arquivo
        if output_path is None:
            safe_title = "".join(c if c.isalnum() else "_" for c in titulo_semana)
            output_path = f"preparacao_{safe_title}.pdf"

        self.pdf.output(output_path)
        return output_path
