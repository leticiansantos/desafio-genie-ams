"""Gera a configuração do Desafio Genie ArcelorMittal Sistemas (AMS): areas.json (cliente, catálogo ams_desafio_genie) e areas-teste.json
(teste interno, só quando o catálogo de teste é passado). Uso: python3 -I ams/gerar_config_ams.py [catálogo de teste]

A ArcelorMittal Sistemas ainda não fez workshop com as áreas de negócio: não há casos (sem casos.json) nem dados de área no lake.
Todas as áreas começam pelo "ArcelorMittal em números" (dados públicos), pela planilha e pelo SharePoint, e pedem o workshop
da área no app ("Quero um workshop para a minha área"). O app oferece português e inglês; o espanhol fica só no arquivo.
O bloco "banca" é o painel do pitch com a persona (Raquel Pitella, CIO): só o nome, o estilo e os textos; a foto vem de BANCA_AVATAR.
"""
import json, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
T = lambda pt, en, es: {"pt": pt, "en": en, "es": es}

MARCA = {
    "empresa": "ArcelorMittal Sistemas",
    # Business unit whose logo is shown beside the program logo (MARCA_LOGO_UNIDADE, ams/marca-unidade.png).
    "unidade": "ArcelorMittal Sistemas",
    "agente": T("ArcelorMittal em números", "ArcelorMittal in numbers", "ArcelorMittal en números"),
    "fonte": T("resultados do 3T26, Annual Report 2025, Relatório de Sustentabilidade 2025 e informações públicas da ArcelorMittal Sistemas",
               "3Q26 results, 2025 Annual Report, 2025 Sustainability Report and public information of ArcelorMittal Sistemas",
               "resultados del 3T26, Annual Report 2025, Informe de Sostenibilidad 2025 e información pública de ArcelorMittal Sistemas"),
    "fonte_curta": T("site e relatórios oficiais", "website and official reports", "sitio e informes oficiales"),
    "temas_agente": T("vendas, EBITDA, produção e expedição de aço do segmento Brasil e do grupo, unidades por segmento, segurança, clima, a ArcelorMittal Sistemas e as áreas do desafio",
                      "sales, EBITDA, steel production and shipments of the Brazil segment and the group, units by segment, safety, climate, ArcelorMittal Sistemas and the challenge areas",
                      "ventas, EBITDA, producción y despachos de acero del segmento Brasil y del grupo, unidades por segmento, seguridad, clima, ArcelorMittal Sistemas y las áreas del desafío"),
    "programa": None,
    # The panel of the pitch: a persona (the style of the CIO) played by the AI panel, never the person. The picture comes from BANCA_AVATAR.
    "banca": {
        "nome": "Raquel Pitella",
        "titulo": T("Pitch com a Raquel · treino com IA", "Pitch with Raquel · AI practice", "Pitch con Raquel · práctica con IA"),
        "descricao": T("Treino com IA no estilo da CIO da ArcelorMittal Sistemas. A banca questiona a proposta ponto a ponto: prepare-se para as perguntas difíceis.",
                       "AI practice in the style of the CIO of ArcelorMittal Sistemas. The panel challenges the proposal point by point: get ready for tough questions.",
                       "Práctica con IA al estilo de la CIO de ArcelorMittal Sistemas. El panel cuestiona la propuesta punto por punto: prepárate para las preguntas difíciles."),
        "estilo": "No estilo do Pitch da Raquel Pitella, CIO da ArcelorMittal Sistemas: questione a proposta ponto a ponto, como advogada do diabo, e no feedback pergunte pela dor do negócio, pelo que falta para avançar (recapacitação e recursos) e por como o caso leva à transformação com IA. Seja direta e construtiva.",
        "abertura": T("Olá! Este é o treino com IA no estilo do Pitch da Raquel. Você tem cinco minutos e eu não vou interromper. Qual é o caso que você vai apresentar e qual dor ele resolve? Pode começar.",
                      "Hello! This is the AI practice in the style of Raquel's Pitch. You have five minutes and I won't interrupt. Which case will you present and which pain does it solve? Go ahead.",
                      "¡Hola! Esta es la práctica con IA al estilo del Pitch de Raquel. Tienes cinco minutos y no voy a interrumpir. ¿Qué caso vas a presentar y qué dolor resuelve? Puedes empezar."),
        "encerramento": T("Tempo encerrado. A banca de IA já está avaliando o seu pitch.", "Time is up. The AI panel is already scoring your pitch.", "Se acabó el tiempo. El panel de IA ya está evaluando tu pitch."),
        "aviso": T("Treino com IA no estilo do Pitch da Raquel: quem dá a nota é a banca de IA, não a Raquel, e a voz é sintética.",
                   "AI practice in the style of Raquel's Pitch: the score comes from the AI panel, not from Raquel, and the voice is synthetic.",
                   "Práctica con IA al estilo del Pitch de Raquel: la nota la da el panel de IA, no Raquel, y la voz es sintética."),
    },
}

AREAS = [  # (name): no area has data in the lake yet
    "Service Desk", "Sistemas SAP", "Infraestrutura e Cloud", "Segurança da Informação", "Dados e Analytics",
    "Desenvolvimento e Projetos", "Governança e Contratos", "Financeiro e Controladoria", "Pessoas e RH",
]
ident = lambda s: "".join(c if c.isalnum() else "_" for c in s.lower().translate(str.maketrans("áàâãéêíóôõúç", "aaaaeeiooouc"))).strip("_").replace("__", "_")[:40].rstrip("_")
GERAIS = [
    T("No ArcelorMittal em números, quais foram as vendas, o EBITDA e a expedição de aço do segmento Brasil no 3T26, comparados com o 3T25?",
      "In ArcelorMittal in numbers, what were sales, EBITDA and steel shipments of the Brazil segment in 3Q26, compared with 3Q25?",
      "En ArcelorMittal en números, ¿cuáles fueron las ventas, el EBITDA y los despachos de acero del segmento Brasil en el 3T26, comparados con el 3T25?"),
    T("No ArcelorMittal em números, como evoluiu o EBITDA por tonelada do Brasil e do grupo do 3T25 ao 3T26?",
      "In ArcelorMittal in numbers, how has EBITDA per tonne of Brazil and the group evolved from 3Q25 to 3Q26?",
      "En ArcelorMittal en números, ¿cómo evolucionó el EBITDA por tonelada de Brasil y del grupo del 3T25 al 3T26?"),
    T("No ArcelorMittal em números, quais são as unidades no Brasil por segmento e o que cada uma produz?",
      "In ArcelorMittal in numbers, what are the units in Brazil by segment and what does each one produce?",
      "En ArcelorMittal en números, ¿cuáles son las unidades en Brasil por segmento y qué produce cada una?"),
    T("No ArcelorMittal em números, o que a ArcelorMittal Sistemas faz e quais empresas do grupo ela atende?",
      "In ArcelorMittal in numbers, what does ArcelorMittal Sistemas do and which companies of the group does it serve?",
      "En ArcelorMittal en números, ¿qué hace ArcelorMittal Sistemas y qué empresas del grupo atiende?"),
    T("No glossário de áreas da ArcelorMittal Sistemas, o que a minha área faz e que perguntas ela poderá fazer ao Genie?",
      "In the ArcelorMittal Sistemas area glossary, what does my area do and what questions will it be able to ask Genie?",
      "En el glosario de áreas de ArcelorMittal Sistemas, ¿qué hace mi área y qué preguntas podrá hacerle a Genie?")]
AGENTE = [
    T("Compare vendas, EBITDA, produção de aço bruto e preço médio do segmento Brasil no 9M26 contra o 9M25 e explique as variações.",
      "Compare sales, EBITDA, crude steel production and average selling price of the Brazil segment in 9M26 versus 9M25 and explain the changes.",
      "Compara ventas, EBITDA, producción de acero bruto y precio medio del segmento Brasil en el 9M26 frente al 9M25 y explica las variaciones."),
    T("Monte um resumo executivo do 3T26 da ArcelorMittal: resultado do Brasil e do grupo, segurança e destaques de investimento no Brasil.",
      "Prepare an executive summary of ArcelorMittal's 3Q26: Brazil and group results, safety and investment highlights in Brazil.",
      "Prepara un resumen ejecutivo del 3T26 de ArcelorMittal: resultado de Brasil y del grupo, seguridad y destacados de inversión en Brasil."),
    T("Quais são as metas de segurança e de clima, e onde a ArcelorMittal Brasil está hoje em cada uma?",
      "What are the safety and climate goals, and where is ArcelorMittal Brazil today on each one?",
      "¿Cuáles son las metas de seguridad y de clima, y dónde está hoy ArcelorMittal Brasil en cada una?"),
    T("Quais perguntas cada área da ArcelorMittal Sistemas poderá fazer ao Genie depois do workshop, e por onde cada uma pode começar hoje?",
      "Which questions will each ArcelorMittal Sistemas area be able to ask Genie after its workshop, and where can each one start today?",
      "¿Qué preguntas podrá hacer cada área de ArcelorMittal Sistemas a Genie después del taller, y por dónde puede empezar cada una hoy?")]


def areas(catalogo, planilhas, teste=False):
    return {"_sobre": "Áreas do Desafio Genie ArcelorMittal Sistemas (07/12/2026). Nenhuma área tem dados no lake ainda (sem workshop com a Databricks): todas usam o ArcelorMittal em números, a planilha e o SharePoint. Nomes dos schemas são PROPOSTA a confirmar com a ArcelorMittal.",
            "marca": MARCA, "catalogo_geral": f"{catalogo}.{'ws_ams_geral' if teste else 'ams_geral'}",
            "perguntas_gerais": GERAIS, "perguntas_agente": AGENTE, "schema_planilhas_padrao": planilhas(None),
            "areas": [{"nome": n, "workshop": None, "schemas_dados": [], "schema_planilhas": planilhas(n), "perguntas": []} for n in AREAS]}


def gravar(nome, obj):
    with open(os.path.join(AQUI, nome), "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)


gravar("areas.json", areas("ams_desafio_genie", lambda n: f"ams_desafio_genie.planilhas_{ident(n)}" if n else "ams_desafio_genie.planilhas_outras"))
# Internal test install (public data only): the catalog comes as an argument, so no internal name ships in the package.
if len(sys.argv) > 1:
    cat = sys.argv[1]
    gravar("areas-teste.json", areas(cat, lambda n: f"{cat}.ws_planilhas", teste=True))
print("ok", len(AREAS), "áreas, sem casos")
