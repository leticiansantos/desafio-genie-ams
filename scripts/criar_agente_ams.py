"""Cria (ou atualiza) o agente "ArcelorMittal em números" (Genie space sobre os dados públicos da ArcelorMittal Brasil e do grupo) num workspace.

Uso: python3 -I scripts/criar_agente_ams.py <perfil> <warehouse_id> <catalogo.schema do ams_geral> [space_id para atualizar]
Exemplo: python3 -I scripts/criar_agente_ams.py ams 1234abcd ams_desafio_genie.ams_geral
Antes: crie as tabelas com ams/ams-geral/ams-geral.sql (ou gere de novo com ams/ams-geral/gerar_ams_geral.py <catalogo.schema>).
Imprime o space_id: cole em GENIE_GERAL_SPACE_ID no install/ams.env. A definição vem de ams/agente-ams-em-numeros.json.
"""
import json, os, re, subprocess, sys

if len(sys.argv) < 4:
    raise SystemExit(__doc__)
perfil, wh, fq = sys.argv[1:4]
existente = sys.argv[4] if len(sys.argv) > 4 else ""
if not re.fullmatch(r"[A-Za-z0-9_]+\.[A-Za-z0-9_]+", fq):
    raise SystemExit("catalogo.schema inválido: use só letras, números e _ (ex.: ams_desafio_genie.ams_geral)")
raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(raiz, "ams", "agente-ams-em-numeros.json"), encoding="utf-8"))
espaco = json.loads(json.dumps(d["serialized_space"], ensure_ascii=False).replace("{FQ}", fq))
# The API wants the table list sorted by identifier.
espaco.get("data_sources", {}).get("tables", []).sort(key=lambda t: t.get("identifier", ""))
corpo = json.dumps(espaco, ensure_ascii=False)
if existente:
    cmd = ["databricks", "genie", "update-space", existente, "--serialized-space", corpo, "--description", d["description"], "--profile", perfil, "-o", "json"]
else:
    cmd = ["databricks", "genie", "create-space", wh, corpo, "--title", d["title"], "--description", d["description"], "--profile", perfil, "-o", "json"]
r = subprocess.run(cmd, capture_output=True, text=True)
if r.returncode != 0:
    raise SystemExit(r.stderr[:3000])
print(json.loads(r.stdout).get("space_id", existente))
