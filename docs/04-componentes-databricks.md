# 04 · Componentes Databricks de que o app depende

Cada funcionalidade do app, o componente Databricks por trás, quem executa (o **login da pessoa**, OBO, ou o **service principal** do app) e o que acontece se faltar.

| Funcionalidade | Componente | Recurso | Quem executa | Escopo do app | Permissão necessária | Se faltar |
|---|---|---|---|---|---|---|
| Chat do Genie One (passo 1) | Genie One via **AI Gateway** (MCP) | `system.ai.genie_one_mcp`, rota `/ai-gateway/mcp-services/system.ai.genie_one_mcp` | Pessoa | `ai-gateway` | Uso do MCP no Unity Gateway; SELECT nos dados da área | O chat mostra "O Genie One recusou o acesso" |
| Perguntas sugeridas abaixo da resposta (Genie One e modo Agente) | **AI Gateway** com modelo hospedado | `system.ai.llama-4-maverick`, rota `/ai-gateway/mlflow/v1/chat/completions` (variável `MODELO_SUGESTOES`) | Pessoa | `ai-gateway` | Uso do modelo liberado ao grupo na tela do Unity Gateway | As sugestões simplesmente não aparecem (o chat segue) |
| ArcelorMittal em números, modos Chat e Agente (passo 2) | **Genie** (space) e **Genie Agents** | Space `GENIE_GERAL_SPACE_ID`; agente por `/api/2.0/genie/agents/{id}/responses` (SSE) | Pessoa | `genie` | CAN_RUN no space; SELECT em `ams_desafio_genie.ams_geral`; modo Agente habilitado no workspace | O modo Agente mostra "não disponível"; o Chat continua |
| Conectores e SharePoint (passo 3) | **Unity Gateway / MCP** gerenciado | `system.ai.microsoft_365` (e opcionais `google_drive`, `gmail`, `google_calendar`, `slack`) | Pessoa | `ai-gateway` | Consentimento do Entra ID (docs/03); uso do MCP | O cartão mostra o guia para conectar pelo Genie One |
| Minhas planilhas (passo 3) | **SQL Warehouse** + **Unity Catalog Volumes** | `read_files`, `CREATE TABLE`, volume `u_<pessoa>` em `planilhas_<área>`; Files API | Pessoa | `sql`, `files` | CAN_USE no warehouse; CREATE TABLE e CREATE VOLUME no schema (docs/02) | "Você ainda não tem permissão para guardar planilhas…" |
| Banca do Genie Pitch (nota) e resumo do pitch | **Model Serving** (modelo hospedado pela Databricks) | `MODEL_DEFAULT` = `databricks-gpt-oss-120b` | Service principal | (recurso do app) | CAN_QUERY no endpoint | O pitch não é avaliado ("A banca não conseguiu avaliar agora") |
| Descrição das telas do pitch | Model Serving (lê imagens) | `MODEL_FAST` = `databricks-llama-4-maverick` | Service principal | (recurso do app) | CAN_QUERY no endpoint | A banca avalia sem a descrição das telas |
| Transcrição da fala (STT) | **Unity Gateway** (Gemini) | `MODEL_STT` = `system.ai.gemini-3-5-flash`, `MODEL_STT_TIPO=gateway` (alternativa: Whisper no Model Serving) | Pessoa | `ai-gateway` | EXECUTE no modelo para o grupo de participantes (o admin libera no Unity Gateway) | Sem STT o pitch não abre ("modelo de fala") |
| Voz da banca (TTS, opcional) | Navegador ou Model Serving | `MODEL_TTS` vazio = voz do navegador (padrão) | Pessoa (navegador) ou service principal | (recurso do app) | Nenhuma no padrão; CAN_QUERY se houver `MODEL_TTS` | A banca fala com a voz do navegador ou fica em texto |
| Estado do programa (cadastro, passos, pitches, calendário, CSVs) | **Lakebase** (Postgres) | Projeto `LAKEBASE_PROJECT` | Service principal | (recurso do app) | Criado pelo instalador | O app não inicia |
| Uso do Genie, Perfis e custo | **System tables** + SQL Warehouse | `system.billing.usage`, `list_prices`; views `sys_genie_audit` e `sys_query_metricas` | Service principal | (recurso do app) | SELECT nas tabelas e views; CAN MONITOR no warehouse | As abas pedem os acessos (os comandos aparecem na tela) |
| Mapa dos dados (linhagem) | System tables | `system.access.table_lineage` | Pessoa | `sql` | SELECT | O mapa sai sem linhagem |
| Alerta de prazos no Teams | **Databricks SQL Alerts** + destino de notificação | `lembretes/criar_alerta_jornada.py`, `DESTINO_ALERTA=dest:<id>` | Quem instala | (nenhum) | Destino Microsoft Teams criado pela TI | Sem aviso automático (o embaixador usa "Avisar quem está atrasado") |
| Custo de cada pergunta no chat do programa | **Query History API** + SQL Warehouse | `/api/2.0/sql/history/queries`, `/api/2.0/sql/warehouses/{id}` | Service principal | (recurso do app) | CAN MONITOR no warehouse | O cartão de custo da pergunta fica indisponível |
| Nomes das pessoas em Uso do Genie | **SCIM** do workspace | `/api/2.0/preview/scim/v2/Users` | Service principal | (recurso do app) | Leitura de usuários do workspace | A aba mostra o e-mail no lugar do nome |
| Genie do programa | **Genie** (space) | O próprio "ArcelorMittal em números" (`GENIE_GERAL_SPACE_ID`); `/api/2.0/genie/spaces/{id}` | Service principal | (recurso do app) | CAN_MANAGE no space do programa | O wizard não atualiza o Genie do programa |
| O app em si | **Databricks Apps** (AppKit) | `APP_NAME=desafio-genie-ams` | Pessoa (OBO) e service principal | `genie`, `ai-gateway`, `sql`, `files` | CAN_USE no app para o grupo | Sem acesso ao app |

Observações:
- **AI Gateway / Unity Gateway** é a porta única para o Genie One, os conectores e o modelo das sugestões: tudo passa com o login da pessoa e aparece na governança do gateway (quem chamou, quando, custo).
- O Genie (Genie One e Genie Agents) não tem custo de IA até 31/01/2027. As consultas que ele faz usam o SQL Warehouse, que é cobrado.
- **Sem ADI:** a ArcelorMittal Sistemas, na nuvem Azure, não usa ADI nesta instalação: não há Claude. A banca e a descrição das telas usam modelos hospedados pela Databricks; a transcrição usa o Gemini pelo Unity Gateway (ou, como alternativa, o Whisper do próprio workspace).

## Modelos da ArcelorMittal Sistemas (sem ADI)

| Uso | Variável | Modelo | Observação |
|---|---|---|---|
| Banca e resumo do pitch | `MODEL_DEFAULT` | `databricks-gpt-oss-120b` | Devolve a nota e o resumo em JSON |
| Descrição das telas | `MODEL_FAST` | `databricks-llama-4-maverick` | Lê a imagem das telas |
| Transcrição | `MODEL_STT` = `system.ai.gemini-3-5-flash`, `MODEL_STT_TIPO=gateway` | Gemini, pelo Unity Gateway | Ver a seção Transcrição abaixo |
| Voz da banca | `MODEL_TTS` | vazio | Vazio = voz do navegador |
| Sugestões de perguntas | `MODELO_SUGESTOES` = `system.ai.llama-4-maverick` | Via AI Gateway | Usa o login da pessoa |

Antes da janela do pitch, faça 3 pitches de teste (forte, médio e fraco) em modo teste e confira a ordem das notas e o JSON do resumo. O GPT-OSS é mais generoso com pitches médios: **os embaixadores devem revisar as 10 primeiras notas antes de divulgar o resultado**.

### Transcrição (Gemini pelo Unity Gateway)

O padrão é o modelo `system.ai.gemini-3-5-flash` chamado pelo Unity Gateway **com o login de cada pessoa** (escopo `ai-gateway`): o uso e a auditoria da transcrição ficam por pessoa, e não há endpoint de Model Serving ligado ao app. No arquivo da instalação: `MODEL_STT=system.ai.gemini-3-5-flash` e `MODEL_STT_TIPO=gateway`. O instalador escreve `DATABRICKS_SERVING_ENDPOINT_STT_TIPO=gateway` e `STT_GATEWAY_MODELO` no app e inclui `ai-gateway` nos escopos do app.

- **Acesso:** o admin do workspace precisa liberar EXECUTE em `system.ai.gemini-3-5-flash` ao grupo `account users` (ou ao grupo de participantes), na tela do Unity Gateway. O instalador testa o modelo com o login de quem instala e lista essa liberação nas pendências do fim.
- O áudio do pitch vai só para o modelo e não é guardado.
- Se o modelo não existir ou não responder, o pitch fica sem transcrição; a alternativa é o Whisper abaixo.

### Whisper (alternativa para a transcrição)

Use só se o Gemini não estiver disponível. Crie o endpoint uma vez, na máquina de quem instala, com a Databricks CLI logada:

```bash
python3.10 -m venv /tmp/ams-stt-venv
/tmp/ams-stt-venv/bin/pip install faster-whisper==1.1.1 requests soundfile "mlflow-skinny[databricks]" databricks-sdk pandas
/tmp/ams-stt-venv/bin/python scripts/registrar_whisper.py --profile ams --catalog ams_desafio_genie --schema <esquema, por exemplo desafio_genie> --endpoint ams-stt
```

Depois, em `install/ams.env`: `MODEL_STT=ams-stt` e `MODEL_STT_TIPO=whisper`. Rode `./install.sh install/ams.env` de novo.

- O áudio do pitch vai só para o endpoint, fica dentro do workspace e não é guardado.
- O endpoint roda em CPU e escala a zero quando não é usado. O primeiro pitch depois de um tempo parado demora mais para começar.
- O limite do app é 90 s por trecho de 60 s de fala. Meça antes da janela: com muitos pitches ao mesmo tempo a folga é pequena. Se a fila crescer, aumente o tamanho do endpoint (Medium) na tela de Serving.
- O vocabulário (Genie One, Databricks) vai ao Whisper como uma frase no idioma da fala. Uma lista solta de palavras fazia o Whisper repetir "Genie One" em espanhol e a transcrição levava minutos.
- O app transcreve no máximo 2 trechos ao mesmo tempo (os outros esperam na fila) e não reenvia um trecho que estourou o tempo, para não dobrar a carga do endpoint. Uma resposta igual à frase de vocabulário é descartada (é eco do Whisper em trecho silencioso).
- **Na semana do Genie Pitch**, deixe o endpoint sempre ligado e, se houver muitos pitches ao mesmo tempo, maior: rode de novo `scripts/registrar_whisper.py ... --version <versão registrada> --sempre-ligado --workload Medium`. Ao fim da janela, rode sem `--sempre-ligado` e com `--workload Small` para voltar ao normal (escala a zero, sem custo parado).
- Antes de abrir a janela, faça 3 pitches de teste ao mesmo tempo e confira nos logs do app se nenhum trecho passou do limite (`não respondeu em`).

### A banca do pitch: persona configurável

A banca do Genie Pitch é o painel de IA. Na ArcelorMittal Sistemas ela tem a persona da Raquel Pitella (CIO), configurada no bloco `banca` de `ams/areas.json` (gerado por `ams/gerar_config_ams.py`):

- **Nome, título e descrição** aparecem na tela do pitch, com a foto de `BANCA_AVATAR` (copiada para `config/banca-avatar.jpg` pelo instalador).
- **Estilo:** o campo `estilo` entra no prompt da banca. A nota, a rubrica e os pesos são os mesmos da versão base.
- **Falas:** a abertura e o encerramento do bloco são ditos pela voz (ou pelo navegador) e aparecem em texto.
- **Aviso fixo** sob o palco: quem dá a nota é a banca de IA, não a Raquel, e a voz é sintética. O app nunca apresenta a IA como a pessoa.
- **Publicação:** o nome e a foto da Raquel só vão para os participantes com o OK dela.

Sem o bloco `banca`, a banca é "a banca do Genie", como na versão base.

## Checklist de ativação (na ordem)

1. ☐ Modelos `databricks-gpt-oss-120b` e `databricks-llama-4-maverick` disponíveis no workspace (modelos hospedados pela Databricks, sem ADI).
2. ☐ Transcrição: EXECUTE em `system.ai.gemini-3-5-flash` liberado no Unity Gateway (padrão); só se usar o Whisper: endpoint `ams-stt` criado com `scripts/registrar_whisper.py`.
3. ☐ Endpoints de Model Serving para `MODEL_DEFAULT` e `MODEL_FAST` (e `MODEL_TTS` só se quiser voz de Model Serving; `MODEL_STT` só no Whisper).
4. ☐ Uso de `system.ai.genie_one_mcp` e `system.ai.llama-4-maverick` liberado ao grupo de participantes no Unity Gateway.
5. ☐ Genie One e Genie Agents (modo Agente) habilitados no workspace.
6. ☐ Consentimento do Microsoft 365 (docs/03), se os conectores forem usados.
7. ☐ SQL Warehouse serverless com CAN_USE para o grupo.
8. ☐ Lakebase disponível na região do workspace (Azure).
9. ☐ Databricks Apps habilitado; OAuth de usuário (escopos) permitido pela política da conta.
10. ☐ Destino de notificação do Teams (Configurações → Destinos de notificação → Microsoft Teams) com o webhook do canal do programa.
11. ☐ Admin da conta disponível para o REVOKE das tabelas de sistema (docs/02).
12. ☐ Autorização da Raquel Pitella para o nome e a foto na banca, antes de publicar para os participantes.

## Custos

| Item | Como é cobrado |
|---|---|
| SQL Warehouse | Tempo ligado (as perguntas ao Genie e as planilhas usam o warehouse) |
| Modelos (banca, telas, STT, sugestões) | Tokens ou tempo do endpoint, no consumo da ArcelorMittal Sistemas |
| Transcrição (Gemini pelo Unity Gateway) | Tokens, no consumo de quem grava o pitch |
| Endpoint Whisper (CPU, só se usado) | Tempo ligado; escala a zero quando não é usado |
| Databricks Apps | Tempo em que o app fica ligado |
| Lakebase | Capacidade do projeto (pequena: só o estado do programa) |
| Genie One e Genie Agents | Sem custo de IA até 31/01/2027 |
