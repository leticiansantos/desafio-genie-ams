# Whisper sem acesso ao Hugging Face

Quando o workspace não tem saída para a internet (Hugging Face bloqueado), o modelo de transcrição do Genie Pitch é baixado uma vez numa máquina com internet, enviado para um Volume do Unity Catalog e lido de lá pelo notebook `Whisper`.

## 1. Baixar o modelo (máquina com internet)

São 4 arquivos do repositório público `Systran/faster-whisper-medium`:

| Arquivo | Tamanho aproximado |
|---|---|
| `config.json` | poucos KB |
| `model.bin` | 1,5 GB |
| `tokenizer.json` | 2 MB |
| `vocabulary.txt` | 1 MB |

**Pelo navegador:** abra https://huggingface.co/Systran/faster-whisper-medium/tree/main e baixe os 4 arquivos (ícone de download ao lado de cada um). Guarde todos numa pasta `faster-whisper-medium`.

**Pelo terminal:**

```bash
python3 -m venv hf && source hf/bin/activate
pip install -U huggingface_hub
hf download Systran/faster-whisper-medium config.json model.bin tokenizer.json vocabulary.txt --local-dir faster-whisper-medium
```

Em versões antigas do `huggingface_hub`, o comando é `huggingface-cli download` com os mesmos argumentos.

Modelo menor: troque `medium` por `small` (o `model.bin` tem cerca de 480 MB). Transcreve mais rápido na CPU, com um pouco menos de precisão. Nesse caso, use `TAMANHO=small` no notebook `Whisper`.

## 2. Criar o Volume

No SQL Editor do workspace, com acesso de escrita no schema do programa:

```sql
CREATE VOLUME IF NOT EXISTS ams_desafio_genie.desafio_genie.modelos COMMENT 'Desafio Genie: modelo de transcrição do Genie Pitch';
```

## 3. Enviar os arquivos

**Pela interface:** Catalog → `ams_desafio_genie` → `desafio_genie` → Volumes → `modelos` → **Create directory** `faster-whisper-medium` → abra a pasta → **Upload to this volume** → os 4 arquivos.

**Pela CLI:**

```bash
databricks fs cp -r ./faster-whisper-medium dbfs:/Volumes/ams_desafio_genie/desafio_genie/modelos/faster-whisper-medium --profile <perfil>
```

Confira que a pasta tem os 4 arquivos com os tamanhos da tabela.

## 4. Registrar e servir o Whisper

Escolha um dos caminhos:

- **Notebook `Whisper`**: abra o notebook do Git folder, preencha `CATALOG` (`ams_desafio_genie`), `SCHEMA` (`desafio_genie`) e `PASTA_MODELO` (`/Volumes/ams_desafio_genie/desafio_genie/modelos/faster-whisper-medium`) e clique em **Run all**. Depois rode o job **Desafio Genie AMS · instalar**: como o endpoint já existe, ele só conecta o app a ele.
- **Pelo job**: no Git folder, edite `install/ams-cliente.env` e preencha `STT_PASTA_MODELO=/Volumes/ams_desafio_genie/desafio_genie/modelos/faster-whisper-medium`. O job chama o notebook `Whisper` com essa pasta quando o endpoint `ams-stt` ainda não existe.

O endpoint `ams-stt` fica pronto em 10 a 30 minutos, em segundo plano (Serving → `ams-stt`).

## Se o PyPI também estiver bloqueado

O notebook instala `faster-whisper` e o `mlflow` com `%pip`, e o endpoint de serving instala `faster-whisper` e `ctranslate2` quando sobe. Se esses pacotes também não forem baixados, avise a Databricks: os pacotes podem ir junto, como arquivos `.whl` no mesmo Volume.
