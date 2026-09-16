import json

class PromptBuilder:
    @staticmethod
    def build_prompt_discurso(dados_filtrados, parte_selecionada):
        """
        Constrói prompt para IA preparar discurso da parte selecionada.
        Usa apenas fontes jw.org, linguagem simples e modelo S38.
        """
        tema = dados_filtrados.get("tema_semana", "")
        titulo = dados_filtrados.get("title", "")
        
        parte_info = {
            "1": {"nome": "Tesouros da Palavra de Deus", "tipo": "discurso"},
            "2": {"nome": "Faça Seu Melhor no Ministerio", "tipo": "ministerio"},
            "3": {"nome": "Nossa Vida Cristã", "tipo": "conteudo"},
            "4": {"nome": "Iniciando conversas", "tipo": "subparte"},
            "5": {"nome": "Iniciando conversas", "tipo": "subparte2"},
            "6": {"nome": "Explicando suas crenças", "tipo": "crenças"},
        }
        
        parte_nome = parte_info.get(parte_selecionada, {}).get("nome", "Parte da reunião")
        parte_tipo = parte_info.get(parte_selecionada, {}).get("tipo", "discurso")
        
        sections = dados_filtrados.get("sections", [])
        textos = []
        for section in sections:
            for item in section.get("items", []):
                texto = item.get("text", "")
                if texto:
                    textos.append(texto)
        
        # Build prompt string
        prompt = "PREPARAR UM DISCURSO para a reunião 'Nossa Vida e Ministério Cristão'.\n\n"
        prompt_lines = [
            "CONTEXTO:",
            "- Período: " + titulo,
            "- Tema: " + tema,
            "- Parte selecionada: " + parte_nome,
            "",
            "INSTRUÇÕES CRÍTICAS:",
            "1. LINGUAGEM SIMPLES: Use palavras de fácil compreensão. Evite termos difíceis ou complexos. ",
            "Pense em um ouvinte de primeira vez na reunião.",
            "",
            "2. FONTES APENAS JW.ORG: Todo o conteúdo deve vir exclusivamente do site jw.org ou da apostila da semana.",
            "NUNCA use informações de outros sites, livros ou fontes externas.",
            "",
            "3. MODELO S38 (não copie texto): Estruture o discurso seguindo o padrão do s 38 do manual, ",
            "mas NÃO copie textos diretos do s 38. Use-o apenas como modelo de formatação e organização.",
            "O discurso deve ter:",
            "- Introdução (1 min): Apresentação do tema de forma simples",
            "- Desenvolvimento (8 min): 2-3 pontos principais com textos bíblicos",
            "- Conclusão (2 min): Recapitulação e aplicação prática",
            "",
            "4. USAR IMAGENS DA APÓSTILA: A apostila da semana contém imagens/ilustrações. Use-as como referência ",
            "para destacar pontos importantes, mas descreva-as em palavras simples, não copie a descrição da imagem.",
            "",
            "5. CONTEÚDO DA PARTE SELECIONADA (USE APenas ISTO):",
            "Apenas o conteúdo da parte " + parte_nome + " da reunião da semana.",
            "",
            "6. TEXTO BASE:",
            "- Use textos bíblicos referenciados na parte selecionada",
            "- Não invente novos textos ou referências",
            "",
            "7. ESTRUTURA DO DISCURSO:",
            "A) ABERTURA (aproximadamente 1 minuto):",
            "- Saudação inicial",
            "- Apresentação do tema da semana de forma simples",
            "- Conexão com a vida cotidiana dos presentes",
            "",
            "b) DESENVOLVIMENTO (aproximadamente 8 minutos):",
            "- Ponto 1 (aproximadamente 3 min): Texto bíblico principal e explicação simples",
            "- Ponto 2 (aproximadamente 3 min): Segundo ponto ou aplicação prática",
            "- Ponto 3 (aproximadamente 2 min): Terceiro ponto ou conclusão parcial",
            "",
            "c) CONCLUSÃO (aproximadamente 2 minutos):",
            "- Recapitulação dos pontos principais",
            "- Mensagem de encorajamento ou aplicação prática",
            "- Convite para estudo posterior ou reflexão",
            "",
            "5. CONTEÚDO DA PARTE SELECIONADA (USE APenas ISTO):",
            "",
        ]
        
        prompt_lines.append("PARTE: " + parte_nome)
        prompt_lines.append("TÍTULO: " + titulo)
        prompt_lines.append("TEMA: " + tema)
        
        for texto in textos:
            prompt_lines.append("- " + texto)
        
        prompt_lines.append("")
        prompt_lines.append("---")
        prompt_lines.append("INSTRUÇÕES FINAIS PARA O DISCURSO:")
        prompt_lines.append("1. Escreva um discurso coerente e organizado, seguindo a estrutura acima.")
        prompt_lines.append("2. Use linguagem simples e direta em todos os momentos.")
        prompt_lines.append("3. Cite apenas textos que aparecem na apostila da semana ou no site jw.org. ")
        prompt_lines.append("4. As imagens da apostila devem ser usadas como referência visual, descritas em palavras simples. ")
        prompt_lines.append("5. O discurso deve ter aproximadamente 11 minutos no total (1 min introdução + 8 min desenvolvimento + 2 min conclusão). ")
        prompt_lines.append("6. Termine com uma mensagem de encorajamento ou reflexão final baseada no tema da semana. ")
        prompt_lines.append("")
        prompt_lines.append("REMEMBER: Apenas conteúdo do site jw.org ou da apostila da semana. Não inclua nenhuma informação de outras fontes.")
        
        prompt = "\n".join(prompt_lines)
        return prompt