"""Catálogo "ArcelorMittal em números" (schema ams_geral) com informações PÚBLICAS e oficiais da ArcelorMittal, das mais recentes
publicadas, para quem ainda não tem dados de área no lake.

Fontes (em ams/ams-geral/fontes/, com a data de publicação no nome; lista e links em ../fontes.md):
- 3Q26 earnings release do grupo (corporate.arcelormittal.com, 05/11/2026): segmento Brasil e grupo, 3T26, 2T26, 3T25, 9M26 e 9M25.
- Annual Report 2025 e Fact Book 2025 do grupo: números anuais do segmento Brasil e do grupo, unidades e produção por unidade.
- Relatório de Sustentabilidade 2025 da ArcelorMittal Brasil: segurança, clima, pessoas e destaques.
- Site brasil.arcelormittal.com (Quem somos, Nossos negócios, Operações): segmentos, unidades e números institucionais.
Os números foram extraídos para fontes/dados.json (cada linha com a fonte e a página) e conferidos contra os PDFs.

Uso: python3 -I gerar_ams_geral.py <catalogo.schema> > ams-geral.sql
Quando sair um trimestre novo: baixe o release novo para fontes/, atualize dados.json e gere de novo.
"""
import json, math, os, re, sys

FQ = sys.argv[1] if len(sys.argv) > 1 else "ams_desafio_genie.ams_geral"
AQUI = os.path.dirname(os.path.abspath(__file__))
D = json.load(open(os.path.join(AQUI, "fontes", "dados.json"), encoding="utf-8"))

# dados.json was typed without some accents: restore them in the texts shown to people.
ACENTOS = {
    "aco": "aço", "acos": "aços", "Aco": "Aço", "Acos": "Aços", "Producao": "Produção", "producao": "produção", "Expedicao": "Expedição", "expedicao": "expedição",
    "liquida": "líquida", "liquido": "líquido", "Divida": "Dívida", "divida": "dívida", "periodo": "período", "Preco": "Preço", "preco": "preço",
    "medio": "médio", "minerio": "minério", "Minerio": "Minério", "atribuivel": "atribuível", "Depreciacao": "Depreciação", "Mineracao": "Mineração",
    "mineracao": "mineração", "Tubarao": "Tubarão", "Vitoria": "Vitória", "Pecem": "Pecém", "Sao": "São", "Joao": "João", "Sabara": "Sabará",
    "Nao": "Não", "nao": "não", "informada": "informada", "operacoes": "operações", "Operacoes": "Operações", "importacao": "importação", "Operacao": "Operação", "operacao": "operação", "unidades": "unidades",
    "logisticos": "logísticos", "logistico": "logístico", "distribuicao": "distribuição", "eolico": "eólico", "eolica": "eólica", "eolicas": "eólicas",
    "energia": "energia", "renovavel": "renovável", "Renovavel": "Renovável", "carvao": "carvão", "Carvao": "Carvão", "vergalhoes": "vergalhões",
    "trelicas": "treliças", "cantoneiras": "cantoneiras", "emissoes": "emissões", "Emissoes": "Emissões", "reducao": "redução", "Reducao": "Redução",
    "Lesoes": "Lesões", "lesoes": "lesões", "Fatalidades": "Fatalidades", "fatalidade": "fatalidade", "ate": "até", "Ambicao": "Ambição", "liquidas": "líquidas",
    "Autossuficiencia": "Autossuficiência", "Media": "Média", "media": "média", "setor": "setor", "relatorio": "relatório", "Relatorio": "Relatório",
    "Certificacao": "Certificação", "certificacao": "certificação", "historia": "história", "apos": "após", "auditorias": "auditorias",
    "Participacao": "Participação", "participacao": "participação", "nacional": "nacional", "Fundacao": "Fundação", "ultimos": "últimos", "bilhoes": "bilhões",
    "milhoes": "milhões", "Importacoes": "Importações", "importacoes": "importações", "Investimentos": "Investimentos", "aprovacao": "aprovação",
    "expansao": "expansão", "Descarbonizacao": "Descarbonização", "Reconhecimento": "Reconhecimento", "Seguranca": "Segurança", "Mercado": "Mercado",
    "Prejuizo": "Prejuízo", "economia": "economia", "divulgados": "divulgados", "estimativa": "estimativa", "afirmacao": "afirmação", "institucional": "institucional",
    "pagina": "página", "modificacao": "modificação", "impressa": "impressa", "grafico": "gráfico", "pais": "país", "Varias": "Várias", "ceu": "céu",
    "Mina do Andrade": "Mina do Andrade", "Unidade": "Unidade", "unidade": "unidade", "contratados": "contratados", "proprios": "próprios", "Grupo": "Grupo",
    "relacionadas": "relacionadas", "Meta": "Meta", "conquistado": "conquistado", "Conquistado": "Conquistado", "Fornecedores": "Fornecedores", "metalicos": "metálicos",
    "Capacidade": "Capacidade", "instalada": "instalada", "Somarao": "Somarão", "projetos": "projetos", "solares": "solares", "Estados": "Estados",
    "industriais": "industriais", "comerciais": "comerciais", "ano": "ano", "Belo Horizonte": "Belo Horizonte", "fase": "fase", "Juiz de Fora": "Juiz de Fora",
    "Lancamento": "Lançamento", "Pecas": "Peças", "cativo": "cativo", "Expedicao total": "Expedição total", "eucalipto": "eucalipto", "Demanda": "Demanda",
    "melhora": "melhora", "compensou": "compensou", "quedas": "quedas", "Solucoes": "Soluções", "Ucrania": "Ucrânia", "baixa": "baixa", "ja": "já",
    "pellet": "pellet", "minerio de ferro": "minério de ferro", "Pecem.": "Pecém.", "possivel": "possível", "acionistas": "acionistas", "pais.": "país.",
}
PAL = re.compile(r"\b(" + "|".join(sorted((re.escape(k) for k, v in ACENTOS.items() if k != v and " " not in k), key=len, reverse=True)) + r")\b")
ac = lambda s: PAL.sub(lambda m: ACENTOS[m.group(1)], s) if isinstance(s, str) else s

q = lambda v: "NULL" if v is None or (isinstance(v, float) and not math.isfinite(v)) else (repr(round(v, 4)) if isinstance(v, float) else str(v) if isinstance(v, int) else "'" + str(v).replace("\\", "\\\\").replace("'", "''") + "'")
out = [f"CREATE SCHEMA IF NOT EXISTS {FQ} COMMENT {q('ArcelorMittal em números: dados públicos e oficiais da ArcelorMittal (resultados do 3T26, Annual Report e Fact Book 2025, Relatório de Sustentabilidade 2025 da ArcelorMittal Brasil e site brasil.arcelormittal.com) e o glossário das áreas do Desafio Genie.')}"]


def tabela(nome, com, cols, linhas):
    out.append(f"CREATE OR REPLACE TABLE {FQ}.{nome} ({', '.join(f'{c} {t} COMMENT {q(d)}' for c, t, d in cols)}) COMMENT {q(com)}")
    if linhas:  # an empty table is created too (the agent may name it before its data comes)
        out.append(f"INSERT INTO {FQ}.{nome} VALUES " + ", ".join("(" + ", ".join(q(ac(v)) for v in l) + ")" for l in linhas))


# ---------- 1. Quarterly results: Brazil segment and group (3Q26 earnings release), plus the 2025 year ----------
# Chronological order for charts (dados.json uses 1 = latest quarter).
ORDEM = {"3T25": 1, "9M25": 1, "Ano 2025": 2, "2T26": 3, "3T26": 4, "9M26": 4}
SIGLA = {"Brasil": "BR", "Grupo": "GRUPO"}
linhas = [(r["periodo"], ORDEM[r["periodo"]], r["segmento"], SIGLA[r["segmento"]], r["indicador"], r["unidade"], float(r["valor"]), r["fonte"])
          for r in D["trimestral"] + D["anual"]]
tabela("indicadores_trimestrais",
       "Resultados da ArcelorMittal por período: segmento Brasil (sigla BR) e grupo (sigla GRUPO). Valores em dólares (US$ milhões) e mil toneladas, como publicados pelo grupo. "
       "Atenção: o segmento Brasil do grupo inclui também as operações na Argentina, na Costa Rica e na Venezuela. Períodos: trimestres (3T25, 2T26, 3T26), acumulados de 9 meses (9M25, 9M26) e o ano de 2025 (Ano 2025). "
       "Fontes: 3Q26 earnings release (05/11/2026), Annual Report 2025 e Fact Book 2025.",
       [("periodo", "STRING", "Trimestre (3T25, 2T26, 3T26), acumulado (9M25, 9M26) ou ano (Ano 2025)"), ("ordem", "INT", "Ordem cronológica para gráficos (compare 9M26 com 9M25 e 3T26 com 3T25)"),
        ("segmento", "STRING", "Brasil (segmento Brasil do grupo) ou Grupo (ArcelorMittal consolidado)"), ("sigla", "STRING", "BR ou GRUPO. Use esta coluna para filtrar."),
        ("indicador", "STRING", "Nome do indicador em português: Receita líquida (vendas), EBITDA, EBITDA por tonelada, Resultado operacional, Produção de aço bruto, Expedição total de aço, Expedição de aços planos, Expedição de aços longos, Preço médio de venda do aço, Investimentos (capex), Lucro líquido..."),
        ("unidade", "STRING", "Unidade do valor: US$ milhões, mil t ou US$/t"), ("valor", "DOUBLE", "Valor do indicador"), ("fonte", "STRING", "Documento oficial, data de publicação e página")],
       linhas)

# ---------- 2. Units by segment in Brazil ----------
tabela("operacoes_por_segmento", "Unidades da ArcelorMittal no Brasil por segmento (Aços Planos, Aços Longos, Mineração, BioFlorestas e Renováveis). "
       "Capacidade por unidade não é publicada: quando há número, é a produção de 2025 do Fact Book ou o texto do site. Fontes: Fact Book 2025 e site brasil.arcelormittal.com.",
       [("segmento", "STRING", "Segmento de negócio no Brasil"), ("unidade", "STRING", "Unidade ou empresa"), ("cidade", "STRING", "Cidade"), ("uf", "STRING", "Estado"),
        ("produtos", "STRING", "Produtos e tipo de usina"), ("capacidade", "STRING", "Produção ou capacidade, com a unidade (texto)"), ("fonte", "STRING", "Fonte")],
       [(r["segmento"], r["unidade"], r["cidade"], r["uf"], r["produtos"], r["capacidade"], r["fonte"]) for r in D["operacoes"]])

# ---------- 3. Company facts, ESG and highlights ----------
tabela("empresa", "Números institucionais da ArcelorMittal Brasil: sede, estados, pessoas, capacidade, participação na produção nacional e rede. "
       "Números do site não têm ano-base; os do Relatório de Sustentabilidade são de 2025 (valores em reais, não comparáveis aos de dólar dos resultados do grupo).",
       [("item", "STRING", "O que é"), ("valor", "STRING", "Valor (texto, com a unidade)"), ("fonte", "STRING", "Fonte")],
       [(r["item"], r["valor"], r["fonte"]) for r in D["empresa"]])
tabela("metas_esg", "Indicadores e metas de segurança, clima, resíduos, pessoas e governança da ArcelorMittal Brasil e do grupo. Fontes: Relatório de Sustentabilidade 2025, 3Q26 earnings release e Fact Book 2025.",
       [("tema", "STRING", "Segurança, Clima, Resíduos, Pessoas ou Governança"), ("indicador_ou_meta", "STRING", "Indicador ou meta"), ("valor", "STRING", "Valor ou meta (texto, com a unidade)"),
        ("ano", "STRING", "Ano ou período de referência"), ("fonte", "STRING", "Fonte")],
       [(r["tema"], r["indicador_ou_meta"], r["valor"], r["ano"], r["fonte"]) for r in D["esg"]])
tabela("destaques_estrategicos", "Destaques divulgados pela ArcelorMittal: resultado do 3T26, segurança, investimentos no Brasil, mercado, descarbonização e reconhecimentos.",
       [("periodo", "STRING", "Período"), ("tema", "STRING", "Tema"), ("destaque", "STRING", "O que foi divulgado"), ("fonte", "STRING", "Fonte")],
       [(r["periodo"], r["tema"], r["descricao"], r["fonte"]) for r in D["destaques"]])

# ---------- 4. Glossary of the challenge areas (program content, not financial data) ----------
GLOSSARIO = [
    ("Service Desk", "Primeiro atendimento dos chamados de TI dos colaboradores (incidentes e requisições), com a base de conhecimento e a escalada para as equipes técnicas.", "Quais sistemas tiveram mais chamados reabertos nesta semana e qual a causa principal? Qual o tempo médio do primeiro atendimento por fila?"),
    ("Sistemas SAP", "Operação e evolução dos sistemas SAP (ERP) das áreas de negócio: finanças, suprimentos, manutenção e produção.", "Quais transações SAP tiveram mais erros de processamento no mês? Quantas mudanças SAP estão abertas por módulo?"),
    ("Infraestrutura e Cloud", "Servidores, redes, armazenamento e nuvem, com disponibilidade e custo por ambiente.", "Quais servidores ficaram indisponíveis por mais tempo no mês? Quanto custou a nuvem por ambiente no trimestre?"),
    ("Segurança da Informação", "Controle de acessos, vulnerabilidades, incidentes de segurança e conformidade com as políticas.", "Quantas vulnerabilidades críticas estão abertas por sistema? Quais acessos privilegiados não foram revisados no último trimestre?"),
    ("Dados e Analytics", "Plataforma de dados, integração das fontes, relatórios e modelos de dados das áreas.", "Quais tabelas do lake não são atualizadas há mais de 24 horas? Quais áreas mais usam o Genie por mês?"),
    ("Desenvolvimento e Projetos", "Desenvolvimento e entrega de sistemas e projetos de TI, com prazo, escopo e orçamento.", "Quais projetos estão atrasados em relação ao cronograma, e por quê? Quantas entregas por sprint foram concluídas no trimestre?"),
    ("Governança e Contratos", "Gestão de contratos de TI, fornecedores, níveis de serviço (SLA) e processos de governança.", "Quais contratos de TI vencem nos próximos 90 dias? Quais fornecedores descumpriram o SLA no trimestre?"),
    ("Financeiro e Controladoria", "Orçamento de TI, custos por sistema e centro de custo, e controle de gastos com licenças e nuvem.", "Qual o gasto real contra o orçado de TI por centro de custo? Quanto custa cada licença por usuário ativo?"),
    ("Pessoas e RH", "Cadastro e acessos dos colaboradores de TI, treinamento e desenvolvimento das equipes.", "Quantas horas de treinamento teve cada equipe de TI no trimestre? Quais colaboradores ainda não concluíram o treinamento obrigatório?"),
]
tabela("glossario_areas", "Áreas da ArcelorMittal Sistemas no Desafio Genie (TI): o que fazem, exemplos de perguntas e onde estão os dados. Conteúdo do programa (não é dado financeiro). "
       "As áreas ainda não fizeram workshop com a Databricks: os dados de cada área entram depois dos workshops.",
       [("area", "STRING", "Área"), ("o_que_faz", "STRING", "Resumo da área"), ("exemplos_de_perguntas", "STRING", "Perguntas que a área poderá fazer ao Genie com os próprios dados"),
        ("dados_no_lake", "STRING", "Onde estão os dados da área")],
       [(a, o, e, "Ainda sem dados da área no lake: use o ArcelorMittal em números, a sua planilha ou o SharePoint, e peça o workshop da sua área no app.") for a, o, e in GLOSSARIO])

# ---------- 5. Public information of ArcelorMittal Sistemas (optional): fontes/dados-ams.json, collected from public sources only ----------
# Each item carries its source. Without the file the table is created empty, so the agent instructions always find it.
# Format: {"empresa": [{item, valor, fonte}], "servicos": [{servico, descricao, fonte}], "destaques": [{tema, periodo, descricao, fonte}]}
AMS = os.path.join(AQUI, "fontes", "dados-ams.json")
_ams = json.load(open(AMS, encoding="utf-8")) if os.path.exists(AMS) else {}
linhas_ams = ([("empresa", x["item"], x["valor"], "", x["fonte"]) for x in _ams.get("empresa", [])]
              + [("servico", x["servico"], x["descricao"], "", x["fonte"]) for x in _ams.get("servicos", [])]
              + [("destaque", x["tema"], x["descricao"], x.get("periodo", ""), x["fonte"]) for x in _ams.get("destaques", [])])
tabela("ams_sistemas", "Informações públicas da ArcelorMittal Sistemas: o que a empresa faz, os serviços que presta às empresas do grupo e destaques publicados. "
       "Só fontes públicas e oficiais, cada linha com a fonte e a data.",
       [("tipo", "STRING", "empresa (o que é e onde atua), servico (serviço ou empresa do grupo atendida) ou destaque"), ("item", "STRING", "Nome do item"),
        ("valor_ou_descricao", "STRING", "Descrição ou valor, com a unidade quando houver"), ("periodo", "STRING", "Período ou data de publicação"),
        ("fonte", "STRING", "Fonte pública, com a data de acesso ou publicação")],
       linhas_ams)

print(";\n".join(out) + ";")
