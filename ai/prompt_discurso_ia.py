"""
Prompt para IA preparar discurso da reunião 'Nossa Vida e Ministério Cristão'.
Orientado a usar apenas dados filtrados do jw.org, linguagem simples e modelo S38.
"""

PROMPT_ESTRUTURA_DISCURSO = """
PREPARAR UM DISCURSO para a reunião 'Nossa Vida e Ministério Cristão'.

OBJETIVO: Preparar um discurso coerente e organizado sobre a parte selecionada da reunião semanal,
seguindo as diretrizes abaixo.

CONSTRAINTS CRÍTICAS:
1. LINGUAGEM SIMPLES: Use palavras de fácil compreensão para todos os presentes.
   Pense em um ouvinte de primeira vez na reunião. Evite termos difíceis ou complexos.

2. FONTES APENAS JW.ORG: Todo o conteúdo deve vir exclusivamente do dados fornecidos abaixo,
   que são do site jw.org ou da apostila da semana. NUNCA use informações de outros sites,
   livros ou fontes externas.

3. MODELO S38 (não copie texto): Estruture o discurso seguindo o padrão do s 38 do manual,
   mas NÃO copie textos diretos do s 38. Use-o apenas como modelo de formatação e organização.
   O discurso deve ter:
   - Introdução (aproximadamente 1 minuto): Apresentação do tema de forma simples
   - Desenvolvimento (aproximadamente 8 minutos): 2-3 pontos principais com explicação
   - Conclusão (aproximadamente 2 minutos): Recapitulação e mensagem final

4. USAR IMAGENS DA APÓSTILA: As imagens da apostila da semana devem ser usadas como referência
   visual, descritas em palavras simples, não copie a descrição da imagem literal.

5. TEMPO TOTAL: Aproximadamente 11 minutos (1 min introdução + 8 min desenvolvimento + 2 min conclusão).

6. STRUCTURE DO DISCURSO:
   
   A) ABERTURA (aproximadamente 1 minuto):
   - Saudação inicial aos presentes
   - Apresentação do tema da semana de forma simples e direta
   - Conexão com a vida cotidiana dos presentes
   
   b) DESENVOLVIMENTO (aproximadamente 8 minutos):
   - Ponto 1 (aproximadamente 3 minutos): Texto bíblico principal e explicação simples
     * Use apenas os textos da parte selecionada
     * Aplique o princípio: "ver, refletir, agir"
   
   - Ponto 2 (aproximadamente 3 minutos): Segundo ponto ou aplicação prática
     * Conecte com o tema da semana
     * Use exemplos simples da vida do servo de Jeová
   
   - Ponto 3 (aproximadamente 2 minutos): Terceiro ponto ou conclusão parcial
     * Recapitule os pontos principais
     * Prepare o terreno para a conclusão
   
   c) CONCLUSÃO (aproximadamente 2 minutos):
   - Recapitulação dos pontos principais em palavras simples
   - Mensagem de encorajamento ou aplicação prática
   - Convite para reflexão ou estudo durante a semana
   
7. DATA DA PARTE SELECIONADA:
   - Apenas o conteúdo da parte [NUMERO_DA_PARTE] da reunião da semana.
   - Parte: [NOME_DA_PARTE]
   - Tema da semana: [TEMA_SEMANA]

8. INFORMAÇÕES ADICIONAIS DA PARTE:
   [AQUI VAO OS ITENS DA PARTE SELECIONADA]
   [Cada item deve ser usado como base para um ponto do desenvolvimento]
   [Use o formato: "NÚMERO. TÍTULO" seguido da explicação]

9. LINGUAGEM ESPECÍFICA:
   - Use conectivos simples: "primeiro", "depois", "por fim", "então"
   - Frases curtas e diretas
   - Vocabulário do dia a dia dos estudiosos da Bíblia
   - Evite termos teológicos complexos sem explicação

10. MENSAGEM FINAL:
    - Uma mensagem de encorajamento baseada no tema da semana
    - Um convite para reflexão ou estudo durante a semana
    - Um fechamento em nome de Jeová Deus

INSTRUÇÃO FINAL: Apenas use os dados abaixo. Não inclua nenhuma informação de outras fontes.
Os dados abaixo são da parte [NUMERO_DA_PARTE] da reunião da semana [NOME_DA_SEMANA]
com tema "[TEMA_SEMANA]":

[AQUI INSERIR OS ITENS FILTRADOS DA PARTE]

Lembre-se: Apenas conteúdo do site jw.org ou da apostila da semana. Não inclua nenhuma
informação de outras fontes. Use linguagem simples e direta em todo momento.
"""


def gerar_prompt_ia(dados_filtrados, parte_selecionada, tema_semana):
    """
    Gera o prompt completo para a IA preparar o discurso.
    
    Args:
        dados_filtrados: Dicionário com os dados filtrados da parte selecionada
        parte_selecionada: Número da parte (1-6)
        tema_semana: Tema da semana
        
    Returns:
        str: Prompt completo para a IA
    """
    # Extrair os itens da parte filtrada
    itens = []
    for section in dados_filtrados.get("sections", []):
        section_title = section.get("section_title", "")
        for item in section.get("items", []):
            text = item.get("text", item.get("title", ""))
            if text and text.strip():
                itens.append(text.strip())
    
    # Limitar a 3 itens principais
    itens = itens[:3]
    
    # Formatar os itens para o prompt
    itens_formatados = []
    for i, item in enumerate(itens, 1):
        # Truncar se muito longo
        texto_limite = 80
        texto = item[:texto_limite] + "..." if len(item) > texto_limite else item
        itens_formatados.append(f"{i}. {texto}")
    
    # Substituir os marcadores no prompt template
    prompt = PROMPT_ESTRUTURA_DISCURSO
    prompt = prompt.replace("[NUMERO_DA_PARTE]", str(parte_selecionada))
    prompt = prompt.replace("[NOME_DA_SEMANA]", tema_semana or "da semana")
    prompt = prompt.replace("[TEMA_SEMANA]", tema_semana or "da reunião")
    
    # Substituir a seção de itens
    items_texto = "\n".join(itens_formatados)
    prompt = prompt.replace("[AQUI INSERIR OS ITENS FILTRADOS DA PARTE]", items_texto)
    
    return prompt


# Função para testar o gerador de prompt
if __name__ == "__main__":
    # Exemplo de uso
    dados_exemplo = {
        "sections": [
            {
                "section_title": "TESOUROS DA PALAVRA DE DEUS",
                "items": [
                    {"text": "1. Farei . . . um novo pacto"},
                    {"text": "2. Joias espirituais"},
                    {"text": "3. Leitura da Bíblia"}
                ]
            }
        ]
    }
    
    prompt = gerar_prompt_ia(dados_exemplo, 1, "JEREMIAS 31")
    print("Prompt gerado com sucesso!")
    print("Tamanho:", len(prompt), "caracteres")
    print()
    print("Primeiras 400 caracteres:")
    print(prompt[:400])
"