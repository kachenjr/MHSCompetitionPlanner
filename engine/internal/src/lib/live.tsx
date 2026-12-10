// Live event-day state, rebuilt from the Activity log. One provider per signed-in screen.
import { createContext, useContext, useEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import { personLabel, type Session } from './auth';
import { roleById } from '@site/lib/volunteers';
import { getBackend, type Activity, type ActivityIn, type Backend, type Position } from './backend';
import { alertUser } from './notify';
import { taskById } from '../data/setupTasks';
import { BANDS, LANES, SITE, fmtShort, type Lane, type LaneStatus, type Pt } from '@site/lib/site';

export interface BayState { status: 'left' | 'issue'; note?: string; actualBand?: string; by: string; et: number }
export interface Live {
  checkins: Record<string, { by: string; et: number }>;    // director (band) checked in at a director check-in table
  trucksIn: Record<string, { by: string; et: number; spot?: string }>;   // spot: the bays the school took, 'A3 A4' (see lib/spots.ts)
  vols: Record<string, { name: string; job: string; since: number; out?: number }>;   // phone tag ('7F3') -> volunteer check-in (VOL_IN / VOL_JOB / VOL_OUT)    // the school's trucks are in (gate, truck lots, bay pop-up)
  bays: Record<string, BayState>;
  trucks: Record<string, { gone: boolean; by: string; et: number }>;
  guides: Record<string, string>;              // guide name -> band
  bandLoc: Record<string, { to: string; label: string; by: string; et: number }>;
  people: Record<string, Person>;              // card label (Parking 3) -> who is holding it
  posts: Record<string, { post: string; job?: string; et: number }>;          // parking card -> where they are standing
  checkouts: Record<string, { by: string; et: number; id: string }>;   // school -> left the site
  lanes: Record<string, { status: LaneStatus; by: string; et: number }>;
  tasks: Record<string, { state: 'on' | 'done'; by: string; name?: string; et: number; id: string }>;   // 'setup:T1' -> who is on it / who finished it   // Lot B lane id -> status
  lotFull: { full: boolean; by: string; et: number } | null;
  feed: Activity[];                            // newest first
}
export interface Person { card: string; name?: string; role: string; since: number; lastEt: number; last: string }
export const labelOf = (L: Live, card: string) => personLabel(card, L.people[card]?.name);
const empty = (): Live => ({ checkins: {}, trucksIn: {}, vols: {}, bays: {}, trucks: {}, guides: {}, bandLoc: {}, people: {}, posts: {}, checkouts: {}, lanes: {}, tasks: {}, lotFull: null, feed: [] });

/** A phone's tag ('Parking 7F3' -> '7F3'): the same on every role, so a volunteer who changes job (and screens) stays one row. */
const phone = (actor: string) => actor.split(' ').pop() ?? actor;
export function reduce(acts: Activity[]): Live {
  const L = empty(); const undone = new Set(acts.filter(a => a.kind === 'UNDO').map(a => String(a.data?.target ?? '')));
  // Start fresh (Control): everything before the latest RESET that hasn't been undone is ignored (names typed on first sign-in are kept).
  const sorted = [...acts].sort((a, b) => a.at.localeCompare(b.at));
  const lastReset = [...sorted].reverse().find(a => a.kind === 'RESET' && !undone.has(a.id));
  const list = lastReset ? sorted.filter(a => a.at >= lastReset.at || a.kind === 'HELLO') : sorted;
  for (const a of list) {
    if (a.kind === 'UNDO') continue;
    if (a.actor) { const p = L.people[a.actor] ?? { card: a.actor, role: a.actorRole, since: a.et, lastEt: a.et, last: '' };
      if (a.actorName) p.name = a.actorName; p.lastEt = a.et; if (a.kind !== 'HELLO') p.last = describe(a); L.people[a.actor] = p; }
    if (undone.has(a.id)) continue;
    const who = { by: personLabel(a.actor, a.actorName), et: a.et };
    switch (a.kind) {
      case 'CHECKIN': if (a.band) L.checkins[a.band] = who; break;
      case 'TRUCKS_IN': if (a.band) L.trucksIn[a.band] = { ...who, spot: (a.data?.spot as string) || undefined }; break;
      case 'SPOT': if (a.band && L.trucksIn[a.band]) L.trucksIn[a.band] = { ...L.trucksIn[a.band], spot: a.text || undefined }; break;
      case 'VOL_IN': if (a.actor) L.vols[phone(a.actor)] = { name: a.actorName ?? a.actor, job: a.text ?? '', since: a.et }; break;
      case 'VOL_JOB': { const k = a.actor && phone(a.actor); if (k && L.vols[k]) L.vols[k] = { ...L.vols[k], job: a.text ?? L.vols[k].job }; break; }
      case 'VOL_OUT': { const k = a.actor && phone(a.actor); if (k && L.vols[k]) L.vols[k] = { ...L.vols[k], out: a.et }; break; }
      case 'BAY_LEFT': if (a.bay) L.bays[a.bay] = { status: 'left', ...who }; break;
      case 'BAY_ISSUE': if (a.bay) L.bays[a.bay] = { status: 'issue', note: a.text ?? undefined, actualBand: (a.data?.actualBand as string) || undefined, ...who }; break;
      case 'BAY_CLEAR': if (a.bay) delete L.bays[a.bay]; break;
      case 'BAY_BACK': if (a.band) { delete L.bays[a.band]; for (const t of BANDS.find(b => b.name === a.band)?.trucks ?? []) delete L.trucks[t.id]; } break;   // trucks are back
      case 'BAY_RESET': if (a.band) { delete L.bays[a.band]; delete L.trucksIn[a.band]; for (const t of BANDS.find(b => b.name === a.band)?.trucks ?? []) delete L.trucks[t.id]; } break;   // empty again
      case 'TRUCK_GONE': if (a.truck) L.trucks[a.truck] = { gone: true, ...who }; break;
      case 'TRUCK_BACK': if (a.truck) delete L.trucks[a.truck]; break;
      case 'GUIDE_ASSIGN': if (a.actor) { if (a.band) L.guides[a.actor] = a.band; else delete L.guides[a.actor]; } break;
      case 'POST': if (a.actor) { if (a.text) L.posts[a.actor] = { post: a.text, job: (a.data?.job as string) || undefined, et: a.et }; else delete L.posts[a.actor]; } break;
      case 'CHECKOUT': if (a.band) L.checkouts[a.band] = { ...who, id: a.id }; break;
      case 'LANE': if (a.bay && ['open', 'filling', 'full'].includes(a.text ?? '')) L.lanes[a.bay] = { status: a.text as LaneStatus, ...who }; else if (a.bay) delete L.lanes[a.bay]; break;
      case 'LOT_FULL': L.lotFull = { full: a.text === 'full', ...who }; break;
      case 'TASK': { const k = `${a.data?.phase ?? 'setup'}:${a.data?.task ?? ''}`; if (a.text === 'on' || a.text === 'done') L.tasks[k] = { state: a.text, by: a.actor, name: a.actorName ?? undefined, et: a.et, id: a.id }; else delete L.tasks[k]; break; }
      case 'BAND_MOVE': if (a.band) L.bandLoc[a.band] = { to: String(a.data?.to ?? ''), label: String(a.data?.label ?? a.text ?? ''), ...who }; break;
    }
  }
  L.feed = list.filter(a => !undone.has(a.id) && a.kind !== 'UNDO' && (a.kind !== 'HELLO' || !lastReset || a.at >= lastReset.at)).reverse();
  return L;
}

export const forMe = (a: Activity, s: Session) => a.kind === 'MESSAGE' && (a.to === 'all' || a.to === `role:${s.role}` || a.to === `user:${s.name}`);

const bays = (s: string) => { const ids = s.trim().split(/\s+/).filter(Boolean); return ids.length > 1 ? `Bays ${ids.join(', ')}` : `Bay ${ids[0] ?? '?'}`; };
/** One-line description of an activity, for feeds and notifications. */
export function describe(a: Activity): string {
  switch (a.kind) {
    case 'CHECKIN': return `${a.band}: director checked in`;
    case 'TRUCKS_IN': return `${a.band}: trucks in${a.data?.spot ? ` (${bays(String(a.data.spot))})` : ''}`;
    case 'SPOT': return `${a.band}: moved to ${bays(a.text ?? '')}`;
    case 'BAY_BACK': return `${a.band}: trucks back in the bay`;
    case 'BAY_RESET': return `${a.band}: bay reset to empty`;
    case 'RESET': return 'Started fresh: earlier test data is ignored (undo this line to bring it back)';
    case 'VOL_IN': return `${a.actorName ?? 'A volunteer'} checked in (${roleById(a.text ?? '')?.title ?? a.text})`;
    case 'VOL_JOB': return `${a.actorName ?? 'A volunteer'} switched to ${roleById(a.text ?? '')?.title ?? a.text}`;
    case 'VOL_OUT': return `${a.actorName ?? 'A volunteer'} checked out`;
    case 'BAY_LEFT': return `${a.bay}: trucks have left the bay`;
    case 'BAY_ISSUE': return `${a.bay}: issue${a.data?.actualBand ? ` — ${a.data.actualBand} is parked there` : ''}${a.text ? ` (${a.text})` : ''}`;
    case 'BAY_CLEAR': return `${a.bay}: back to normal`;
    case 'TRUCK_GONE': return `${a.truck} has left`;
    case 'TRUCK_BACK': return `${a.truck} marked back on site`;
    case 'GUIDE_ASSIGN': return a.band ? `${a.actor} is guiding ${a.band}` : `${a.actor} stopped guiding`;
    case 'BAND_MOVE': return `${a.band} moving to ${a.data?.label ?? a.text ?? 'next stop'}`;
    case 'TASK': { const t = taskById(String(a.data?.task ?? '')); const ph = a.data?.phase === 'teardown' ? 'teardown' : 'setup'; const who = a.actorName ?? a.actor;
      return a.text === 'done' ? `${who} finished ${ph}: ${t?.title ?? a.data?.task}` : a.text === 'on' ? `${who} is on ${ph}: ${t?.title ?? a.data?.task}` : `${ph}: ${t?.title ?? a.data?.task} is open again`; }
    case 'MESSAGE': return a.text ?? '';
    case 'HELLO': return `${a.actorName ?? a.actor} signed in`;
    case 'POST': return a.text ? `${a.actor} is at ${a.text}` : `${a.actor} left their post`;
    case 'CHECKOUT': return `${a.band} has left the site`;
    case 'LANE': return `Spectator lot ${LANES.find(l => l.id === a.bay)?.label ?? 'lane ' + a.bay}: ${a.text ?? 'cleared'}`;
    case 'LOT_FULL': return a.text === 'full' ? 'Spectator lot is FULL: send spectators to street parking' : 'Spectator lot has space again';
    default: return a.kind;
  }
}

/** Which new activities buzz this person's phone. */
function shouldAlert(a: Activity, s: Session, L: Live): boolean {
  if (a.actor === s.name || a.kind === 'HELLO') return false;
  if (a.kind === 'MESSAGE') return forMe(a, s);
  if (s.role === 'control') return !['GUIDE_ASSIGN', 'POST', 'LANE', 'TASK'].includes(a.kind);
  if (s.role === 'staff') return ['CHECKIN', 'TRUCKS_IN', 'BAY_LEFT', 'BAY_ISSUE', 'TRUCK_GONE', 'LOT_FULL'].includes(a.kind);
  if (s.role === 'guide') { const mine = L.guides[s.name]; return !!mine && a.band === mine && a.kind !== 'BAND_MOVE'; }
  return false;
}

interface Ctx { s: Session; live: Live; acts: Activity[]; positions: Record<string, Position>; backend: Backend | null; add: (a: ActivityIn) => Promise<void>; ready: boolean; error: string }
const C = createContext<Ctx | null>(null);
export function useLive() { const c = useContext(C); if (!c) throw new Error('LiveProvider missing'); return c; }
/** The live connection if this screen has one (the setup checklist's practice run opens without signing in), else null. */
export const useLiveOpt = () => useContext(C);

export function LiveProvider({ s, children }: { s: Session; children: ReactNode }) {
  const [acts, setActs] = useState<Activity[]>([]); const [positions, setPos] = useState<Record<string, Position>>({});
  const [backend, setB] = useState<Backend | null>(null); const [ready, setReady] = useState(false); const [error, setErr] = useState('');
  const seen = useRef(new Set<string>()); const liveRef = useRef<Live>(empty());
  useEffect(() => {
    let off1 = () => {}, off2 = () => {}, alive = true;
    getBackend(s).then(async b => {
      if (!alive) return; setB(b);
      off1 = b.onActivity(a => {
        if (seen.current.has(a.id)) return; seen.current.add(a.id);
        setActs(prev => [...prev, a]);
        const L = liveRef.current;
        const by = personLabel(a.actor, a.actorName);
        if (shouldAlert(a, s, L)) alertUser(a.kind === 'MESSAGE' ? `Message from ${by}` : describe(a), a.kind === 'MESSAGE' ? a.text ?? '' : `${by} · ${fmtShort(a.et)}`, a.kind === 'BAY_ISSUE' || a.kind === 'MESSAGE' || (a.kind === 'LOT_FULL' && a.text === 'full') ? 'alert' : 'info');
      });
      off2 = b.onPosition(p => setPos(prev => ({ ...prev, [p.id]: p })));
      try {
        const [l, ps] = await Promise.all([b.list(), b.listPositions()]);
        l.forEach(a => seen.current.add(a.id)); setActs(prev => { const ids = new Set(l.map(x => x.id)); return [...l, ...prev.filter(x => !ids.has(x.id))]; });
        setPos(Object.fromEntries(ps.map(p => [p.id, p]))); setReady(true);
      } catch (e) { setErr(String((e as Error).message || e)); setReady(true); }
    });
    return () => { alive = false; off1(); off2(); };
  }, [s.token]);
  const live = useMemo(() => reduce(acts), [acts]);
  liveRef.current = live;
  const add = async (a: ActivityIn) => { if (!backend) throw new Error('Not connected yet'); await backend.add({ ...a, actorName: s.display ?? null }); };
  // Tell everyone who is holding this card: once per typed name per page load, when the log doesn't already say so.
  const hello = useRef(new Set<string>());
  useEffect(() => {
    if (!ready || !backend || !s.display || hello.current.has(s.display)) return;
    hello.current.add(s.display);
    if (live.people[s.name]?.name === s.display) return;
    backend.add({ kind: 'HELLO', actorName: s.display }).catch(() => hello.current.delete(s.display!));
  }, [ready, backend, s.display, s.name, live]);
  return <C.Provider value={{ s, live, acts, positions, backend, add, ready, error }}>{children}</C.Provider>;
}

// ---------------------------------------------------------------- where bands can be
export interface Stop { key: string; label: string; at: (b: (typeof BANDS)[number]) => Pt }
const centroid = (ps: Pt[]): Pt => [ps.reduce((s, p) => s + p[0], 0) / ps.length, ps.reduce((s, p) => s + p[1], 0) / ps.length];
export const STOPS: Stop[] = [
  { key: 'lot', label: 'At the trucks', at: b => b.lotpt },
  { key: 'wu', label: 'Warm-up', at: b => centroid(SITE.layers.warmups[b.wu]) },
  { key: 'staging', label: 'Field staging', at: () => [677, -379] },
  { key: 'perform', label: 'On the field', at: () => centroid(SITE.layers.field) },
  { key: 'lot2', label: 'Back at the trucks', at: b => b.lotpt },
  { key: 'stands', label: 'In the stands', at: () => [805, -540] },
  { key: 'buses', label: 'At the buses', at: b => (b.buses[0]?.park ?? b.lotpt) as Pt },
  { key: 'done', label: 'Off the field (guide finished)', at: () => centroid(SITE.layers.field) },
];
export const stopLabel = (key: string, b?: (typeof BANDS)[number]) => { const s = STOPS.find(x => x.key === key); if (!s) return key; return s.key === 'wu' && b ? `Warm-up ${b.wu}` : s.label; };

/** A lane's status right now: what the crew last tapped, else the default. Every lane starts Open, except the lanes that are
 *  truck Lot B until the trucks leave (Lane 2): those start Closed until someone opens them. */
export type LaneNow = LaneStatus | 'closed';
export const laneNow = (L: Live, l: Lane): LaneNow => L.lanes[l.id]?.status ?? (l.opens !== undefined ? 'closed' : 'open');
/** Lanes that must be Full before the whole-lot FULL alert makes sense (not handicap, not still closed for trucks) */
export const lotLanes = (L: Live) => LANES.filter(l => l.id !== 'HC' && laneNow(L, l) !== 'closed');
