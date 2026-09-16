import ast

# Test minimal code
code = '''
class JoiasTemplate:
    def build_prompt(self, ctx):
        linhas = []
        linhas.extend([
            "",
            "=== PERGUNTA 2 (FIXA - SEMPRE) ===",
            "PERGUNTA: Que joias espirituais voce encontrou na leitura da Biblia desta semana?",
            "RESPOSTA: Incentive compartilhamento.",
            "",
            "=== INSTRUCOES ESPECIFICAS JOIAS ===",
            "1. FORMATO: Pergunta -> Pausa -> Resposta orientada -> Proxima pergunta.",
            "2. PERGUNTA 1: Use APENAS texto biblico + publicacao da semana. Nao invente.",
            "3. PERGUNTA 2: SEMPRE a mesma. Pausa para respostas da assistencia.",
            "4. Use publicacoes indicadas (ex: w07 15/3 11 Sec. 4) para fundamentar.",
            "4. Linguagem simples, direta, incentivadora. Nao adicione perguntas extras.",
            "5. Total ~10 min. Termine incentivando leitura da Biblia na semana.",
            "",
            "=== SAIDA OBRIGATORIA ===",
            "Produza: Pergunta 1 -> Resposta orientada -> Pergunta 2 -> Convite a respostas.",
            "Formato: Texto pronto para conduzir o estudo.",
        ])
        
        if ctx.referencias_resolvidas:
            linhas.append("")
            linhas.append("test")
        
        return "\n".join(linhas)
'''

try:
    ast.parse(code)
    print('Isolated function: OK')
except SyntaxError as e:
    print(f'Error: {e}')