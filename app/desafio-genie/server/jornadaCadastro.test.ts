import express, { type NextFunction, type Request, type Response } from 'express';
import type { AddressInfo } from 'node:net';
import { afterEach, describe, expect, it } from 'vitest';
import { rotasJornada } from './jornada';

type Q = (sql: string, params?: unknown[]) => Promise<{ rows: Record<string, unknown>[] }>;
let fechar: (() => void) | null = null;
afterEach(() => { fechar?.(); fechar = null; });

/** The journey routes with a fake database: `registrado` says whether the person finished the sign-up. */
function subirJornada(registrado: boolean, extra: Record<string, unknown> = {}) {
  const escritas: string[] = [];
  const q: Q = (sql) => {
    if (/SELECT 1 FROM \S+\.participante WHERE email = \$1 AND registrado_em IS NOT NULL/.test(sql)) return Promise.resolve({ rows: registrado ? [{ '?column?': 1 }] : [] });
    if (/^\s*(INSERT|UPDATE)/.test(sql)) escritas.push(sql);
    return Promise.resolve({ rows: [] });
  };
  const app = express();
  app.use(express.json());
  const wrap = (fn: (req: Request, res: Response) => Promise<void>) => (req: Request, res: Response, next: NextFunction) => { fn(req, res).catch(next); };
  rotasJornada(app, { q, S: 'desafio', userOf: () => 'ana@arcelormittal.com.br', hoje: () => '2026-12-11', hojeVale: () => '2026-12-11', isEmbaixador: () => false, wrap, idiomaDe: () => 'pt', ...extra } as unknown as Parameters<typeof rotasJornada>[1]);
  const srv = app.listen(0);
  fechar = () => srv.close();
  const url = `http://127.0.0.1:${(srv.address() as AddressInfo).port}`;
  const post = (rota: string, corpo: unknown) => fetch(url + rota, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(corpo) });
  return { post, escritas };
}

const INSCRICAO = { tema: 'Custo de estoque', casoId: null, fonte: 'genie_one', problema: 'Estoque parado', camiseta: 'M', unidade: 'Tubarão' };

describe('sem cadastro, nada da jornada é gravado', () => {
  it('recusa a inscrição no pitch sem cadastro (409) e não grava', async () => {
    const s = subirJornada(false);
    const r = await s.post('/api/jornada/inscricao', INSCRICAO);
    expect(r.status).toBe(409);
    expect(((await r.json()) as { error: string }).error).toBe('Faça o cadastro no início do app (nome e área) antes de continuar.');
    expect(s.escritas).toHaveLength(0);
  });
  it('checks the sign-up before the body: an invalid body without sign-up is 409, not 400', async () => {
    const s = subirJornada(false);
    expect((await s.post('/api/jornada/inscricao', {})).status).toBe(409);
    expect((await s.post('/api/jornada/workshop', { workshop: 'nao-existe' })).status).toBe(409);
    expect((await s.post('/api/jornada/tenho-dados', { resposta: 'x' })).status).toBe(409);
  });
  it('recusa o workshop sem cadastro (409)', async () => {
    const s = subirJornada(false);
    expect((await s.post('/api/jornada/workshop', { workshop: 'nenhum' })).status).toBe(409);
    expect(s.escritas).toHaveLength(0);
  });
  it('recusa "tenho dados" sem cadastro (409), em vez de perder a resposta', async () => {
    const s = subirJornada(false);
    expect((await s.post('/api/jornada/tenho-dados', { resposta: true })).status).toBe(409);
    expect(s.escritas).toHaveLength(0);
  });
  it('com cadastro, grava o "tenho dados" e o workshop', async () => {
    const s = subirJornada(true);
    expect((await s.post('/api/jornada/tenho-dados', { resposta: true })).status).toBe(200);
    expect((await s.post('/api/jornada/workshop', { workshop: 'nenhum' })).status).toBe(200);
    expect(s.escritas.some((x) => x.includes('tenho_dados'))).toBe(true);
    expect(s.escritas.some((x) => x.includes('workshop'))).toBe(true);
  });
  it('com cadastro e corpo inválido, responde 400', async () => {
    const s = subirJornada(true);
    expect((await s.post('/api/jornada/inscricao', {})).status).toBe(400);
  });
});

describe('the pitch sign-up window uses the real date, not the simulated one', () => {
  it('an ambassador simulating a closed pitch can still sign up today', async () => {
    const s = subirJornada(true, { hoje: () => '2099-01-01', hojeVale: () => '2026-12-11' });
    expect((await s.post('/api/jornada/inscricao', INSCRICAO)).status).toBe(200);
    expect(s.escritas.some((x) => x.includes('inscricao_pitch'))).toBe(true);
  });
  it('simulating an open pitch after it closed does not let anyone sign up', async () => {
    const s = subirJornada(true, { hoje: () => '2026-12-11', hojeVale: () => '2099-01-01' });
    expect((await s.post('/api/jornada/inscricao', INSCRICAO)).status).toBe(400);
    expect(s.escritas).toHaveLength(0);
  });
});
