/** "Before -> after" questions for the "Seus dados" journey: IT service topics (tickets, availability, cloud cost, security, public company facts). */
type Par = { ruim: string; bom: string; porque: string };
export const PARES_AM: Record<'pt' | 'en' | 'es', Par[]> = {
  pt: [
    { ruim: 'Como estão os chamados?', bom: 'Quais 5 sistemas somaram mais chamados abertos no Service Desk em novembro, e qual a causa principal de cada um?', porque: 'Um ranking curto, um período e a causa levam direto à ação da equipe.' },
    { ruim: 'E a disponibilidade?', bom: 'Qual a disponibilidade de cada sistema SAP nos últimos 3 meses, e quais ficaram abaixo de 99%?', porque: 'Tem métrica, período e um limite: a resposta já mostra onde agir primeiro.' },
    { ruim: 'Custo da nuvem', bom: 'Como evoluiu o custo de nuvem por ambiente semana a semana desde setembro, comparado com o orçamento?', porque: 'Uma palavra solta não diz o que medir; a versão boa traz o ambiente, o período e a referência.' },
    { ruim: 'Teve incidente de segurança?', bom: 'Quantos alertas de acesso indevido foram registrados por sistema em novembro, comparado com outubro?', porque: 'Pede o recorte e a comparação: mostra onde o controle precisa de reforço.' },
    { ruim: 'Me fale da AMS.', bom: 'No ArcelorMittal em números, o que a ArcelorMittal Sistemas faz e quais empresas do grupo ela atende?', porque: 'Pede a informação pública certa: a resposta traz o que está publicado, com a fonte.' },
  ],
  en: [
    { ruim: 'How are the tickets?', bom: 'Which 5 systems added the most open tickets in the Service Desk in November, and what was the main cause of each?', porque: 'A short ranking, a period and the cause lead straight to team action.' },
    { ruim: 'What about availability?', bom: 'What was the availability of each SAP system over the last 3 months, and which ones were below 99%?', porque: 'It has a metric, a period and a limit: the answer already shows where to act first.' },
    { ruim: 'Cloud cost', bom: 'How has the cloud cost per environment evolved week by week since September, compared with the budget?', porque: 'A single word does not say what to measure; the good version brings the environment, the period and the reference.' },
    { ruim: 'Was there a security incident?', bom: 'How many unauthorized access alerts were recorded by system in November, compared with October?', porque: 'It asks for the breakdown and the comparison: it shows where the control needs reinforcement.' },
    { ruim: 'Tell me about AMS.', bom: 'In ArcelorMittal in numbers, what does ArcelorMittal Sistemas do and which companies of the group does it serve?', porque: 'It asks for the right public information: the answer brings what is published, with the source.' },
  ],
  es: [
    { ruim: '¿Cómo están los tickets?', bom: '¿Qué 5 sistemas sumaron más tickets abiertos en el Service Desk en noviembre, y cuál fue la causa principal de cada uno?', porque: 'Un ranking corto, un período y la causa llevan directo a la acción del equipo.' },
    { ruim: '¿Y la disponibilidad?', bom: '¿Cuál fue la disponibilidad de cada sistema SAP en los últimos 3 meses, y cuáles quedaron por debajo del 99%?', porque: 'Tiene métrica, período y un límite: la respuesta ya muestra dónde actuar primero.' },
    { ruim: 'Costo de la nube', bom: '¿Cómo evolucionó el costo de la nube por ambiente semana a semana desde septiembre, comparado con el presupuesto?', porque: 'Una palabra suelta no dice qué medir; la versión buena trae el ambiente, el período y la referencia.' },
    { ruim: '¿Hubo incidente de seguridad?', bom: '¿Cuántas alertas de acceso indebido se registraron por sistema en noviembre, comparado con octubre?', porque: 'Pide el desglose y la comparación: muestra dónde el control necesita refuerzo.' },
    { ruim: 'Háblame de AMS.', bom: 'En ArcelorMittal en números, ¿qué hace ArcelorMittal Sistemas y qué empresas del grupo atiende?', porque: 'Pide la información pública correcta: la respuesta trae lo publicado, con la fuente.' },
  ],
};
