// Data layer. Cloud mode = Amplify Data (AppSync + DynamoDB) with token auth and live subscriptions.
// Local mode (no amplify_outputs.json next to the site) = this browser only: localStorage + BroadcastChannel, so several tabs
// stay in sync for a rehearsal on one computer.
import type { Session } from './auth';
import { nowT } from '@site/lib/clock';

export type Kind = 'CHECKIN' | 'TRUCKS_IN' | 'BAY_LEFT' | 'BAY_ISSUE' | 'BAY_CLEAR' | 'TRUCK_GONE' | 'TRUCK_BACK' | 'GUIDE_ASSIGN' | 'BAND_MOVE' | 'MESSAGE' | 'UNDO' | 'HELLO'
  | 'POST' | 'CHECKOUT' | 'LANE' | 'LOT_FULL' | 'VOL_IN' | 'VOL_JOB' | 'VOL_OUT'
  | 'BAY_BACK' | 'BAY_RESET' | 'RESET' | 'TASK' | 'SPOT';   // SPOT: a school's trucks are in a different lane (band, text = spot)
    // TASK: setup/teardown checklist (text on|done|open, data {task, phase})   // bay: trucks back after 'left' / bay back to empty; RESET: start fresh (Control)   // volunteer self check-in: text = job id   // parking post, school left site, Lot B lane status, Lot B full switch
export interface ActivityIn { kind: Kind; actorName?: string | null; band?: string | null; bay?: string | null; truck?: string | null; to?: string | null; text?: string | null; data?: Record<string, unknown> }
export interface Activity extends ActivityIn { id: string; actor: string; actorRole: string; at: string; et: number }
export interface Position { id: string; band?: string | null; lat: number; lon: number; acc?: number | null; at: string }
/** Public snapshot of Lot B (one row per lane, plus id 'lot' for the full switch). Signed-in cards write it; anyone can read it. */
export interface LotRow { id: string; status: string; by?: string | null; at: string }
export interface Backend {
  mode: 'cloud' | 'local';
  list(): Promise<Activity[]>;
  add(a: ActivityIn): Promise<void>;
  onActivity(cb: (a: Activity) => void): () => void;
  listPositions(): Promise<Position[]>;
  setPosition(p: Omit<Position, 'id' | 'at'>): Promise<void>;
  onPosition(cb: (p: Position) => void): () => void;
  setLot(id: string, status: string): Promise<void>;
}

const uid = () => Math.random().toString(36).slice(2) + Date.now().toString(36);
type Row = { id: string; kind: string; band?: string | null; bay?: string | null; truck?: string | null; to?: string | null; text?: string | null; data?: string | null; actor: string; actorName?: string | null; actorRole: string; at: string };
const fromRow = (r: Row): Activity => { let d: Record<string, unknown> = {}; try { d = r.data ? JSON.parse(r.data) : {}; } catch { /* ignore */ }
  return { id: r.id, kind: r.kind as Kind, band: r.band, bay: r.bay, truck: r.truck, to: r.to, text: r.text, data: d, actor: r.actor, actorName: r.actorName ?? null, actorRole: r.actorRole, at: r.at, et: typeof d.et === 'number' ? d.et : 0 }; };

// ---------------------------------------------------------------- local (rehearsal) backend
class LocalBackend implements Backend {
  mode = 'local' as const;
  private ch = typeof BroadcastChannel !== 'undefined' ? new BroadcastChannel('invitational') : null;
  private subs = new Set<(a: Activity) => void>(); private psubs = new Set<(p: Position) => void>();
  constructor(private s: Session) {
    this.ch?.addEventListener('message', (e) => { const m = e.data; if (m?.type === 'a') this.subs.forEach(f => f(m.a)); if (m?.type === 'p') this.psubs.forEach(f => f(m.p)); });
    addEventListener('storage', (e) => { if (e.key === 'invitational.log' && !this.ch) this.list().then(l => l.length && this.subs.forEach(f => f(l[l.length - 1]))); });
  }
  private read<T>(k: string): T[] { try { return JSON.parse(localStorage.getItem(k) || '[]'); } catch { return []; } }
  private write(k: string, v: unknown) { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* full or blocked */ } }
  async list() { return this.read<Row>('invitational.log').map(fromRow); }
  async add(a: ActivityIn) {
    const row: Row = { id: uid(), kind: a.kind, band: a.band ?? null, bay: a.bay ?? null, truck: a.truck ?? null, to: a.to ?? null, text: a.text ?? null,
      data: JSON.stringify({ ...(a.data || {}), et: nowT() }), actor: this.s.name, actorName: a.actorName ?? null, actorRole: this.s.role, at: new Date().toISOString() };
    const log = this.read<Row>('invitational.log'); log.push(row); this.write('invitational.log', log);
    const act = fromRow(row); this.subs.forEach(f => f(act)); this.ch?.postMessage({ type: 'a', a: act });
  }
  onActivity(cb: (a: Activity) => void) { this.subs.add(cb); return () => { this.subs.delete(cb); }; }
  async listPositions() { return this.read<Position>('invitational.pos'); }
  async setPosition(p: Omit<Position, 'id' | 'at'>) {
    const pos: Position = { ...p, id: this.s.name, at: new Date().toISOString() };
    const all = this.read<Position>('invitational.pos').filter(x => x.id !== pos.id); all.push(pos); this.write('invitational.pos', all);
    this.psubs.forEach(f => f(pos)); this.ch?.postMessage({ type: 'p', p: pos });
  }
  onPosition(cb: (p: Position) => void) { this.psubs.add(cb); return () => { this.psubs.delete(cb); }; }
  async setLot(id: string, status: string) {
    const all = this.read<LotRow>('invitational.lot').filter(x => x.id !== id); all.push({ id, status, by: this.s.name, at: new Date().toISOString() }); this.write('invitational.lot', all);
  }
}

// ---------------------------------------------------------------- cloud (Amplify) backend
async function cloudBackend(s: Session, outputs: Record<string, unknown>): Promise<Backend> {
  const { Amplify } = await import('aws-amplify');
  const { generateClient } = await import('aws-amplify/data');
  Amplify.configure(outputs);
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const client: any = generateClient({ authMode: 'lambda', authToken: s.token });
  const M = client.models;
  return {
    mode: 'cloud',
    async list() {
      const out: Activity[] = []; let nextToken: string | null | undefined = undefined;
      do { const r: { data: Row[]; nextToken?: string | null; errors?: unknown } = await M.Activity.list({ limit: 1000, nextToken });
        if (r.errors) { console.error(r.errors); rejected(r.errors); } out.push(...(r.data || []).map(fromRow)); nextToken = r.nextToken; } while (nextToken);
      return out;
    },
    async add(a) {
      const r = await M.Activity.create({ kind: a.kind, band: a.band ?? null, bay: a.bay ?? null, truck: a.truck ?? null, to: a.to ?? null, text: a.text ?? null,
        data: JSON.stringify({ ...(a.data || {}), et: nowT() }), actor: s.name, actorName: a.actorName ?? null, actorRole: s.role, at: new Date().toISOString() });
      if (r.errors) { console.error(r.errors); rejected(r.errors); throw new Error('Could not save — check the connection'); }
    },
    onActivity(cb) { const sub = M.Activity.onCreate().subscribe({ next: (r: Row) => cb(fromRow(r)), error: (e: unknown) => console.error(e) }); return () => sub.unsubscribe(); },
    async listPositions() { const r = await M.GuidePosition.list({ limit: 1000 }); return (r.data || []) as Position[]; },
    async setPosition(p) {
      const row = { id: s.name, band: p.band ?? null, lat: p.lat, lon: p.lon, acc: p.acc ?? null, at: new Date().toISOString() };
      const u = await M.GuidePosition.update(row); if (u.errors || !u.data) await M.GuidePosition.create(row);
    },
    onPosition(cb) {
      const a = M.GuidePosition.onCreate().subscribe({ next: (p: Position) => cb(p), error: (e: unknown) => console.error(e) });
      const b = M.GuidePosition.onUpdate().subscribe({ next: (p: Position) => cb(p), error: (e: unknown) => console.error(e) });
      return () => { a.unsubscribe(); b.unsubscribe(); };
    },
    async setLot(id, status) {
      if (!M.LotStatus) return;   // backend not redeployed with the LotStatus table yet: the Activity log still has it
      const row = { id, status, by: s.name, at: new Date().toISOString() };
      const u = await M.LotStatus.update(row); if (u.errors || !u.data) { const c = await M.LotStatus.create(row); if (c.errors) console.error(c.errors); }
    },
  };
}

let outputs: Promise<Record<string, unknown> | null> | null = null;
function loadOutputs() {
  return outputs ??= (async () => {
    try { const r = await fetch('./amplify_outputs.json', { cache: 'no-store' }); if (r.ok) { const j = await r.json(); if (j && j.data) return j; } } catch { /* none */ }
    return null;
  })();
}
/** Is this "role:CODE" token accepted by the server? 'local' = no backend (rehearsal). Throws if the server can't be reached. */
export async function checkToken(token: string): Promise<boolean | 'local'> {
  const o = await loadOutputs(); if (!o) return 'local';
  const { Amplify } = await import('aws-amplify'); const { generateClient } = await import('aws-amplify/data');
  Amplify.configure(o);
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const client: any = generateClient({ authMode: 'lambda', authToken: token });
  try { const r = await client.models.Activity.list({ limit: 1 }); return !r.errors?.length; }
  catch (e) { if (/unauthori[sz]ed|401/i.test(String((e as Error)?.message ?? e) + JSON.stringify(e))) return false; throw e; }
}
/** The code this phone signed in with was changed in Parameter Store: sign out so the person signs in with the new one. */
function rejected(errors: unknown) {
  if (!/unauthori[sz]ed/i.test(JSON.stringify(errors ?? ''))) return;
  try { localStorage.removeItem('invitational.session'); sessionStorage.removeItem('invitational.session'); dispatchEvent(new Event('invitational-session')); dispatchEvent(new Event('invitational-code-changed')); } catch { /* ignore */ }
}

let cached: Promise<Backend> | null = null; let cachedFor = '';
export function getBackend(s: Session): Promise<Backend> {
  const key = `${s.token}|${s.role}|${s.name}`;   // one day code, many roles: a job switch gets a backend with the new identity
  if (cached && cachedFor === key) return cached;
  cachedFor = key;
  cached = (async () => {
    const o = await loadOutputs();
    return o && !s.preview ? await cloudBackend(s, o) : new LocalBackend(s);   // a preview session never reaches the server
  })();
  return cached;
}
