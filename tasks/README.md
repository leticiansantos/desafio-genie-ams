# Tarefas e registros

- `auditoria-2026-12-06.md`: auditoria de UX e de engenharia da versão base (lotes 1 a 3 aplicados). Ela vale para a versão base, não para a configuração da ArcelorMittal Sistemas.
- `relato-conector-disconnect.md`: relato ao produto sobre o Disconnect do Genie One.

## ArcelorMittal Sistemas (status em 07/12/2026)

- Repositório criado em 07/12/2026 a partir de uma cópia da versão base do Desafio Genie, com a configuração em `ams/`, o agente "ArcelorMittal em números" e a banca do pitch com a persona da Raquel Pitella (CIO), configurada em `ams/areas.json` (bloco `banca`).
- Modelos sem ADI: GPT-OSS 120B (banca e resumo), Llama 4 Maverick (telas, sugestões) e Whisper `ams-stt` (transcrição).
- Pendências:
  - publicação do nome e da foto da Raquel Pitella para os participantes só depois do OK dela (docs/04);
  - prints locais da tela do pitch (com a foto em `ams/banca-avatar.jpg`) ainda a fazer;
  - dados públicos da AMS (`ams/ams-geral/fontes/dados-ams.json`, tabela `ams_sistemas`): conferir a fonte de cada linha antes de publicar;
  - números de uso da AMS a confirmar no Logfood (conta ArcelorMittal Brasil no Logfood);
  - workshop das áreas ainda não feito: o pedido "Quero um workshop para a minha área" vai para o CSV "Pedidos de workshop das áreas" (aba Embaixadores).
- Textos de dados sintéticos: nesta jornada, a FAQ "Os dados deste app são reais?" usa `faq_dados_reais` de `dados/ams.json` e o aviso do chat usa `chat.avisoPublico`. As perguntas de quiz do modo missões (dados sintéticos) não são usadas nesta jornada e ficaram como estão no gerador.
