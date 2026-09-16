import os
import sys
import json
import re
from datetime import datetime
from dataclasses import dataclass, asdict
from typing import Optional, List, Dict, Any

import logging

import requests
from bs4 import BeautifulSoup, MarkupResemblesLocatorWarning
import warnings

try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(__file__), "config.env"))
except ImportError:
    pass

warnings.filterwarnings("ignore", category=MarkupResemblesLocatorWarning)

sys.path.insert(0, os.path.dirname(__file__))

logger = logging.getLogger(__name__)

from scraper.week_url_builder import WeekUrlBuilder
from index_parser.meeting_index_parser import MeetingIndexParser
from dom_parser.article_parser import ArticleParser
from reference_resolver.resolver import ReferenceResolver
from ai_client import AIClient, create_ai_client
from gerador_pdf import PDFGenerator
from storage import Storage
from prompts.prompt_templates import build_prompt_for_part, PartContext
from config import BASE_URL, HEADERS, DEFAULT_TIMEOUT, LANG_PATH, WOL_DOC_SEGMENT, SENTINEL_DOC_ID

PARTES_REUNIAO = {
    "0": {"nome": "Presidência", "chave": "presidencia", "secao": "PRESIDÊNCIA", "duracao": 4},
    "1": {"nome": "Tesouros da Palavra de Deus", "chave": "tesouros", "secao": "TESOUROS DA PALAVRA DE DEUS", "duracao": 10},
    "1b": {"nome": "Joias Espirituais", "chave": "joias", "secao": "TESOUROS DA PALAVRA DE DEUS", "subparte": True, "duracao": 10},
    "2": {"nome": "Faça Seu Melhor no Ministério", "chave": "ministerio", "secao": "FAÇA SEU MELHOR NO MINISTÉRIO", "duracao": 12},
    "3": {"nome": "Nossa Vida Cristã", "chave": "vidacrista", "secao": "NOSSA VIDA CRISTÃ", "duracao": 20},
    "4": {"nome": "Iniciando conversas (1ª)", "chave": "iniciando_conversas", "secao": "FAÇA SEU MELHOR NO MINISTÉRIO", "subparte": True, "duracao": 4},
    "5": {"nome": "Iniciando conversas (2ª)", "chave": "iniciando_conversas2", "secao": "FAÇA SEU MELHOR NO MINISTÉRIO", "subparte": True, "duracao": 4},
    "6": {"nome": "Explicando suas crenças", "chave": "explicando_crencas", "secao": "FAÇA SEU MELHOR NO MINISTÉRIO", "subparte": True, "duracao": 5},
}

S38_RULES = {
    "estrutura": {
        "abertura_min": 1,
        "desenvolvimento_min": 8,
        "conclusao_min": 2,
        "total_min": 11,
    },
    "estrutura_presidencia": {
        "abertura_min": 1,
        "encerramento_min": 3,
        "total_min": 4,
    },
    "formatacao": [
        "Introdução: Apresentação do tema + conexão com a vida",
        "Desenvolvimento: 2-3 pontos principais com textos bíblicos",
        "Conclusão: Recapitulação + aplicação prática + convite ao estudo",
    ],
    "formatacao_presidencia": [
        "Comentários iniciais (~1 min): Boas-vindas + tema da semana + lembrete informação",
        "Comentários finais (~3 min): Resumo decisões + anúncios + oração final",
    ],
    "linguagem": [
        "Palavras simples, frases curtas",
        "Conectivos: primeiro, depois, por fim, então",
        "Evite termos teológicos sem explicação",
        "Público: visitante de primeira vez",
    ],
    "fontes": [
        "Apenas jw.org e apostila da semana",
        "Nunca fontes externas",
        "Textos bíblicos só os referenciados na parte",
    ],
    "imagens": [
        "Use imagens da apostila como referência visual",
        "Descreva em palavras simples, não copie legenda",
    ],
    "s38_modelo": [
        "Não copie texto do S-38",
        "Use apenas como modelo de organização",
        "Estrutura: Abertura → Desenvolvimento → Conclusão",
    ],
}


@dataclass
class MeetingPart:
    numero: str
    nome: str
    chave: str
    secao: str
    subparte: bool = False
    itens: List[Dict] = None
    referencias_resolvidas: List[Dict] = None

    def __post_init__(self):
        if self.itens is None:
            self.itens = []
        if self.referencias_resolvidas is None:
            self.referencias_resolvidas = []


class S38Mapper:
    @staticmethod
    def map_part_to_s38(part: MeetingPart, tema_semana: str, titulo_semana: str) -> Dict[str, Any]:
        # Processar itens usando marcadores _is_point_title e _is_point_body
        pontos_completos = []
        textos_biblicos = []
        sugestoes_familia = []
        
        current_point = None
        
        for item in part.itens:
            texto = item.get("text", "") or item.get("title", "")
            if not texto:
                continue
            
            refs = item.get("references", [])
            ref_labels = []
            for ref in refs:
                if isinstance(ref, dict) and "label" in ref:
                    label = ref["label"]
                    ref_labels.append(label)
                    # Identificar textos bíblicos
                    if re.search(r"\b\d+:\d+\b", label) or any(livro in label.upper() for livro in ["GÊNESIS", "ÊXODO", "SALMO", "PROVÉRBIOS", "ISAÍAS", "JEREMIAS", "MATEUS", "JOÃO", "ATOS", "ROMANOS", "HEBREUS", "TIAGO", "PEDRO", "JOÃO", "JUDAS", "APOCALIPSE"]):
                        if label not in textos_biblicos:
                            textos_biblicos.append(label)
            
            # Detectar sugestão para adoração em família
            if "SUGESTÃO" in texto.upper() or "ADORAÇÃO EM FAMÍLIA" in texto.upper() or "ASSISTAM" in texto.upper():
                sugestoes_familia.append(texto)
            
            is_title = item.get("_is_point_title", False)
            is_body = item.get("_is_point_body", False)
            
            if is_title:
                # Salvar ponto anterior se existir
                if current_point is not None:
                    pontos_completos.append(current_point)
                
                # Novo ponto
                current_point = {
                    "numero": item.get("_point_number", "1"),
                    "titulo_completo": texto.strip(),
                    "corpo": [],
                    "referencias": ref_labels,
                    "raw_item": item
                }
            elif is_body and current_point is not None:
                # Texto de corpo - associar ao ponto atual
                current_point["corpo"].append(texto)
            else:
                # Fallback: detectar por regex se não tiver marcadores
                match_num = re.match(r"^(\d+)\.\s*(.+)$", texto.strip())
                if match_num:
                    if current_point is not None:
                        pontos_completos.append(current_point)
                    current_point = {
                        "numero": match_num.group(1),
                        "titulo_completo": texto.strip(),
                        "corpo": [],
                        "referencias": ref_labels,
                        "raw_item": item
                    }
                elif current_point is not None:
                    current_point["corpo"].append(texto)
                else:
                    current_point = {
                        "numero": "1",
                        "titulo_completo": texto.strip(),
                        "corpo": [],
                        "referencias": ref_labels,
                        "raw_item": item
                    }
        
        # Adicionar último ponto
        if current_point is not None:
            pontos_completos.append(current_point)

        is_presidencia = part.numero == "0"
        
        if is_presidencia:
            estrutura = S38_RULES["estrutura_presidencia"]
            formatacao = S38_RULES["formatacao_presidencia"]
        else:
            estrutura = S38_RULES["estrutura"]
            formatacao = S38_RULES["formatacao"]

        return {
            "parte_numero": part.numero,
            "parte_nome": part.nome,
            "tema_semana": tema_semana,
            "titulo_semana": titulo_semana,
            "pontos_principais": [p["titulo_completo"] for p in pontos_completos[:3]],
            "pontos_completos": pontos_completos,
            "textos_biblicos": textos_biblicos[:10],
            "sugestoes_familia": sugestoes_familia,
            "duracao_estimada": estrutura["total_min"],
            "estrutura_s38": estrutura,
            "formatacao_especifica": formatacao,
            "is_presidencia": is_presidencia,
            "regras_linguagem": S38_RULES["linguagem"],
            "regras_fontes": S38_RULES["fontes"],
            "regras_imagens": S38_RULES["imagens"],
            "regras_s38_modelo": S38_RULES["s38_modelo"],
            "referencias_resolvidas": part.referencias_resolvidas,
        }


class PromptEngine:
    @staticmethod
    def build(mapped: Dict[str, Any]) -> str:
        is_presidencia = mapped.get("is_presidencia", False)
        estrutura = mapped["estrutura_s38"]
        formatacao = mapped.get("formatacao_especifica", [])
        tema = mapped['tema_semana']
        titulo = mapped['titulo_semana']
        parte_nome = mapped['parte_nome']
        
        linhas = [
            "PREPARAR DISCURSO - REUNIÃO 'NOSSA VIDA E MINISTÉRIO CRISTÃO'",
            "",
            "=== CONTEXTO ===",
            f"Período: {titulo}",
            f"Tema da semana: {tema}",
            f"Parte: {mapped['parte_numero']} - {parte_nome}",
        ]
        
        if is_presidencia:
            linhas.append(f"Duração alvo: {mapped['duracao_estimada']} min ({estrutura['abertura_min']} min comentários iniciais + {estrutura['encerramento_min']} min comentários finais)")
        else:
            linhas.append(f"Duração alvo: {mapped['duracao_estimada']} min ({estrutura['abertura_min']} intro + {estrutura['desenvolvimento_min']} desenvolvimento + {estrutura['conclusao_min']} conclusão)")
        
        linhas.extend([
            "",
            "=== REGRAS CRÍTICAS (S-38) ===",
            "1. LINGUAGEM SIMPLES: " + "; ".join(mapped["regras_linguagem"]),
            "2. FONTES EXCLUSIVAS JW.ORG: " + "; ".join(mapped["regras_fontes"]),
            "3. MODELO S-38 (somente estrutura): " + "; ".join(mapped["regras_s38_modelo"]),
            "4. IMAGENS DA APÓSTILA: " + "; ".join(mapped["regras_imagens"]),
            "",
            "=== ESTRUTURA OBRIGATÓRIA ===",
        ])
        
        if is_presidencia:
            linhas.extend([
                "A) COMENTÁRIOS INICIAIS (~1 min):",
                f"   - Boas-vindas calorosas a todos os presentes (visitantes, estudiosos, irmãos)",
                f"   - Apresentar o tema da semana: '{tema}' ({titulo}) de forma a CRIAR EXPECTATIVA",
                f"   - Destacar o que será analisado na reunião para CHAMAR A ATENÇÃO da assistência",
                f"   - MENCIONAR O CÂNTICO INICIAL e explicar como ele se conecta com o tema '{tema}'",
                f"   - Linguagem simples, direta, acolhedora - pense em alguém de primeira vez",
                "",
                "B) COMENTÁRIOS FINAIS (~3 min):",
                f"   - FAZER PERGUNTAS À ASSISTÊNCIA (não apenas falar):",
                f"     * 'O que a assistência tirou de proveito do que aprendemos hoje?'",
                f"     * 'Algo sobre Jeová que tocou o coração de vocês?'",
                f"     * 'O que gostariam de colocar em prática durante a semana?'",
                f"     * 'Algum comentário ou ponto que chamou especial atenção?'",
                f"   - PAUSAR para permitir respostas breves da assistência",
                f"   - ANÚNCIOS: Deixar espaço em branco escrito apenas 'ANÚNCIOS' (variam por semana)",
                f"   - Encorajamento final CONECTADO AO TEMA '{tema}' + convite para oração de encerramento",
            ])
        else:
            linhas.extend([
                "A) ABERTURA (~1 min): Saudação + tema simples + conexão vida real",
                "B) DESENVOLVIMENTO (~8 min): Seguir EXATAMENTE os pontos do artigo na ORDEM",
                "C) CONCLUSÃO (~2 min): Recapitulação + encorajamento + convite estudo",
            ])
        
        if formatacao:
            linhas.extend(["", "Detalhes da estrutura:"] + [f"  - {f}" for f in formatacao])
        
        # === CONTEÚDO COMPLETO DO ARTIGO ===
        linhas.extend([
            "",
            "=== CONTEÚDO EXATO DO ARTIGO DA SEMANA (OBRIGATÓRIO SEGUIR) ===",
            "IMPORTANTE: Use APENAS o conteúdo abaixo. NÃO invente, NÃO adicione, NÃO reordene.",
            "Cada ponto deve ser abordado na ORDEM e com os TEXTOS BÍBLICOS e PUBLICAÇÕES indicados.",
        ])
        
        # Incluir pontos completos com corpo e referências
        pontos_completos = mapped.get("pontos_completos", [])
        for i, ponto in enumerate(pontos_completos, 1):
            linhas.append(f"")
            linhas.append(f"--- PONTO {ponto['numero']} ---")
            linhas.append(f"TÍTULO: {ponto['titulo_completo']}")
            
            if ponto['referencias']:
                linhas.append(f"REFERÊNCIAS BÍBLICAS E PUBLICAÇÕES:")
                for ref in ponto['referencias']:
                    linhas.append(f"  - {ref}")
            
            if ponto['corpo']:
                linhas.append(f"CORPO/EXPLICAÇÃO DO ARTIGO:")
                for corpo_text in ponto['corpo']:
                    linhas.append(f"  {corpo_text}")
        
        # Textos bíblicos consolidados
        if mapped["textos_biblicos"]:
            linhas.append("")
            linhas.append("TEXTOS BÍBLICOS DA PARTE (cite estes):")
            for txt in mapped["textos_biblicos"]:
                linhas.append(f"  - {txt}")
        
        # Sugestões para adoração em família
        sugestoes = mapped.get("sugestoes_familia", [])
        if sugestoes:
            linhas.append("")
            linhas.append("SUGESTÃO PARA ADORAÇÃO EM FAMÍLIA (inclua no final):")
            for sug in sugestoes:
                linhas.append(f"  {sug}")
        
        # Referências resolvidas (inclui conteúdo completo de publicações Watchtower/Despertai)
        if mapped["referencias_resolvidas"]:
            linhas.append("")
            linhas.append("=== CONTEÚDO EXTRAÍDO DAS PUBLICAÇÕES REFERENCIADAS (USE PARA DESENVOLVER O DISCURSO) ===")
            for ref in mapped["referencias_resolvidas"][:8]:
                ref_parts = []
                if ref.get("popup_text"):
                    ref_parts.append(f"Popup: {ref['popup_text'][:600]}")
                if ref.get("full_text"):
                    ref_parts.append(f"Publicação completa: {ref['full_text'][:2000]}")
                if ref_parts:
                    linhas.append(f"  - [{ref['url']}]")
                    for part in ref_parts:
                        linhas.append(f"    {part}")
                    linhas.append("")

        # === ORIENTAÇÕES DA SENTINELA (artigo sobre preparação/atenção) ===
        sentinela = mapped.get("sentinela", {})
        if sentinela:
            linhas.extend([
                "",
                "=== ORIENTAÇÕES ADICIONAIS DA SENTINELA (Como preparar/atender nas reuniões) ===",
                "IMPORTANTE: Estas orientações complementam o S-38 e devem ser aplicadas no discurso.",
            ])
            
            if sentinela.get("orador"):
                linhas.append("")
                linhas.append("--- PARA ORADORES (Como preparar e apresentar discursos) ---")
                for i, p in enumerate(sentinela["orador"], 1):
                    linhas.append(f"{i}. {p[:300]}")
            
            if sentinela.get("ouvinte"):
                linhas.append("")
                linhas.append("--- PARA AJUDAR A ASSISTÊNCIA A PRESTAR ATENÇÃO ---")
                for i, p in enumerate(sentinela["ouvinte"], 1):
                    linhas.append(f"{i}. {p[:300]}")
            
            if sentinela.get("praticas"):
                linhas.append("")
                linhas.append("--- DICAS PRÁTICAS PARA TODOS ---")
                for i, p in enumerate(sentinela["praticas"], 1):
                    linhas.append(f"{i}. {p[:300]}")

        linhas.extend([
            "",
            "=== INSTRUÇÕES FINAIS ESPECÍFICAS ===",
            "1. ESTRUTURA S-38: Abertura (1 min) → Desenvolvimento (8 min, pontos na ordem) → Conclusão (2 min)",
            "2. LINGUAGEM: Simples, direta, frases curtas, conectivos (primeiro, depois, por fim). Visitante 1ª vez.",
            "3. FIEL AO ARTIGO: Siga a ORDEM dos pontos. Use APENAS os textos bíblicos e publicações listados acima.",
            "4. NÃO ADICIONE: Nenhum texto bíblico extra, nenhuma publicação não listada, nenhum exemplo não no artigo.",
            "5. CÂNTICOS/IMAGENS: Mencione se estiver no artigo. Descreva imagens em palavras simples.",
            "6. ADORAÇÃO EM FAMÍLIA: Inclua a sugestão se houver no artigo.",
            "7. APLIQUE ORIENTAÇÕES DA SENTINELA: Organize ideias, ame o assunto, pense nos ouvintes, treine em voz alta, peça sugestões a experientes.",
        ])
        
        if is_presidencia:
            linhas.extend([
                "8. COMENTÁRIOS INICIAIS: Expectativa + cântico inicial conectado ao tema",
                "9. COMENTÁRIOS FINAIS: 4 perguntas à assistência + PAUSA + ANÚNCIOS + encorajamento + oração",
                "10. Total ~4 min (1+3).",
            ])
        else:
            linhas.extend([
                "8. DESENVOLVIMENTO: Cada ponto ~3 min (P1), ~3 min (P2), ~2 min (P3). Use os textos do artigo.",
                "9. CONCLUSÃO: Recapitule os pontos principais + aplicação prática + convite estudo.",
                "10. Total ~11 min (1+8+2). Termine com encorajamento + convite estudo.",
            ])

        linhas.extend([
            "11. NENHUMA informação de fora do jw.org/apostila da semana.",
            "",
            "RETORNE APENAS O DISCURSO PRONTO, sem comentários extras, sem markdown.",
        ])
        
        return "\n".join(linhas)


class Orchestrator:
    def __init__(self, api_key: Optional[str] = None, provider: str = "auto", model: str = None):
        self.ai_client = create_ai_client(provider, api_key, model)
        self.pdf_generator = PDFGenerator()
        self.storage = Storage()

    def _fetch_sentinel_article(self) -> Dict[str, List[str]]:
        """Busca e extrai pontos-chave do artigo da Sentinela sobre preparação de discursos/atenção nas reuniões"""
        sentinel_url = f"{BASE_URL}{LANG_PATH}/d/{WOL_DOC_SEGMENT}/{SENTINEL_DOC_ID}"
        try:
            html = self._fetch(sentinel_url, retries=1)
            soup = BeautifulSoup(html, "html.parser")
            article = soup.find("article") or soup.find("main") or soup.find("body") or soup

            pontos_orador = []
            pontos_ouvinte = []
            dicas_praticas = []

            for elem in article.find_all(["h2", "h3", "p", "li"]):
                text = elem.get_text(" ", strip=True).replace("Sua resposta", "").strip()
                if not text or len(text) < 20:
                    continue

                text_lower = text.lower()

                # Identifica seções para oradores
                if any(k in text_lower for k in ["orador", "discurso", "ensina", "instrutor", "preparar", "treinar"]):
                    if len(text) > 50:
                        pontos_orador.append(text)

                # Identifica seções para ouvintes/atenção
                if any(k in text_lower for k in ["atenção", "escutar", "ouvinte", "prestar", "concentrar", "maná", "celular"]):
                    if len(text) > 50:
                        pontos_ouvinte.append(text)

                # Dicas práticas
                if any(k in text_lower for k in ["dica", "sugestão", "prático", "ajuda", "chegar cedo", "fileira", "celular", "comer"]):
                    if len(text) > 30:
                        dicas_praticas.append(text)

            return {
                "orador": pontos_orador[:8],
                "ouvinte": pontos_ouvinte[:8],
                "praticas": dicas_praticas[:10]
            }
        except Exception as e:
            logger.warning(f"Erro ao buscar artigo da Sentinela: {e}")
            return {"orador": [], "ouvinte": [], "praticas": []}

    def run(self, year: Optional[int] = None, week: Optional[int] = None, parte_numero: Optional[str] = None) -> Dict[str, Any]:
        from config_schema import AppConfig
        from exceptions import ConfigurationError, ParsingError

        # Valida entrada via AppConfig (ano/semana/parte válidos)
        cfg = AppConfig(year=year, week=week, parte=parte_numero)
        year = cfg.year if cfg.year is not None else datetime.now().year
        week = cfg.week if cfg.week is not None else datetime.now().isocalendar()[1]

        logger.info(f"{'='*60}")
        logger.info(f"PIPELINE REUNIÃO IA - Ano {year} | Semana {week}")
        logger.info(f"{'='*60}")

        try:
            week_url = WeekUrlBuilder.build_url(year, week)
            logger.info(f"[1/7] URL índice: {week_url}")

            article_url = MeetingIndexParser.get_article_url(week_url)
            logger.info(f"[2/7] Artigo: {article_url}")

            html = self._fetch(article_url)
            logger.info(f"[3/7] HTML baixado ({len(html)} chars)")

            raw = ArticleParser.parse_article(html, year, week, article_url.split("/")[-1])
            logger.info(f"[4/7] Parseado: {len(raw.get('sections', []))} seções")
            if raw.get("semana_meta"):
                sm = raw["semana_meta"]
                if sm.get("canticos"):
                    logger.info(f"      Cânticos: {sm['canticos']}")
                if sm.get("imagens"):
                    logger.info(f"      Imagens: {len(sm['imagens'])} encontradas")
                if sm.get("videos"):
                    logger.info(f"      Vídeos: {len(sm['videos'])} encontrados")

            # Busca artigo da Sentinela com orientações extras (cacheado)
            logger.info(f"[5/7] Buscando orientações da Sentinela...")
            if hasattr(self, "_sentinela_cache") and self._sentinela_cache:
                sentinela = self._sentinela_cache
                logger.info(f"      (cache) Orador: {len(sentinela['orador'])} | Ouvinte: {len(sentinela['ouvinte'])} | Práticas: {len(sentinela['praticas'])}")
            else:
                sentinela = self._fetch_sentinel_article()
                if any(sentinela.values()):
                    self._sentinela_cache = sentinela
                logger.info(f"      Orador: {len(sentinela['orador'])} | Ouvinte: {len(sentinela['ouvinte'])} | Práticas: {len(sentinela['praticas'])}")

            parts = self._extract_parts(raw)
            logger.info(f"[6/7] Partes extraídas: {[p.nome for p in parts]}")

            if parte_numero is None:
                if sys.stdin.isatty():
                    parte_numero = self._select_part(parts)
                else:
                    raise ConfigurationError("--parte é obrigatório em modo não-interativo (stdin não é TTY)")

            part = next((p for p in parts if p.numero == parte_numero), None)
            if not part:
                raise ConfigurationError(f"Parte {parte_numero} não encontrada")

            logger.info(f"[7/7] Resolvendo referências /pc/ para {part.nome}...")
            part.referencias_resolvidas = self._resolve_refs(part.itens)
            logger.info(f"      {len(part.referencias_resolvidas)} referências resolvidas")

            # Constrói contexto para o sistema modular de prompts
            semana_meta = raw.get("semana_meta", {})
            # Filtra mídias por seção: envia à IA só o que pertence à parte escolhida
            parte_itens_texto = " ".join(
                str(i.get("text", "")) for i in part.itens
            ).lower()
            imagens_filtradas = [
                img for img in semana_meta.get("imagens", [])
                if (img.get("legenda") or img.get("alt", "") or "").lower() in parte_itens_texto
            ] if semana_meta.get("imagens") else []
            videos_filtrados = [
                vid for vid in semana_meta.get("videos", [])
                if (vid.get("titulo", "") or "").lower() in parte_itens_texto
            ] if semana_meta.get("videos") else []
            # Título da parte (1º item _is_point_title) para o envelope
            titulo_parte = next((i.get("text", "") for i in part.itens if i.get("_is_point_title")), "")
            # Conteúdo já utilizado: só títulos das outras partes (evita repetição)
            conteudo_ja_utilizado = []
            for p in parts:
                if p.numero == parte_numero:
                    continue
                tit = next((i.get("text", "") for i in p.itens if i.get("_is_point_title")), "")
                conteudo_ja_utilizado.append({"numero": p.numero, "nome": p.nome, "titulo_parte": tit})
            # Instruções da apostila: linhas com imagem/vídeo/pergunte-se/duração
            instrucoes_apostila = []
            for i in part.itens:
                t = str(i.get("text", ""))
                tl = t.lower()
                if any(k in tl for k in ["imagem", "video", "vídeo", "pergunte-se", "assista", "considere", "th lição", "th licao", "(10 min", "(5 min", "(4 min"]):
                    if t and t not in instrucoes_apostila:
                        instrucoes_apostila.append(t)
            # Próxima semana: criar expectativa nos comentários finais da Presidência (parte 0)
            proxima_semana_titulo = ""
            proxima_semana_tema = ""
            proxima_semana_leitura = ""
            if parte_numero == "0":
                try:
                    proxima_semana_titulo, proxima_semana_tema, proxima_semana_leitura = self._fetch_next_week_meta(year, week)
                except (requests.RequestException, ValueError) as e:
                    logger.warning(f"Não foi possível obter tema da próxima semana: {e}")
                except Exception as e:
                    logger.warning(f"Erro inesperado ao obter próxima semana: {e}")
            # Joias (1b): leitura restrita + detalhes de Tesouros para evitar repetição de ideia
            leitura_restrita = ""
            tesouros_detalhes: List[Dict] = []
            if parte_numero == "1b":
                leitura_restrita = semana_meta.get("leitura_biblica", raw.get("theme", "")) or ""
                tes_part = next((p for p in parts if p.numero == "1"), None)
                if tes_part:
                    agrup: List[Dict] = []
                    cur = None
                    for it in tes_part.itens:
                        if it.get("_is_point_title"):
                            if cur:
                                agrup.append(cur)
                            cur = {"titulo_completo": it.get("text", ""), "referencias": it.get("references", []), "corpo": []}
                        elif it.get("_is_point_body") and cur:
                            cur["corpo"].append(it.get("text", ""))
                    if cur:
                        agrup.append(cur)
                    tesouros_detalhes = agrup

            ctx = PartContext(
                semana_titulo=raw.get("title", ""),
                tema_semana=raw.get("theme", ""),
                numero_semana=week,
                ano=year,
                capitulos_biblicos=raw.get("theme", ""),
                pontos_completos=part.itens,
                referencias_resolvidas=part.referencias_resolvidas,
                sentinela=sentinela,
                canticos=semana_meta.get("canticos", [])[:1],
                imagens=imagens_filtradas,
                videos=videos_filtrados,
                duracao_alvo_min=PARTES_REUNIAO.get(parte_numero, {}).get("duracao"),
                leitura_biblica=semana_meta.get("leitura_biblica", raw.get("theme", "")),
                semana_meta=semana_meta,
                parte_numero=parte_numero,
                titulo_parte=titulo_parte,
                conteudo_ja_utilizado=conteudo_ja_utilizado,
                instrucoes_apostila=instrucoes_apostila,
                proxima_semana_titulo=proxima_semana_titulo,
                proxima_semana_tema=proxima_semana_tema,
                proxima_semana_leitura=proxima_semana_leitura,
                leitura_restrita=leitura_restrita,
                tesouros_detalhes=tesouros_detalhes,
            )

            # Usa o novo sistema modular de prompts por parte
            prompt = build_prompt_for_part(parte_numero, ctx)

            discurso = None
            if self.ai_client:
                logger.info(f"Gerando discurso via {self.ai_client.provider.name}...")
                try:
                    discurso = self.ai_client.generate_preparation(prompt)
                    logger.info(f"Recebido ({len(discurso)} chars)")
                except Exception as e:
                    logger.error(f"Falha ao gerar discurso: {e}")
                    raise
            else:
                logger.warning("Nenhum provedor de IA configurado. Pulando geração.")
                discurso = "[DISCURSO NÃO GERADO - Configure provedor de IA]"

            # Validação pós-geração: fonte fechada e ritmo (somente aviso)
            validacao = None
            try:
                from validators import validate_output
                validacao = validate_output(discurso, part, ctx)
                if validacao.get("avisos"):
                    for av in validacao["avisos"]:
                        logger.warning(f"Validação: {av}")
            except Exception as e:
                logger.warning(f"Validação ignorada: {e}")
                validacao = {"ok": True, "avisos": [], "fonte_validacao": {}, "ritmo_validacao": {}}

            try:
                from prompts.prompt_templates import _prompt_version
                prompt_version = _prompt_version()
            except Exception:
                prompt_version = "unknown"
            logger.info(f"[8/8] Prompt v={prompt_version} | construído ({len(prompt)} chars) - {PARTES_REUNIAO.get(parte_numero, {}).get('nome', 'Desconhecido')}")
            output = {
                "meta": {"year": year, "week": week, "parte": part.nome, "tema": raw.get("theme"), "titulo": raw.get("title"), "prompt_version": prompt_version},
                "prompt_usado": prompt,
                "prompt_version": prompt_version,
                "discurso_gerado": discurso,
                "template_usado": PARTES_REUNIAO.get(parte_numero, {}).get('nome', 'Desconhecido'),
                "contexto": {
                    "tema_semana": ctx.tema_semana,
                    "semana_titulo": ctx.semana_titulo,
                    "pontos_extraidos": len(ctx.pontos_completos),
                    "referencias_resolvidas": len(ctx.referencias_resolvidas),
                    "parte_numero": parte_numero,
                },
                "validacao": validacao,
            }

            json_file = self.storage.save_json(output, filename=f"reuniao_{year}_w{week}_parte{parte_numero}.json")
            logger.info(f"JSON salvo: {json_file}")

            if discurso and not discurso.startswith("["):
                # Pasta dedicada para PDFs
                pdf_dir = os.path.join(os.path.dirname(__file__), "pdfs")
                os.makedirs(pdf_dir, exist_ok=True)

                # Nome do arquivo: parte_data_semana.pdf
                data_str = datetime.now().strftime("%Y-%m-%d")
                # Sanitizar nome da parte: remover acentos e caracteres especiais
                import unicodedata
                part_normalized = unicodedata.normalize('NFKD', part.nome.lower())
                part_ascii = part_normalized.encode('ASCII', 'ignore').decode('utf-8')
                parte_slug = re.sub(r'[^a-z0-9_-]', '_', part_ascii)
                pdf_filename = f"{parte_slug}_{data_str}_w{week}.pdf"
                pdf_path = os.path.join(pdf_dir, pdf_filename)

                # Gerar PDF no caminho correto
                pdf_file = self.pdf_generator.gerar_com_caminho(
                    {"sections": [{"section_title": part.nome, "items": [{"text": discurso}]}]},
                    raw.get("title", ""), raw.get("theme", ""), part.nome,
                    pdf_path
                )
                logger.info(f"PDF salvo: {pdf_file}")
                output["pdf_file"] = pdf_file

            return output

        except Exception as e:
            logger.error(f"Falha durante o pipeline: {e}", exc_info=True)
            # Re-raise para ser capturado pelo main()
            raise

    def _fetch(self, url: str, retries: int = 3) -> str:
        """Busca conteúdo de uma URL com retry e backoff (delegando ao Fetcher)"""
        from scraper.fetcher import Fetcher
        if retries != 3:
            logger.debug(f"_fetch retries={retries} ignorado; Fetcher usa 3 fixo via decorator")
        return Fetcher.fetch_html(url)

    def _extract_parts(self, raw: Dict) -> List[MeetingPart]:
        parts = []
        section_map = {info["secao"]: key for key, info in PARTES_REUNIAO.items()}

        for sec in raw.get("sections", []):
            sec_name = sec.get("section_name", "")
            for key, info in PARTES_REUNIAO.items():
                if info.get("subparte"):
                    continue
                if info["secao"] != sec_name:
                    continue
                # Filtra points por parte: Tesouros 1 sem Joias/Leitura; Ministério 2 sem subpartes duplicadas
                sec_points = sec.get("points", [])
                if key == "1":
                    sec_points = [pt for pt in sec_points if not any(k in pt.get("title", "").lower() for k in ["joia", "leitura da bíblia", "leitura da biblia"])]
                elif key == "2":
                    # "2" é container; subpartes 4/5/6 levam os pontos - evita vestígio em "2"
                    # Mantém só o primeiro ponto genérico se houver, sem duplicar subpartes
                    sec_points = sec_points[:1] if sec_points else []
                itens = []
                for pt in sec_points:
                    title_text = f"{pt.get('number', '')}. {pt.get('title', '')}".strip()
                    itens.append({
                        "text": title_text,
                        "references": pt.get("references", []),
                        "_is_point_title": True,
                        "_point_number": pt.get('number', ''),
                    })
                    for body_text in pt.get("body", []):
                        itens.append({
                            "text": body_text,
                            "references": [],
                            "_is_point_body": True,
                            "_point_number": pt.get('number', ''),
                        })
                parts.append(MeetingPart(
                    numero=key, nome=info["nome"], chave=info["chave"],
                    secao=info["secao"], subparte=info.get("subparte", False), itens=itens
                ))

        # Subpartes: Joias (1b) e Ministério 4/5/6 — cada uma com pontos isolados
        parts.extend(self._extract_joias(raw))
        ministerio = self._extract_ministerio_subpartes(raw)
        # Dedup: se _extract_ministerio_subpartes já falhou, não deixar passar
        if ministerio is None:
            ministerio = []
        parts.extend(ministerio)

        # Extrair Presidência (comentários iniciais + finais) se não estiver no artigo
        if not any(p.numero == "0" for p in parts):
            presidencia_itens = self._extract_presidencia(raw)
            if presidencia_itens:
                parts.insert(0, MeetingPart(
                    numero="0", nome="Presidência", chave="presidencia",
                    secao="PRESIDÊNCIA", itens=presidencia_itens
                ))
        return parts

    def _extract_joias(self, raw: Dict) -> List[MeetingPart]:
        """Extrai Joias Espirituais (1b) como parte separada a partir dos pontos de Tesouros."""
        joias_info = PARTES_REUNIAO.get("1b")
        if not joias_info:
            return []
        secao_tesouros = joias_info["secao"]
        sec = next((s for s in raw.get("sections", []) if s.get("section_name") == secao_tesouros), None)
        if not sec:
            return []
        joias_points = [pt for pt in sec.get("points", []) if "joia" in pt.get("title", "").lower()]
        if not joias_points:
            return []
        itens: List[Dict] = []
        for pt in joias_points:
            title_text = f"{pt.get('number', '')}. {pt.get('title', '')}".strip()
            itens.append({
                "text": title_text,
                "references": pt.get("references", []),
                "_is_point_title": True,
                "_point_number": pt.get("number", ""),
            })
            for body_text in pt.get("body", []):
                itens.append({
                    "text": body_text,
                    "references": [],
                    "_is_point_body": True,
                    "_point_number": pt.get("number", ""),
                })
        return [MeetingPart(
            numero="1b", nome=joias_info["nome"], chave=joias_info["chave"],
            secao=joias_info["secao"], subparte=True, itens=itens
        )]

    def _extract_ministerio_subpartes(self, raw: Dict) -> List[MeetingPart]:
        """Extrai 4, 5 e 6 isolados da seção FAÇA SEU MELHOR NO MINISTÉRIO."""
        secao = "FAÇA SEU MELHOR NO MINISTÉRIO"
        sec = next((s for s in raw.get("sections", []) if s.get("section_name") == secao), None)
        if not sec:
            return []
        points = sec.get("points", [])
        if not points:
            return []
        iniciando = [pt for pt in points if "iniciando conversa" in pt.get("title", "").lower()]
        explicando = [pt for pt in points if "explicando" in pt.get("title", "").lower()]
        explicando += [pt for pt in points if pt not in explicando and any(k in pt.get("title", "").lower() for k in ["crenca", "crença"])]
        mapa: Dict[str, Dict] = {}
        if len(iniciando) >= 1:
            mapa["4"] = iniciando[0]
        if len(iniciando) >= 2:
            mapa["5"] = iniciando[1]
        elif len(iniciando) == 1 and len(points) > 1:
            for pt in points:
                if pt not in iniciando and pt not in explicando:
                    mapa["5"] = pt
                    break
            if "5" not in mapa and len(points) > 1:
                mapa["5"] = points[1]
        if explicando:
            mapa["6"] = explicando[0]
        elif len(points) >= 3:
            for pt in points:
                if pt not in iniciando and pt.get("title", "").lower() not in [v.get("title", "").lower() for v in mapa.values()]:
                    mapa["6"] = pt
                    break
        result: List[MeetingPart] = []
        for num in ("4", "5", "6"):
            pt = mapa.get(num)
            if not pt:
                continue
            info = PARTES_REUNIAO.get(num)
            if not info:
                continue
            title_text = f"{pt.get('number', '')}. {pt.get('title', '')}".strip()
            itens: List[Dict] = [{
                "text": title_text,
                "references": pt.get("references", []),
                "_is_point_title": True,
                "_point_number": pt.get('number', ''),
            }]
            for body_text in pt.get("body", []):
                itens.append({
                    "text": body_text,
                    "references": [],
                    "_is_point_body": True,
                    "_point_number": pt.get('number', ''),
                })
            result.append(MeetingPart(
                numero=num, nome=info["nome"], chave=info["chave"],
                secao=info["secao"], subparte=True, itens=itens
            ))
        return result

    def _extract_presidencia(self, raw: Dict) -> List[Dict]:
        """Extrai comentários iniciais e finais do artigo para a Presidência"""
        itens = []
        tema = raw.get("theme", "")
        titulo = raw.get("title", "")
        
        # Comentários iniciais - baseados no tema, criam expectativa, mencionam cântico
        itens.append({
            "text": f"Comentários iniciais (1 min) - Boas-vindas, tema da semana: {tema} ({titulo}). Criar expectativa sobre o que será analisado. Mencionar o cântico inicial e como ele se conecta com o tema que será considerado.",
            "references": []
        })
        itens.append({
            "text": f"Tema central: {tema} - Destacar pontos principais que serão analisados na reunião para chamar a atenção da assistência",
            "references": []
        })
        
        # Comentários finais - perguntas à assistência, Jeová, prática, destaque, anúncios em branco
        itens.append({
            "text": f"Comentários finais (3 min) - Perguntar à assistência: O que tiraram de proveito do que aprendemos hoje? Algo sobre Jeová que tocaram o coração? O que gostariam de colocar em prática? Algum comentário que chamou especial atenção?",
            "references": []
        })
        itens.append({
            "text": "Anúncios: [ESPAÇO PARA ANÚNCIOS DA SEMANA - PREENCHER MANUALMENTE]",
            "references": []
        })
        itens.append({
            "text": "Encorajamento final baseado no tema da semana e convite para oração de encerramento",
            "references": []
        })
        
        return itens

    def _resolve_refs(self, itens: List[Dict]) -> List[Dict]:
        resolved = []
        seen = set()
        # Cache por execução: evita re-fetch da mesma URL
        if not hasattr(self, "_ref_cache"):
            self._ref_cache = {}
        for item in itens:
            for ref in item.get("references", []):
                if isinstance(ref, dict):
                    url = ref.get("url")
                    label = ref.get("label")
                else:
                    url = ref
                    label = None
                if url and "/pc/" in url and url not in seen:
                    seen.add(url)
                    # Usa cache se já resolvido nesta execução
                    if url in self._ref_cache:
                        resolved.append(self._ref_cache[url])
                        continue
                    # Passa label para extração de parágrafo específico
                    result = ReferenceResolver.resolve_reference(url, ref_label=label)
                    self._ref_cache[url] = result
                    resolved.append(result)
        return resolved

    def _fetch_next_week_meta(self, year: int, week: int) -> tuple[str, str, str]:
        """Busca título/tema/leitura da próxima semana para criar expectativa nos comentários finais."""
        next_week = week + 1
        next_year = year
        # 52/53 semanas por ano — simplifica: se week==52 e next não existe, tenta year+1 w1
        candidates = [(next_year, next_week)]
        if week >= 52:
            candidates.append((year + 1, 1))
        last_err: Exception | None = None
        for y, w in candidates:
            try:
                week_url = WeekUrlBuilder.build_url(y, w)
                article_url = MeetingIndexParser.get_article_url(week_url)
                html = self._fetch(article_url)
                raw_next = ArticleParser.parse_article(html, y, w, article_url.split("/")[-1])
                return (
                    raw_next.get("title", ""),
                    raw_next.get("theme", ""),
                    raw_next.get("semana_meta", {}).get("leitura_biblica", raw_next.get("theme", "")),
                )
            except Exception as e:
                last_err = e
                continue
        if last_err:
            raise last_err
        return ("", "", "")

    def _select_part(self, parts: List[MeetingPart]) -> str:
        print("\nPartes disponíveis:")
        for p in parts:
            print(f"  {p.numero}. {p.nome}")
        while True:
            escolha = input("\nEscolha a parte (0-6): ").strip()
            if escolha in PARTES_REUNIAO:
                return escolha
            print("Inválido. Digite 0-6.")


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Preparação automática de partes da reunião")
    parser.add_argument("--year", type=int, help="Ano (padrão: atual)")
    parser.add_argument("--week", type=int, help="Semana (padrão: atual)")
    parser.add_argument("--parte", choices=["0","1","1b","2","3","4","5","6"], help="Número da parte (0=Presidência, 1=Tesouros, 1b=Joias)")
    parser.add_argument("--provider", choices=["auto","9router","gemini","groq","meta","openrouter","together","manual"], default="auto", help="Provedor de IA (padrão: auto; 9router=local http://localhost:20128)")
    parser.add_argument("--model", help="Modelo específico (opcional)")
    parser.add_argument("--api-key", help="API Key do provedor escolhido")
    args = parser.parse_args()

    # — modo single quando --parte é informado: executa uma vez e sai (comportamento anterior / CI)
    # — modo interativo quando --parte NÃO é informado: após concluir uma parte volta ao menu
    def _run_single(orch, year, week, parte):
        result = orch.run(year, week, parte)
        print("\n✅ CONCLUÍDO COM SUCESSO")
        print(f"Parte: {result['meta']['parte']}")
        print(f"Discurso: {len(result['discurso_gerado'])} caracteres")
        if result.get("pdf_file"):
            print(f"PDF: {result['pdf_file']}")
        return result

    try:
        # Verificar conectividade básica
        print("[PRÉ-CHECK] Testando conectividade...")
        try:
            requests.head("https://wol.jw.org/pt/wol", timeout=5)
            print("[OK] Conexão com jw.org verificada")
        except requests.exceptions.Timeout:
            print("[AVISO] jw.org respondendo lentamente - pode haver timeout")
        except requests.exceptions.ConnectionError:
            print("[ERRO] Impossível conectar a jw.org. Verifique sua internet.")
            sys.exit(1)

        orch = Orchestrator(api_key=args.api_key, provider=args.provider, model=args.model)

        # Single-shot: --parte informado → executa uma vez e encerra
        if args.parte is not None:
            _run_single(orch, args.year, args.week, args.parte)
            return

        # Loop interativo: sem --parte → após cada parte volta ao menu de partes
        year = args.year
        week = args.week
        while True:
            try:
                result = orch.run(year, week, None)
            except KeyboardInterrupt:
                print("\n\n❌ OPERAÇÃO CANCELADA PELO USUÁRIO", file=sys.stderr)
                sys.exit(130)
            except SystemExit:
                raise
            except Exception as e:
                import traceback
                print(f"\n❌ ERRO: {e}", file=sys.stderr)
                print("\n" + "="*60, file=sys.stderr)
                print("DETALHES DO ERRO:", file=sys.stderr)
                print("="*60, file=sys.stderr)
                traceback.print_exc(file=sys.stderr)
                print("="*60, file=sys.stderr)
                # Volta ao menu para tentar outra parte em vez de encerrar
                try:
                    resp = input("\nDeseja tentar novamente? (s/n): ").strip().lower()
                except (EOFError, KeyboardInterrupt):
                    sys.exit(1)
                if resp not in ("s", "sim", "y", "yes"):
                    sys.exit(1)
                continue

            print("\n✅ CONCLUÍDO COM SUCESSO")
            print(f"Parte: {result['meta']['parte']}")
            print(f"Discurso: {len(result['discurso_gerado'])} caracteres")
            if result.get("pdf_file"):
                print(f"PDF: {result['pdf_file']}")

            # Atualiza year/week efetivos (quando vieram como None no primeiro ciclo)
            try:
                year = result["meta"]["year"]
                week = result["meta"]["week"]
            except Exception:
                pass

            # Pergunta se deseja preparar outra parte da MESMA semana
            try:
                continuar = input("\nDeseja preparar outra parte? (s/n): ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                print("\n\n❌ OPERAÇÃO CANCELADA PELO USUÁRIO", file=sys.stderr)
                sys.exit(130)
            if continuar not in ("s", "sim", "y", "yes"):
                print("\nEncerrando. Até logo!")
                break
            print("\n— Voltando ao menu de partes disponíveis —\n")

    except KeyboardInterrupt:
        print("\n\n❌ OPERAÇÃO CANCELADA PELO USUÁRIO", file=sys.stderr)
        sys.exit(130)
    except SystemExit:
        raise
    except Exception as e:
        import traceback
        print(f"\n❌ ERRO: {e}", file=sys.stderr)
        print("\n" + "="*60, file=sys.stderr)
        print("DETALHES DO ERRO:", file=sys.stderr)
        print("="*60, file=sys.stderr)
        traceback.print_exc(file=sys.stderr)
        print("="*60, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()