import logging
from bs4 import BeautifulSoup
import re

logger = logging.getLogger(__name__)


class ArticleParser:
    BASE_URL = "https://wol.jw.org"

    DISCARD_TERMS = [
        "PORTUGUÊS (BRASIL)", "COMPARTILHAR", "PREFERÊNCIAS", "COPYRIGHT",
        "TERMOS DE USO", "POLÍTICA DE PRIVACIDADE", "CONFIGURAÇÕES DE PRIVACIDADE",
        "JW.ORG", "LOGIN", "SAIR", "PUBLICAÇÕES EM PORTUGUÊS"
    ]

    BIBLICAL_REF_PATTERN = re.compile(
        r"^(?:" + "|".join([
            "GÊNESIS", "ÊXODO", "LEVÍTICO", "NÚMEROS", "DEUTERONÔMIO", "JOSUÉ",
            "JUIZES", "RUTE", "1° SAMUEL", "2° SAMUEL", "1° REIS", "2° REIS",
            "1° CRÔNICAS", "2° CRÔNICAS", "ESDRAS", "NEEMIAS", "ESTER", "JÓ",
            "SALMOS", "PROVÉRBIOS", "ECLESIASTES", "CÂNTICOS", "ISAÍAS", "JEREMIAS",
            "LAMENTAÇÕES", "EZEQUIEL", "DANIEL", "OSEIAS", "JOEL", "AMOS",
            "OBADIAS", "JONAS", "MIQUEIAS", "NAUM", "HABACUQUE", "SOFONIAS",
            "AGEU", "ZACARIAS", "MALAQUIAS", "MATEUS", "MARCOS", "LUCAS", "ATOS",
            "ROMANOS", "GÁLATAS", "EFÉSIOS", "FILIPENSES", "COLOSSENSES", "HEBREUS",
            "TIAGO", "1° PEDRO", "2° PEDRO", "1° JOÃO", "2° JOÃO", "3° JOÃO", "JUDAS",
            "APOCALIPSE"
        ]) + r")\s+\d+(?::\d+)?", re.IGNORECASE
    )

    POINT_TITLE_PATTERN = re.compile(r"^(\d+)\s*[.\-–—)]\s*(.+)$")
    DURATION_ONLY_PATTERN = re.compile(r"^\(\s*(\d+)\s*min\s*\)\s*$")
    DURATION_START_PATTERN = re.compile(r"^\(\s*(\d+)\s*min\s*\)\s+(.+)$")
    DURATION_END_PATTERN = re.compile(r"^(.+?)\s*\(\s*(\d+)\s*min\s*\)\s*$")

    # Padrões para extrair semana_meta
    CANTICO_PATTERN = re.compile(r"C[âa]ntico\s*(\d+)", re.IGNORECASE)
    VIDEO_PATTERN = re.compile(r"v[íi]deo", re.IGNORECASE)

    @classmethod
    def _extract_semana_meta(cls, article) -> dict:
        """Extrai metadados da semana: cânticos, imagens, vídeos, leitura bíblica."""
        # Cânticos — busca por "Cântico N"
        canticos = []
        for elem in article.find_all(string=cls.CANTICO_PATTERN):
            match = cls.CANTICO_PATTERN.search(elem)
            if match:
                num = match.group(1)
                texto_completo = elem.strip() if isinstance(elem, str) else elem.get_text(" ", strip=True)
                # Evita duplicatas
                entry = f"Cântico {num}"
                # Tenta capturar título do cântico se estiver próximo
                parent_text = elem.parent.get_text(" ", strip=True) if hasattr(elem, 'parent') and elem.parent else texto_completo
                if len(parent_text) > len(entry) and len(parent_text) < 120:
                    entry = parent_text
                if entry not in canticos:
                    canticos.append(entry)

        # Fallback: busca em todos os textos
        if not canticos:
            for p in article.find_all(["p", "li", "div", "span"]):
                txt = p.get_text(" ", strip=True)
                if cls.CANTICO_PATTERN.search(txt) and len(txt) < 150:
                    if txt not in canticos:
                        canticos.append(txt)

        # Imagens — figures e imgs
        imagens = []
        for fig in article.find_all("figure"):
            img = fig.find("img")
            caption = fig.find("figcaption")
            alt = img.get("alt", "") if img else ""
            legenda = caption.get_text(" ", strip=True) if caption else alt
            src = img.get("src", "") if img else ""
            if legenda or src:
                imagens.append({"legenda": legenda, "alt": alt, "src": src})

        for img in article.find_all("img"):
            # Evita duplicar já capturadas via figure
            if img.find_parent("figure"):
                continue
            alt = img.get("alt", "")
            src = img.get("src", "")
            if alt and len(alt) > 5:
                imagens.append({"legenda": alt, "alt": alt, "src": src})

        # Vídeos — links e menções
        videos = []
        for a in article.find_all("a", href=True):
            href = a["href"]
            label = a.get_text(" ", strip=True)
            if "video" in href.lower() or "v-" in href or cls.VIDEO_PATTERN.search(label):
                full = cls.BASE_URL + href if href.startswith("/") else href
                videos.append({"titulo": label, "url": full})

        for p in article.find_all(["p", "li", "div"]):
            txt = p.get_text(" ", strip=True)
            if cls.VIDEO_PATTERN.search(txt) and len(txt) < 300 and len(txt) > 10:
                # Evita duplicar
                if not any(v["titulo"] == txt for v in videos):
                    videos.append({"titulo": txt, "url": ""})

        return {
            "canticos": canticos,
            "imagens": imagens,
            "videos": videos,
        }

    @classmethod
    def parse_article(cls, html_content: str, year: int, week: int, doc_id: str = "") -> dict:
        soup = BeautifulSoup(html_content, "html.parser")
        article = soup.find("article") or soup.find("main") or soup.find("body") or soup

        h1_node = article.find("h1")
        title = h1_node.get_text().strip() if h1_node else "Sem título"

        theme = ""
        if h1_node:
            h1_text = h1_node.get_text().strip()
            if cls.BIBLICAL_REF_PATTERN.match(h1_text):
                theme = h1_text
        if not theme:
            for h2 in article.find_all("h2"):
                txt = h2.get_text().strip()
                if not any(sec in txt.upper() for sec in ["TESOUROS", "FAÇA SEU MELHOR", "NOSSA VIDA CRISTÃ"]):
                    theme = txt
                    break

        # Extrai semana_meta (cânticos, imagens, vídeos) — não quebra contrato existente
        semana_meta_extra = cls._extract_semana_meta(article)

        section_names = ["TESOUROS DA PALAVRA DE DEUS", "FAÇA SEU MELHOR NO MINISTÉRIO", "NOSSA VIDA CRISTÃ"]
        sections_data = {sec: {"points": []} for sec in section_names}
        current_section = None
        current_point = None

        def clean_text(t):
            return t.replace("Sua resposta", "").strip()

        def is_discard(t):
            return any(term in t.upper() for term in cls.DISCARD_TERMS)

        def is_section_header(t):
            return any(sec in t.upper() for sec in ["TESOUROS", "FAÇA SEU MELHOR", "NOSSA VIDA CRISTÃ"])

        def get_text_content(elem):
            return clean_text(elem.get_text(" ", strip=True))

        def is_discard_elem(elem):
            return is_discard(get_text_content(elem))

        def extract_point_info(strong_elem):
            strong_text = clean_text(strong_elem.get_text())
            m = cls.POINT_TITLE_PATTERN.match(strong_text)
            if not m:
                return None
            numero = m.group(1)
            resto = m.group(2).strip()

            duracao = 0
            dur_match_start = cls.DURATION_START_PATTERN.match(resto)
            dur_match_end = cls.DURATION_END_PATTERN.match(resto)
            if dur_match_start:
                duracao = int(dur_match_start.group(1))
                resto = dur_match_start.group(2).strip()
            elif dur_match_end:
                duracao = int(dur_match_end.group(2))
                resto = dur_match_end.group(1).strip()

            titulo = re.sub(r"^\W+|\W+$", "", resto).strip()
            return numero, titulo, duracao

        def extract_refs_from_elem(elem):
            refs = []
            for a in elem.find_all("a", href=True):
                href = a['href']
                label = a.get_text(" ", strip=True)
                if label and any(k in href for k in ["/wol/bc/", "/wol/pc/", "/wol/d/"]):
                    full = cls.BASE_URL + href if href.startswith("/") else href
                    refs.append({"url": full, "label": label})
            return refs

        # Traversal por hierarquia: encontra h2 (seções), depois h3 (pontos), depois irmãos (corpo)
        # Evita find_all() achatado que causa duplicação em estruturas aninhadas

        for h2_section in article.find_all("h2", recursive=True):
            if is_discard_elem(h2_section):
                continue

            section_text = get_text_content(h2_section)
            if not section_text or not is_section_header(section_text.upper()):
                continue

            # Encontra a seção correspondente
            for sec in section_names:
                if sec in section_text.upper():
                    logger.debug(f"[ArticleParser] Seção encontrada: {sec}")

                    # Finaliza ponto anterior, se houver
                    if current_point and current_section:
                        current_point["body"] = list(dict.fromkeys(current_point["body"]))  # Dedup mantendo ordem
                        sections_data[current_section]["points"].append(current_point)

                    current_section = sec
                    current_point = None

                    # Processa todos os h3 irmãos até o próximo h2 ou fim
                    h3_elem = h2_section.find_next_sibling("h3")
                    while h3_elem:
                        # Para se encontrar próximo h2 (nova seção)
                        if h3_elem.find_previous_sibling("h2") != h2_section:
                            break

                        if is_discard_elem(h3_elem):
                            h3_elem = h3_elem.find_next_sibling("h3")
                            continue

                        # Verifica se é um ponto (h3 com <strong>)
                        if h3_elem.find("strong"):
                            strong_text = clean_text(h3_elem.find("strong").get_text())
                            if cls.POINT_TITLE_PATTERN.match(strong_text):
                                # Finaliza ponto anterior
                                if current_point:
                                    current_point["body"] = list(dict.fromkeys(current_point["body"]))  # Dedup
                                    sections_data[current_section]["points"].append(current_point)

                                # Novo ponto
                                info = extract_point_info(h3_elem.find("strong"))
                                if info:
                                    numero, titulo, duracao = info
                                    refs = extract_refs_from_elem(h3_elem)

                                    current_point = {
                                        "number": numero,
                                        "title": titulo,
                                        "duration_minutes": duracao,
                                        "references": refs,
                                        "body": []
                                    }
                                    logger.debug(f"  Ponto {numero}: '{titulo}' ({duracao} min, {len(refs)} ref)")

                                    # Processa irmãos até próximo h3 (corpo do ponto)
                                    sibling = h3_elem.find_next_sibling()
                                    while sibling:
                                        # Para se encontrar próximo h3 ou h2
                                        if sibling.name == "h3" or (sibling.name == "h2" and is_section_header(get_text_content(sibling).upper())):
                                            break

                                        if is_discard_elem(sibling):
                                            sibling = sibling.find_next_sibling()
                                            continue

                                        sibling_text = get_text_content(sibling)

                                        # Processa duração e corpo
                                        if sibling_text and sibling_text != titulo:
                                            # Duração APENAS
                                            if cls.DURATION_ONLY_PATTERN.match(sibling_text.strip()):
                                                match = cls.DURATION_ONLY_PATTERN.match(sibling_text.strip())
                                                if match and current_point["duration_minutes"] == 0:
                                                    current_point["duration_minutes"] = int(match.group(1))
                                            else:
                                                # Duração no início + corpo
                                                dur_match = cls.DURATION_START_PATTERN.match(sibling_text.strip())
                                                if dur_match:
                                                    duracao_inline = int(dur_match.group(1))
                                                    if current_point["duration_minutes"] == 0:
                                                        current_point["duration_minutes"] = duracao_inline
                                                    sibling_text = dur_match.group(2).strip()

                                                # Coleta corpo
                                                if sibling.name in ["p", "li", "div"] and sibling_text:
                                                    current_point["body"].append(sibling_text)

                                        # Referências
                                        refs = extract_refs_from_elem(sibling)
                                        if refs:
                                            current_point["references"].extend(refs)

                                        sibling = sibling.find_next_sibling()

                        h3_elem = h3_elem.find_next_sibling("h3")

                    break

        # Finaliza último ponto
        if current_point and current_section:
            seen = set()
            uniq = []
            for b in current_point["body"]:
                if b not in seen:
                    seen.add(b)
                    uniq.append(b)
            current_point["body"] = uniq
            sections_data[current_section]["points"].append(current_point)

        # Coleta todas as referências do artigo
        all_refs = []
        for a in article.find_all("a", href=True):
            href = a['href']
            label = a.get_text(" ", strip=True)
            if label and any(k in href for k in ["/wol/bc/", "/wol/pc/", "/wol/d/"]):
                full = cls.BASE_URL + href if href.startswith("/") else href
                all_refs.append({"url": full, "label": label})

        seen_global = set()
        uniq_global = []
        for r in all_refs:
            if r["url"] not in seen_global:
                seen_global.add(r["url"])
                uniq_global.append(r)

        for sec_name in section_names:
            for pt in sections_data[sec_name]["points"]:
                seen_refs = set()
                uniq_refs = []
                for r in pt["references"]:
                    if r["url"] not in seen_refs:
                        seen_refs.add(r["url"])
                        uniq_refs.append(r)
                pt["references"] = uniq_refs

                seen_body = set()
                uniq_body = []
                for b in pt["body"]:
                    if b not in seen_body:
                        seen_body.add(b)
                        uniq_body.append(b)
                pt["body"] = uniq_body

        sections = []
        for sec_name in section_names:
            sec_points = sections_data[sec_name]["points"]
            if sec_points:
                sections.append({
                    "section_name": sec_name,
                    "points": sec_points
                })

        # Duracoes por secao (somatório)
        duracoes_por_secao = {}
        for sec in sections:
            total = sum(pt.get("duration_minutes", 0) for pt in sec["points"])
            duracoes_por_secao[sec["section_name"]] = total

        semana_meta = {
            "titulo_semana": title,
            "tema_semana": theme,
            "leitura_biblica": theme,
            "canticos": semana_meta_extra["canticos"],
            "imagens": semana_meta_extra["imagens"],
            "videos": semana_meta_extra["videos"],
            "duracoes_por_secao": duracoes_por_secao,
        }

        return {
            "title": title,
            "theme": theme,
            "year": year,
            "week": week,
            "doc_id": doc_id,
            "sections": sections,
            "semana_meta": semana_meta,
            "imagens": semana_meta_extra["imagens"],
            "videos": semana_meta_extra["videos"],
            "canticos": semana_meta_extra["canticos"],
        }
