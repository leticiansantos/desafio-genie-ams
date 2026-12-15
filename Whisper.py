# Databricks notebook source
# MAGIC %md
# MAGIC # Desafio Genie ArcelorMittal Sistemas · transcrição do Genie Pitch (Whisper em CPU)
# MAGIC
# MAGIC Registra o Whisper (faster-whisper, licença MIT) como modelo do Unity Catalog e serve no endpoint `ams-stt`, em CPU,
# MAGIC com escala a zero. O notebook **Instalar** roda este aqui sozinho quando o endpoint ainda não existe.
# MAGIC
# MAGIC Rode à mão para:
# MAGIC - **Semana do Genie Pitch:** `SEMPRE_LIGADO` = `sim` e `WORKLOAD` = `Medium` (sem esperar o endpoint acordar, mais pitches ao mesmo tempo).
# MAGIC - **Depois da janela:** `SEMPRE_LIGADO` = `não` e `WORKLOAD` = `Small` (volta a escalar a zero, sem custo parado).
# MAGIC
# MAGIC Precisa de saída para a internet no serverless (pip e Hugging Face) só na primeira vez, para baixar o modelo.
# MAGIC O áudio do pitch vai só para o endpoint, fica dentro do workspace e não é guardado.
# MAGIC
# MAGIC Mesmo modelo de `scripts/registrar_whisper.py` (que roda do computador de quem instala, com o CLI). Aqui roda no workspace.

# COMMAND ----------

# MAGIC %pip install -q faster-whisper==1.1.1 huggingface_hub soundfile pandas "mlflow-skinny[databricks]"

# COMMAND ----------

dbutils.library.restartPython()

# COMMAND ----------

for nome, padrao, rotulo in (("CATALOG", "", "Catálogo (o mesmo da instalação)"), ("SCHEMA", "", "Schema do programa"),
                             ("ENDPOINT", "ams-stt", "Endpoint de transcrição"), ("TAMANHO", "medium", "Modelo: small ou medium"),
                             ("WORKLOAD", "Small", "Tamanho do endpoint: Small, Medium ou Large"),
                             ("SEMPRE_LIGADO", "não", "Sempre ligado (semana do pitch): sim ou não"),
                             ("VERSAO", "", "Versão já registrada (vazio: a mais recente; registra se não houver)"),
                             ("PASTA_MODELO", "", "Pasta do modelo num Volume, sem internet (ex.: /Volumes/cat/schema/modelos/faster-whisper-medium)"),
                             ("BUDGET_POLICY_ID", "", "Política de custo do serverless (vazio = a padrão)")):
    dbutils.widgets.text(nome, padrao, rotulo)

# COMMAND ----------

import glob, json, os, sys, time
from databricks.sdk import WorkspaceClient

w = WorkspaceClient()
NB = dbutils.notebook.entry_point.getDbutils().notebook().getContext().notebookPath().get()
ROOT = "/Workspace" + os.path.dirname(NB)
sys.path.insert(0, f"{ROOT}/scripts")
import instalador_ams as ia

ENV = ia.ler_env(f"{ROOT}/install/ams-cliente.env")
arg = lambda n, p="": dbutils.widgets.get(n).strip() or ENV.get(n, "").strip() or p
CATALOG, SCHEMA = arg("CATALOG"), arg("SCHEMA", "desafio_genie")
assert CATALOG, "Informe o catálogo (campo CATALOG)."
ENDPOINT = arg("ENDPOINT", ENV.get("MODEL_STT") or "ams-stt")
TAMANHO, WORKLOAD = arg("TAMANHO", "medium"), arg("WORKLOAD", "Small")
assert TAMANHO in ("small", "medium") and WORKLOAD in ("Small", "Medium", "Large"), "TAMANHO: small ou medium; WORKLOAD: Small, Medium ou Large."
SEMPRE_LIGADO = arg("SEMPRE_LIGADO", "não").lower() in ("sim", "s", "yes", "true", "1")
MODELO_UC = f"{CATALOG}.{SCHEMA}.missoes_stt"
REPO = {"small": "Systran/faster-whisper-small", "medium": "Systran/faster-whisper-medium"}[TAMANHO]
# Workspaces without outbound to Hugging Face: the model files are uploaded once to a Volume and read from there.
PASTA_MODELO = arg("PASTA_MODELO", ENV.get("STT_PASTA_MODELO", "")).rstrip("/")
# Workspaces that require a serverless budget policy: the endpoint is created (or moved) under this one.
BUDGET_POLICY_ID = arg("BUDGET_POLICY_ID")
ARQUIVOS_MODELO = ("config.json", "model.bin", "tokenizer.json", "vocabulary.txt")

def api(metodo, caminho, corpo=None, query=None):
    # The SDK retries temporary errors (429, 503, network) for up to 5 minutes and then raises a bare TimeoutError: show the real cause.
    try:
        return w.api_client.do(metodo, caminho, body=corpo, query=query) or {}
    except TimeoutError as e:
        causa = e.__cause__ or e.__context__
        raise RuntimeError(f"{metodo} {caminho}: a API respondeu com erro temporário por 5 minutos. Último erro: {type(causa).__name__ if causa else ''}: {causa}") from e

def existe(caminho):
    try:
        return api("GET", caminho)
    except Exception as e:
        if any(s in str(e).lower() for s in ("does not exist", "not found", "404")):
            return None
        raise

# COMMAND ----------

versoes = (existe(f"/api/2.1/unity-catalog/models/{MODELO_UC}/versions") or {}).get("model_versions", [])
prontas = sorted((int(x["version"]) for x in versoes if x.get("status") == "READY"), reverse=True)
VERSAO = arg("VERSAO") or (str(prontas[0]) if prontas else "")
if not VERSAO:
    import mlflow, pandas as pd
    from huggingface_hub import snapshot_download
    from mlflow.models import ModelSignature
    from mlflow.types import ColSpec, Schema

    if PASTA_MODELO:
        faltam = [a for a in ARQUIVOS_MODELO if not os.path.exists(f"{PASTA_MODELO}/{a}")]
        assert not faltam, f"Faltam em {PASTA_MODELO}: {', '.join(faltam)} (veja docs/whisper-sem-internet.md)."
        import shutil
        pasta = f"/tmp/ams-stt-model/{TAMANHO}"
        shutil.copytree(PASTA_MODELO, pasta, dirs_exist_ok=True)
        print(f"Modelo lido de {PASTA_MODELO} (sem Hugging Face).")
    else:
        print(f"Baixando {REPO} do Hugging Face…")
        pasta = snapshot_download(REPO, local_dir=f"/tmp/ams-stt-model/{TAMANHO}")
    mlflow.set_tracking_uri("databricks")
    mlflow.set_registry_uri("databricks-uc")
    mlflow.set_experiment(f"/Users/{w.current_user.me().user_name}/ams-stt")
    # Unity Catalog only registers models with a signature (same one as scripts/registrar_whisper.py).
    signature = ModelSignature(inputs=Schema([ColSpec("string", "audio"), ColSpec("string", "language"), ColSpec("string", "prompt")]),
                               outputs=Schema([ColSpec("string", "text"), ColSpec("double", "seconds")]))
    exemplo = pd.DataFrame([{"audio": "", "language": "pt", "prompt": "Falo do Genie One e do Genie Pitch da Databricks."}])
    with mlflow.start_run(run_name=f"whisper-{TAMANHO}"):
        info = mlflow.pyfunc.log_model(
            name="model", python_model=f"{ROOT}/scripts/whisper_model.py", artifacts={"model": pasta},
            pip_requirements=["faster-whisper==1.1.1", "ctranslate2==4.9.1", "requests==2.34.2", "soundfile==0.14.0", "numpy==2.2.6", "pandas==2.3.3"],
            input_example=exemplo, signature=signature, registered_model_name=MODELO_UC)
    VERSAO = str(info.registered_model_version)
    print(f"Modelo {MODELO_UC} versão {VERSAO} registrado.")

# COMMAND ----------

# Serve without waiting: the app is bound to the endpoint right away and transcribes once it is Ready (10 to 30 minutes the first time).
entidade = {"entity_name": MODELO_UC, "entity_version": VERSAO, "workload_size": WORKLOAD, "scale_to_zero_enabled": not SEMPRE_LIGADO}
ep = existe(f"/api/2.0/serving-endpoints/{ENDPOINT}")
if ep:
    atual = (ep.get("pending_config") or ep.get("config") or {}).get("served_entities", [])
    igual = bool(atual) and all(atual[0].get(k) == v for k, v in entidade.items())
    if not igual:
        api("PUT", f"/api/2.0/serving-endpoints/{ENDPOINT}/config", {"served_entities": [entidade]})
    if BUDGET_POLICY_ID and ep.get("budget_policy_id") not in (None, "", BUDGET_POLICY_ID):
        # The policy is set when the endpoint is created; the API does not change it on an existing one.
        print(f"Aviso: o endpoint {ENDPOINT} já existe com outra política de custo ({ep.get('budget_policy_id')}). Para trocar, apague o endpoint e rode de novo.")
    print(f"Endpoint {ENDPOINT}: {'já estava assim' if igual else 'atualizado'} ({MODELO_UC} v{VERSAO}, {WORKLOAD}, {'sempre ligado' if SEMPRE_LIGADO else 'escala a zero'}).")
else:
    try:
        api("POST", "/api/2.0/serving-endpoints", {"name": ENDPOINT, "config": {"served_entities": [entidade]},
                                                    **({"budget_policy_id": BUDGET_POLICY_ID} if BUDGET_POLICY_ID else {})})
    except Exception as e:
        # A slow create may have gone through on the server side: if the endpoint is there, go on.
        if not existe(f"/api/2.0/serving-endpoints/{ENDPOINT}"):
            raise RuntimeError(f"Não consegui criar o endpoint {ENDPOINT}. {e}. Confira em Serving se o workspace permite criar endpoints "
                               "(Model Serving habilitado, cota de endpoints, política de rede do serverless) e rode este notebook de novo.") from e
        print(f"O pedido de criação demorou, mas o endpoint {ENDPOINT} existe.")
    print(f"Endpoint {ENDPOINT} criado ({MODELO_UC} v{VERSAO}, CPU {WORKLOAD}). Fica pronto em 10 a 30 minutos, em segundo plano.")
dbutils.notebook.exit(json.dumps({"endpoint": ENDPOINT, "modelo": MODELO_UC, "versao": VERSAO}))
