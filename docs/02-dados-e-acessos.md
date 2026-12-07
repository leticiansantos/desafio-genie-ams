# 02 · Dados e acessos

## Catálogo `ams_desafio_genie` (nome proposto, a confirmar com a ArcelorMittal)

| Schema | O que tem | Quem lê |
|---|---|---|
| `ams_geral` | "ArcelorMittal em números": tabelas com dados públicos e oficiais da ArcelorMittal Brasil e do grupo (site da ArcelorMittal Brasil e RI do grupo), a tabela `ams_sistemas` (informações públicas da ArcelorMittal Sistemas, cada linha com fonte e data) e o glossário das áreas | Todos os participantes |
| `planilhas_<área>` (um por área, mais `planilhas_outras`) | Planilhas que cada pessoa sobe no app | Cada pessoa vê só as suas |
| Schemas de dados de cada área (`schemas_dados` em `ams/areas.json`) | Dados do lake da área, quando houver | Só o grupo da área |
| `desafio_genie` (variável `SCHEMA`) | Tabelas do programa criadas pelo instalador (dados de treino, calendário) e as views filtradas das tabelas de sistema | App e embaixadores |

**Fontes do `ams_geral`:** arquivos públicos guardados em `ams/ams-geral/fontes/`, com a lista de origem em `ams/ams-geral/fontes.md`:
- Relatório Anual 2025 da ArcelorMittal;
- Fact Book 2025 da ArcelorMittal;
- Relatório de Sustentabilidade 2025 da ArcelorMittal Brasil;
- Earnings Release do 3T26 da ArcelorMittal, com o segmento Brasil;
- Páginas públicas do site da ArcelorMittal Brasil (home, quem somos, nossos negócios e operações), copiadas em 07/12/2026.
- Informações públicas da ArcelorMittal Sistemas (`ams_sistemas`), de fontes oficiais, em `ams/ams-geral/fontes/dados-ams.json` quando o arquivo existir.

O SQL é gerado por `ams/ams-geral/gerar_ams_geral.py <catalogo.schema>` e está em `ams/ams-geral/ams-geral.sql`. Quando sair um resultado novo (por exemplo o 4T26), baixe o arquivo para `ams/ams-geral/fontes/`, atualize a lista em `fontes.md`, gere o SQL de novo e rode no SQL Editor.

A ligação entre área e schemas está em `ams/areas.json` (`schemas_dados` e `schema_planilhas`), gerado por `ams/gerar_config_ams.py`. Os nomes dos schemas de área são proposta a confirmar com a ArcelorMittal. Áreas sem dados no lake usam o "ArcelorMittal em números" e as planilhas.

**Nomes dos schemas de planilha:** o padrão é `planilhas_<área>`, em que o identificador vem do nome da área (minúsculas, sem acento, caracteres que não são letra ou número viram `_`, no máximo 40 caracteres). Áreas sem schema próprio caem em `planilhas_outras`. Confira os nomes reais em `ams/areas.json`.


## Acessos (GRANTs)

Gerados por `scripts/gerar_acessos_ams.py` em `ams/acessos.sql`:

```sql
GRANT USE CATALOG ON CATALOG `ams_desafio_genie` TO `<participantes>`;
GRANT USE SCHEMA, SELECT ON SCHEMA `ams_desafio_genie`.`ams_geral` TO `<participantes>`;
-- para cada planilhas_<área>:
CREATE SCHEMA IF NOT EXISTS `ams_desafio_genie`.`planilhas_<área>`;
GRANT USE SCHEMA, CREATE TABLE, CREATE VOLUME ON SCHEMA `ams_desafio_genie`.`planilhas_<área>` TO `<participantes>`;
-- para cada schema de dados de área (quando houver):
GRANT USE SCHEMA, SELECT ON SCHEMA `ams_desafio_genie`.`<área>` TO `<grupo da área>`;
```

**Por que as planilhas ficam privadas:** o grupo recebe só CREATE TABLE e CREATE VOLUME, **nunca** SELECT ou READ VOLUME no schema. O app grava com o login da pessoa (OBO), então ela é dona do volume `u_<pessoa>_<código>` e das tabelas que criou, e ninguém mais lê. O código no nome vem do e-mail completo, então pessoas com o mesmo nome em domínios diferentes não se misturam.

**Unity Catalog e o Genie One:** o Genie One e os agentes rodam com o login de quem pergunta. Ninguém vê, pelo app, dado que não veria direto no Databricks.

## Workshops e casos

A ArcelorMittal ainda não fez workshop com as áreas de negócio. Por isso esta instalação não tem casos de workshop: não há a aba "Resultados dos workshops" nem casos para pesquisar.

No lugar, o cartão **"Quero um workshop para a minha área"** (Início e Meus dados) recebe o pedido de cada área. Os pedidos caem no CSV "Interesse na próxima rodada de workshops", na área Embaixadores. Esse CSV alimenta o calendário de workshops de 2027.

## Grupo de participantes e escopos do app

- `PARTICIPANTES_GROUP`: o instalador dá CAN_USE no app, no warehouse e no Genie do programa. Use o grupo das áreas da ArcelorMittal Sistemas que vão participar.
- Escopos de usuário do app (`user_api_scopes`): `genie`, `ai-gateway`, `sql`, `files`. Na primeira vez, cada pessoa vê a tela de consentimento do app.

## Tabelas de sistema (aba Uso do Genie e Perfis e custo)

O app (service principal) lê:

| Tabela | Para quê | Acesso |
|---|---|---|
| `system.billing.usage` e `list_prices` | Quem usou o Genie no mês e o custo | SELECT direto |
| `desafio_genie_sistema.sys_genie_audit` (view de `system.access.audit`, num schema separado que só o app lê; os participantes não têm acesso) | Perguntas ao Genie por pessoa | SELECT na view, só eventos de pergunta |
| `desafio_genie.sys_query_metricas` (view de `system.query.history`) | Custo por pessoa (tempo das consultas) | SELECT na view, sem o texto do SQL |

**Aba Salas de Genie.** A view `sys_genie_audit` ganhou a coluna `genie_space_id`, lida de `request_params` com `try_element_at(request_params, 'space_id')`. Só essa chave entra na view: o restante de `request_params` continua fora. O app não recebe grant novo; basta rodar o `install.sh` de novo para recriar a view. Verificado: os eventos de pergunta ao Genie trazem `space_id` em `request_params` (por exemplo, `genieStartConversationMessage`), e a view devolve `genie_space_id` por pergunta depois de reinstalar. Se uma instalação não trouxer a chave, a coluna vem vazia e a aba mostra o aviso de uso indisponível. Ponto em aberto: (1) o criador da sala não é lido: a view só guarda eventos de pergunta, e incluir eventos de criação exigiria ampliar a view (decisão a tomar com a ArcelorMittal). A lista de salas usa o login de quem abre a aba (escopo `genie`): cada embaixador vê as salas a que tem acesso.

O instalador cria as views e tenta revogar o SELECT direto em `system.access.audit` e `system.query.history`. A revogação exige um **admin da conta**: o instalador imprime o comando:

```sql
REVOKE SELECT ON TABLE system.access.audit FROM `<service principal do app>`;
REVOKE SELECT ON TABLE system.query.history FROM `<service principal do app>`;
```

Também é preciso CAN MONITOR no warehouse para o custo de cada pergunta (o instalador dá).

## Recomendações de tabela

Nenhuma otimização (OPTIMIZE ou CLUSTER BY) é necessária: as tabelas do programa são pequenas, e as consultas pesadas são das tabelas de sistema, já filtradas por data e workspace.
