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
        canticos = []
        for elem in article.find_all(string=cls.CANTICO_PATTERN):
            match = cls.CANTICO_PATTERN.search(elem)
            if match:
                num = match.group(1)
                texto_completo = elem.strip() if isinstance(elem, str) else elem.get_text(" ", strip=True)
                entry = f"Cântico {num}"
                parent_text = elem.parent.get_text(" ", strip=True) if hasattr(elem, 'parent') and elem.parent else texto_completo
                if len(parent_text) > len(entry) and len(parent_text) < 120:
                    entry = parent_text
                if entry not in canticos:
                    canticos.append(entry)

        if not canticos:
            for p in article.find_all(["p", "li", "div", "span"]):
                txt = p.get_text(" ", strip=True)
                if cls.CANTICO_PATTERN.search(txt) and len(txt) < 150:
                    if txt not in canticos:
                        canticos.append(txt)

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
            if img.find_parent("figure"):
                continue
            alt = img.get("alt", "")
            src = img.get("src", "")
            if alt and len(alt) > 5:
                imagens.append({"legenda": alt, "alt": alt, "src": src})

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

        # --- Traversal hierárquico robusto (suporta wrappers div.pGroup do WOL) ---
        # O WOL nem sempre coloca h2/h3 como siblings diretos; pontos podem estar dentro de <div> wrappers.
        # Usa find_next em ordem de documento em vez de apenas find_next_sibling.

        # Coleta todos os h2 que são headers de seção, em ordem de documento
        h2_headers = []
        for h2 in article.find_all("h2", recursive=True):
            if is_discard_elem(h2):
                continue
            txt = get_text_content(h2)
            if txt and is_section_header(txt.upper()):
                h2_headers.append(h2)

        if h2_headers:
            for idx, h2_section in enumerate(h2_headers):
                section_text = get_text_content(h2_section)
                sec_name = next((s for s in section_names if s in section_text.upper()), None)
                if not sec_name:
                    continue

                logger.debug(f"[ArticleParser] Secao encontrada: {sec_name}")

                if current_point and current_section:
                    current_point["body"] = list(dict.fromkeys(current_point["body"]))
                    sections_data[current_section]["points"].append(current_point)

                current_section = sec_name
                current_point = None

                next_h2 = h2_headers[idx + 1] if idx + 1 < len(h2_headers) else None

                # Coleta todos os h3 de ponto entre este h2 e o próximo h2, em ordem de documento
                candidate_h3s = []
                cursor = h2_section
                while True:
                    cursor = cursor.find_next(["h2", "h3"])
                    if cursor is None or cursor == next_h2:
                        break
                    if cursor.name == "h2":
                        # h2 intermediário que não é header de seção -> ignora, continua até next_h2 real
                        if cursor not in h2_headers:
                            continue
                        else:
                            break
                    if cursor.name == "h3" and cursor.find("strong"):
                        if is_discard_elem(cursor):
                            continue
                        strong_text = clean_text(cursor.find("strong").get_text())
                        if cls.POINT_TITLE_PATTERN.match(strong_text):
                            candidate_h3s.append(cursor)

                # Processa cada ponto e seu corpo (p/li entre este h3 e o próximo h3/next_h2)
                for h3_idx, h3_elem in enumerate(candidate_h3s):
                    if current_point:
                        current_point["body"] = list(dict.fromkeys(current_point["body"]))
                        sections_data[current_section]["points"].append(current_point)

                    info = extract_point_info(h3_elem.find("strong"))
                    if not info:
                        continue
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

                    next_h3 = candidate_h3s[h3_idx + 1] if h3_idx + 1 < len(candidate_h3s) else None
                    boundary = next_h3 if next_h3 is not None else next_h2

                    # Caminha em ordem de documento coletando p/li (evita duplicação de div wrappers)
                    walker = h3_elem
                    while True:
                        walker = walker.find_next(["p", "li", "div", "h2", "h3"])
                        if walker is None or walker == boundary:
                            break
                        if walker.name in ("h2", "h3"):
                            break
                        if is_discard_elem(walker):
                            continue
                        # Evita duplicação: divs que contêm p/li serão ignorados (os p/li serão walkers separados)
                        if walker.name == "div" and walker.find(["p", "li"]):
                            continue

                        refs_w = extract_refs_from_elem(walker)
                        if refs_w:
                            current_point["references"].extend(refs_w)

                        txt = get_text_content(walker)
                        if not txt or txt == titulo:
                            continue

                        if cls.DURATION_ONLY_PATTERN.match(txt.strip()):
                            m = cls.DURATION_ONLY_PATTERN.match(txt.strip())
                            if m and current_point["duration_minutes"] == 0:
                                current_point["duration_minutes"] = int(m.group(1))
                            continue

                        dur_match = cls.DURATION_START_PATTERN.match(txt.strip())
                        if dur_match:
                            d = int(dur_match.group(1))
                            if current_point["duration_minutes"] == 0:
                                current_point["duration_minutes"] = d
                            txt = dur_match.group(2).strip()
                            if not txt or txt == titulo:
                                continue

                        if walker.name in ("p", "li", "div") and txt:
                            current_point["body"].append(txt)
        else:
            # Fallback: nenhum h2 de seção encontrado (ex.: mock simples) -> usa varredura achatada filtrada
            logger.debug("[ArticleParser] Nenhum h2 de secao encontrado, usando fallback achatado")
            relevant = article.find_all(["h2", "h3", "p", "li", "div"])
            # Filtra divs wrappers que contêm p/li para evitar duplicação
            filtered = []
            for el in relevant:
                if el.name == "div" and el.find(["p", "li"]):
                    continue
                filtered.append(el)

            for elem in filtered:
                if is_discard_elem(elem):
                    continue
                text = get_text_content(elem)
                if not text:
                    continue
                text_upper = text.upper()

                if is_section_header(text_upper):
                    for sec in section_names:
                        if sec in text_upper:
                            if current_point and current_section:
                                current_point["body"] = list(dict.fromkeys(current_point["body"]))
                                sections_data[current_section]["points"].append(current_point)
                            current_section = sec
                            current_point = None
                            break
                    continue

                if not current_section:
                    continue

                if elem.name == "h3" and elem.find("strong"):
                    strong_text = clean_text(elem.find("strong").get_text())
                    if cls.POINT_TITLE_PATTERN.match(strong_text):
                        if current_point:
                            current_point["body"] = list(dict.fromkeys(current_point["body"]))
                            sections_data[current_section]["points"].append(current_point)
                        info = extract_point_info(elem.find("strong"))
                        if info:
                            numero, titulo, duracao = info
                            refs = extract_refs_from_elem(elem)
                            current_point = {
                                "number": numero,
                                "title": titulo,
                                "duration_minutes": duracao,
                                "references": refs,
                                "body": []
                            }
                        continue

                if not current_point:
                    continue

                refs = extract_refs_from_elem(elem)
                if refs:
                    current_point["references"].extend(refs)

                elem_text = get_text_content(elem)
                if cls.DURATION_ONLY_PATTERN.match(elem_text.strip()):
                    m = cls.DURATION_ONLY_PATTERN.match(elem_text.strip())
                    if m and current_point["duration_minutes"] == 0:
                        current_point["duration_minutes"] = int(m.group(1))
                    continue
                dur_match = cls.DURATION_START_PATTERN.match(elem_text.strip())
                if dur_match:
                    d = int(dur_match.group(1))
                    if current_point["duration_minutes"] == 0:
                        current_point["duration_minutes"] = d
                    elem_text = dur_match.group(2).strip()
                if elem_text == current_point["title"]:
                    continue
                if elem.name in ["p", "li", "div"] and elem_text:
                    if not current_point["body"] or current_point["body"][-1] != elem_text:
                        current_point["body"].append(elem_text)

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
