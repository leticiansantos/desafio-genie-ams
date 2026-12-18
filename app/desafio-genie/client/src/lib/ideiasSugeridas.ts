import type { Idioma } from '../i18n';

/**
 * Ready-made ideas for the Genie Pitch sign-up, for people who do not know what to present: one for the person's area and
 * one generic. No area has its own data in the lake yet, so every idea uses only the public data of "ArcelorMittal em
 * números" (quarterly results, units by segment, company figures, ESG goals, strategic highlights), all seen in Genie One.
 */
export interface IdeiaSugerida { tema: string; problema: string }
type Texto = Record<Idioma, IdeiaSugerida>;

const GENERICA: Texto = {
  pt: { tema: 'A ArcelorMittal em números para o meu time', problema: 'Mostrar, em três perguntas ao Genie One, os resultados do último trimestre, as unidades no Brasil e os destaques do ano, para apresentar ao meu time sem montar slides.' },
  en: { tema: 'ArcelorMittal in numbers for my team', problema: 'Show, in three questions to Genie One, the latest quarter results, the units in Brazil and the highlights of the year, to present to my team without building slides.' },
  es: { tema: 'ArcelorMittal en números para mi equipo', problema: 'Mostrar, en tres preguntas a Genie One, los resultados del último trimestre, las unidades en Brasil y los destacados del año, para presentar a mi equipo sin armar diapositivas.' },
};

/** Keyword of the area name (lower case, no accents) to its idea. */
const POR_AREA: [RegExp, Texto][] = [
  [/service desk/, {
    pt: { tema: 'Respostas prontas sobre a empresa', problema: 'Mostrar o Genie respondendo as perguntas sobre a ArcelorMittal (unidades, pessoas, resultados) que hoje chegam ao Service Desk e são respondidas à mão.' },
    en: { tema: 'Ready answers about the company', problema: 'Show Genie answering the questions about ArcelorMittal (units, people, results) that reach the Service Desk today and are answered by hand.' },
    es: { tema: 'Respuestas listas sobre la empresa', problema: 'Mostrar a Genie respondiendo las preguntas sobre ArcelorMittal (unidades, personas, resultados) que hoy llegan al Service Desk y se responden a mano.' },
  }],
  [/sap/, {
    pt: { tema: 'Produção × expedição do Brasil', problema: 'Comparar a produção e a expedição de aço do segmento Brasil nos últimos trimestres e mostrar onde a diferença aumentou.' },
    en: { tema: 'Brazil production × shipments', problema: 'Compare the steel production and shipments of the Brazil segment in recent quarters and show where the gap grew.' },
    es: { tema: 'Producción × despachos de Brasil', problema: 'Comparar la producción y los despachos de acero del segmento Brasil en los últimos trimestres y mostrar dónde creció la diferencia.' },
  }],
  [/infraestrutura|cloud/, {
    pt: { tema: 'O mapa das unidades que a TI atende', problema: 'Mostrar em que cidades e estados ficam as unidades da ArcelorMittal no Brasil, por segmento, para planejar o atendimento de infraestrutura.' },
    en: { tema: 'The map of the units IT supports', problema: 'Show in which cities and states the ArcelorMittal units in Brazil are, by segment, to plan the infrastructure support.' },
    es: { tema: 'El mapa de las unidades que atiende TI', problema: 'Mostrar en qué ciudades y estados están las unidades de ArcelorMittal en Brasil, por segmento, para planificar la atención de infraestructura.' },
  }],
  [/seguranca da informacao/, {
    pt: { tema: 'Segurança e governança em números', problema: 'Ver os indicadores de segurança e de governança da ArcelorMittal Brasil e como eles se comparam com as metas publicadas.' },
    en: { tema: 'Safety and governance in numbers', problema: 'See the safety and governance indicators of ArcelorMittal Brazil and how they compare with the published goals.' },
    es: { tema: 'Seguridad y gobernanza en números', problema: 'Ver los indicadores de seguridad y gobernanza de ArcelorMittal Brasil y cómo se comparan con las metas publicadas.' },
  }],
  [/dados e analytics|analytics/, {
    pt: { tema: 'EBITDA por tonelada: Brasil × grupo', problema: 'Comparar o EBITDA por tonelada do Brasil com o do grupo nos últimos trimestres e mostrar em qual trimestre a diferença foi maior.' },
    en: { tema: 'EBITDA per tonne: Brazil × group', problema: 'Compare the EBITDA per tonne of Brazil with the group one in recent quarters and show in which quarter the gap was largest.' },
    es: { tema: 'EBITDA por tonelada: Brasil × grupo', problema: 'Comparar el EBITDA por tonelada de Brasil con el del grupo en los últimos trimestres y mostrar en qué trimestre la diferencia fue mayor.' },
  }],
  [/desenvolvimento|projetos/, {
    pt: { tema: 'Os investimentos que a TI vai apoiar', problema: 'Listar os investimentos e projetos anunciados pela ArcelorMittal no Brasil e em quais segmentos eles acontecem, para antecipar a demanda de sistemas.' },
    en: { tema: 'The investments IT will support', problema: 'List the investments and projects announced by ArcelorMittal in Brazil and in which segments they happen, to anticipate the demand for systems.' },
    es: { tema: 'Las inversiones que TI va a apoyar', problema: 'Listar las inversiones y proyectos anunciados por ArcelorMittal en Brasil y en qué segmentos ocurren, para anticipar la demanda de sistemas.' },
  }],
  [/governanca|contratos/, {
    pt: { tema: 'Metas ESG: onde estamos', problema: 'Mostrar as metas de clima, resíduos e pessoas, o valor de hoje e quanto falta para cada uma.' },
    en: { tema: 'ESG goals: where we stand', problema: 'Show the climate, waste and people goals, today\'s value and how much is left for each one.' },
    es: { tema: 'Metas ESG: dónde estamos', problema: 'Mostrar las metas de clima, residuos y personas, el valor de hoy y cuánto falta para cada una.' },
  }],
  [/financeiro|controladoria/, {
    pt: { tema: 'O trimestre do Brasil em 3 perguntas', problema: 'Mostrar vendas, EBITDA e expedição do segmento Brasil no 3T26, comparados com o 3T25, e explicar a maior variação.' },
    en: { tema: 'The Brazil quarter in 3 questions', problema: 'Show sales, EBITDA and shipments of the Brazil segment in 3Q26, compared with 3Q25, and explain the largest change.' },
    es: { tema: 'El trimestre de Brasil en 3 preguntas', problema: 'Mostrar ventas, EBITDA y despachos del segmento Brasil en el 3T26, comparados con el 3T25, y explicar la mayor variación.' },
  }],
  [/pessoas|rh/, {
    pt: { tema: 'Pessoas e segurança no Brasil', problema: 'Ver quantas pessoas a ArcelorMittal tem no Brasil, em quantos estados, e os indicadores de pessoas e de segurança do relatório.' },
    en: { tema: 'People and safety in Brazil', problema: 'See how many people ArcelorMittal has in Brazil, in how many states, and the people and safety indicators of the report.' },
    es: { tema: 'Personas y seguridad en Brasil', problema: 'Ver cuántas personas tiene ArcelorMittal en Brasil, en cuántos estados, y los indicadores de personas y de seguridad del informe.' },
  }],
];

const semAcento = (s: string) => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');

/** One idea for the area (the generic one when the area is not listed) and the generic one. */
export function ideiasSugeridas(area: string | null, idioma: Idioma): IdeiaSugerida[] {
  const a = semAcento(area ?? '');
  const daArea = POR_AREA.find(([re]) => re.test(a))?.[1];
  return daArea ? [daArea[idioma], GENERICA[idioma]] : [GENERICA[idioma]];
}
