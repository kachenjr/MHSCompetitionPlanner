import type { AppSyncAuthorizerHandler } from 'aws-lambda';
import { SSMClient, GetParameterCommand } from '@aws-sdk/client-ssm';

// Code check. The client sends "role:CODEWORD" as the Authorization header. Two roles (Oct 29, simplified from the Invitational):
//   control - the Control word, works any time
//   crew    - the one day code every volunteer uses; works only between dayFrom and dayTo (so nobody can poke at it from home)
// Parameter Store (CODES_PARAM, the event's backend.codesParam) holds JSON: {"control":"WORD","day":"WORD","dayFrom":"2026-11-06T00:00:00-05:00","dayTo":"2026-11-08T00:00:00-05:00"}.
// A word can be a list (old and new both work while you switch). Change it in the AWS console; read here at most every 2 minutes.
// Several volunteer words, each with its own window (Nov 3: a test word that works now, the real word from Friday setup):
//   "days": [{"word":"TESTWORD","from":"2026-11-03T00:00:00-05:00","to":"2026-11-06T17:00:00-05:00"}, {"word":"REALWORD","from":"2026-11-06T17:00:00-05:00","to":"2026-11-08T02:00:00-05:00"}]
// "days" and the older "day"/"dayFrom"/"dayTo" can be used together; a word works when any of its windows is open.
type Role = 'control' | 'crew';
const norm = (t: string) => t.replace(/[^A-Z0-9]/gi, '').toUpperCase();
const ssm = new SSMClient({});
export interface Window { words: string[]; from: number; to: number }
export interface Codes { control: string[]; crew: Window[] }
let cache: { at: number; codes: Codes } | null = null;
const list = (v: unknown) => ([] as unknown[]).concat(v ?? []).map(c => norm(String(c))).filter(c => c.length >= 3);

export async function codes(): Promise<Codes> {
  if (cache && Date.now() - cache.at < 120_000) return cache.codes;
  try {
    const r = await ssm.send(new GetParameterCommand({ Name: process.env.CODES_PARAM! }));
    cache = { at: Date.now(), codes: parseCodes(JSON.parse(r.Parameter?.Value || '{}')) };
  } catch (e) { console.error('codes', e); if (!cache) return { control: [], crew: [] }; }   // keep the last good list if Parameter Store hiccups
  return cache!.codes;
}

/** The parameter's JSON -> words and windows (the older single day window and the "days" list) */
export function parseCodes(j: Record<string, unknown>): Codes {
  const t = (v: unknown, d: number) => { const n = Date.parse(String(v ?? '')); return isNaN(n) ? d : n; };
  const crew: Window[] = [];
  if (j.day) crew.push({ words: list(j.day), from: t(j.dayFrom, -Infinity), to: t(j.dayTo, Infinity) });
  for (const d of ([] as unknown[]).concat(j.days ?? [])) {
    const o = (d ?? {}) as Record<string, unknown>; const words = list(o.word ?? o.words);
    if (words.length) crew.push({ words, from: t(o.from, -Infinity), to: t(o.to, Infinity) });
  }
  return { control: list(j.control), crew };
}

export function allowed(c: Codes, role: string, code: string, now = Date.now()): boolean {
  if (role === 'control') return c.control.includes(code);
  if (role === 'crew') return c.crew.some(w => w.words.includes(code) && now >= w.from && now < w.to);
  return false;
}

export const handler: AppSyncAuthorizerHandler<{ role: Role }> = async (event) => {
  const raw = (event.authorizationToken || '').replace(/^Bearer\s+/i, '');
  const i = raw.indexOf(':'); const role = raw.slice(0, i) as Role; const code = norm(raw.slice(i + 1));
  if (i < 0 || !code) return { isAuthorized: false, ttlOverride: 0 };
  return allowed(await codes(), role, code) ? { isAuthorized: true, resolverContext: { role }, ttlOverride: 300 } : { isAuthorized: false, ttlOverride: 0 };
};
