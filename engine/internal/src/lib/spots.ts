// Parking bays (Jarrett, Nov 2): fixed, named places in the truck lots, the same whatever the plan. Lots A and B: two bays per
// lane, numbered from the top right (A1 = the top lane's right/front half, A2 its left/back half, A3/A4 the next lane down...).
// Lot C: one bay per stall, C1 (top) to C12. L1: the lane behind the school. A school is planned in one or more bays (site.json
// band.bays). The gate attendant picks the school that pulled in; the app suggests its bays (the plan's if they're open, else
// the nearest open bays in the same lot that fit its trucks) and the attendant can tap other bays; a choice that differs from the
// suggestion is confirmed first. TRUCKS_IN data.spot = 'A3' / 'A3 A4'. SPOT (text = bays) moves a school that's already in: the
// parking lead and manager, the truck attendants (golf carts) and Control (Jarrett, Nov 2: "Agreed, or Control").
// "Things happen day of" (Oct 29): a school in other bays is normal, not an error; the map shows it where it is.
import { BANDS, SITE, type Band, type ParkBay, type Pt } from '@site/lib/site';
import type { Live } from './live';

export const BAYS: ParkBay[] = SITE.parkBays ?? [];
export const BAY = new Map(BAYS.map(b => [b.id, b]));
const num = (id: string) => +id.slice(1);
export const sortBays = (ids: string[]) => [...ids].sort((a, b) => a[0].localeCompare(b[0]) || num(a) - num(b));
export const LOT_NAME: Record<string, string> = { A: 'Lot A', B: 'Lot B', C: 'Lot C', L: 'Lane behind the school' };
const PARKS = BANDS.filter(b => b.bays?.length && b.trucks.length);
export const plannedBays = (b: Band) => b.bays ?? [];
/** 'A3 A4' -> ['A3', 'A4'] (unknown ids dropped) */
export const parseBays = (s?: string | null) => s ? sortBays(s.split(/[\s,+]+/).filter(x => BAY.has(x))) : [];
export const spotText = (ids: string[]) => sortBays(ids).join(' ');
/** the bays a school is in now (recorded at the gate or moved since), else its planned bays */
export const baysOf = (L: Live, b: Band) => { const r = parseBays(L.trucksIn[b.name]?.spot); return r.length ? r : plannedBays(b); };
/** ['A3', 'A4'] -> 'Bays A3–A4'; ['C8'] -> 'Bay C8'; ['L1'] -> 'Bay L1 (lane behind the school)' */
export function bayText(ids: string[]): string {
  const s = sortBays(ids); if (!s.length) return 'no bay';
  if (s.length === 1) return s[0] === 'L1' ? 'Bay L1 (lane behind the school)' : `Bay ${s[0]}`;
  const run = s.every((x, i) => !i || (x[0] === s[i - 1][0] && num(x) === num(s[i - 1]) + 1));
  return run ? `Bays ${s[0]}–${s[s.length - 1]}` : `Bays ${s.join(', ')}`;
}
export const lotOf = (ids: string[]) => ids[0]?.[0] ?? '';
/** 'Lot A · Bays A3–A4' */
export const whereText = (ids: string[]) => lotOf(ids) === 'L' ? bayText(ids) : `${LOT_NAME[lotOf(ids)] ?? ''} · ${bayText(ids)}`;

/** the school's trucks are on site and parked (not marked left / checked out / every truck gone) */
export const parked = (L: Live, b: Band) => !!L.trucksIn[b.name] && L.bays[b.name]?.status !== 'left' && !L.checkouts[b.name] && !(b.trucks.length && b.trucks.every(t => L.trucks[t.id]?.gone));
/** how many schools the plan puts in a bay: 1, or 2 where two share one (Finneytown's trucks run into B12, Northwest's back bay) */
const CAP = new Map<string, number>(); for (const b of PARKS) for (const id of plannedBays(b)) CAP.set(id, (CAP.get(id) ?? 0) + 1);
export const capOf = (id: string) => Math.max(1, CAP.get(id) ?? 1);
/** bay -> schools parked in it now, in the order they arrived */
export function occupancy(L: Live): Map<string, Band[]> {
  const m = new Map<string, Band[]>();
  for (const b of PARKS.filter(b => parked(L, b)).sort((a, b) => L.trucksIn[a.name].et - L.trucksIn[b.name].et))
    for (const id of baysOf(L, b)) m.set(id, [...(m.get(id) ?? []), b]);
  return m;
}
/** schools the plan puts in a bay that haven't come in yet (it is held for them) */
export const heldFor = (L: Live, id: string) => PARKS.filter(o => plannedBays(o).includes(id) && !L.trucksIn[o.name] && !L.checkouts[o.name]);

export interface BayInfo { id: string; bay: ParkBay; who: Band[]; held: Band[]; state: 'open' | 'held' | 'taken' }
/** a bay as one school (me) would see it: taken (full with other schools), held (kept for a school still to come), or open */
export function bayInfo(L: Live, id: string, me?: Band, occ = occupancy(L)): BayInfo {
  const who = (occ.get(id) ?? []).filter(x => x.name !== me?.name); const held = heldFor(L, id).filter(x => x.name !== me?.name);
  const room = capOf(id) - who.length;
  return { id, bay: BAY.get(id)!, who, held, state: room <= 0 ? 'taken' : held.length >= room ? 'held' : 'open' };
}
/** Lots A/B: trucks come in from the west (back) and pull east, so a front bay (odd) can't be reached once its back bay has trucks */
const partner = (id: string) => `${id[0]}${num(id) % 2 ? num(id) + 1 : num(id) - 1}`;
const isAB = (id: string) => id[0] === 'A' || id[0] === 'B';
const isFront = (id: string) => isAB(id) && num(id) % 2 === 1;
/** what's wrong with putting a school in these bays (none: []); w = how bad (1000: can't, 100: blocks a school still to come, 10: held) */
export function issues(L: Live, b: Band, ids: string[], occ = occupancy(L)): { w: number; text: string }[] {
  const out: { w: number; text: string }[] = []; const set = new Set(ids); const names = (xs: Band[]) => xs.map(o => o.name).join(' and ');
  for (const id of ids) {
    const x = bayInfo(L, id, b, occ);
    if (x.state === 'taken') out.push({ w: 1000, text: `${id} has ${names(x.who)} in it` });
    else if (x.state === 'held') out.push({ w: 10, text: `${id} is held for ${names(x.held)} (not in yet)` });
    if (isFront(id) && !set.has(partner(id))) { const back = bayInfo(L, partner(id), b, occ); if (back.who.length) out.push({ w: 1000, text: `${names(back.who)} in ${partner(id)} is in the way: trucks can't get past to ${id}` }); }
    if (isAB(id) && !isFront(id) && !set.has(partner(id))) { const f = bayInfo(L, partner(id), b, occ);
      if (!f.who.length && f.held.length) out.push({ w: 100, text: `it boxes in ${partner(id)}, held for ${names(f.held)} (their trucks couldn't get past)` }); }
  }
  const lots = new Set(ids.map(id => id[0])); if (lots.size > 1) out.push({ w: 1000, text: 'those bays are in different lots' });
  if (!fits(b, ids)) out.push({ w: 1000, text: `${b.name}'s trucks may not fit (about ${Math.round(needFt(b))} ft; ${bayText(ids)} ${ids.length > 1 ? 'are' : 'is'} about ${Math.round(lenOf(ids))} ft)` });
  return out;
}
export const problems = (L: Live, b: Band, ids: string[], occ = occupancy(L)) => issues(L, b, ids, occ).map(x => x.text);
/** feet of lane a school's trucks take, nose to tail with 10 ft between (as the plan) */
export const needFt = (b: Band) => b.trucks.reduce((s, t) => s + t.len, 0) + 10 * Math.max(0, b.trucks.length - 1) + 4;
const lenOf = (ids: string[]) => ids.reduce((s, id) => s + (BAY.get(id)?.len ?? 0), 0);
/** Lot C: one stall per trailer / semi (box trucks and cars can share); A/B and L1: by length */
const stallsNeeded = (b: Band) => { const p = plannedBays(b); return lotOf(p) === 'C' ? p.length : Math.max(1, b.trucks.filter(t => t.kind !== 'box').length || 1); };
export const fits = (b: Band, ids: string[]) => !ids.length ? false : lotOf(ids) === 'C' ? ids.length >= stallsNeeded(b) : lenOf(ids) >= needFt(b) - 2;

const centre = (ids: string[]): Pt => { const ps = ids.flatMap(id => BAY.get(id)?.pts ?? []); return [ps.reduce((s, p) => s + p[0], 0) / ps.length, ps.reduce((s, p) => s + p[1], 0) / ps.length]; };
/** groups of bays a school could take in a lot: A/B one bay or a whole lane; C runs of stalls; L1 */
function groups(lot: string, b: Band): string[][] {
  const ids = BAYS.filter(x => x.lot === lot).map(x => x.id);
  if (lot === 'L') return [['L1']];
  if (lot === 'C') { const n = stallsNeeded(b); const out: string[][] = []; for (let i = 0; i + n <= ids.length; i++) out.push(ids.slice(i, i + n)); return out; }
  return [...ids.map(id => [id]), ...ids.filter(isFront).map(id => [id, partner(id)])];
}
/** The bays to suggest for a school pulling in: its planned bays if nothing's wrong with them, else the closest open bays in the
 *  same lot that fit (a single bay before a whole lane, a front bay before a back one), then Lot A <-> Lot B (same gate). When
 *  nothing is open (early in the day every bay is held for someone), the least bad: a bay held for a school still to come before
 *  one that would box a school in; never one that's taken or can't be reached. */
export function suggestBays(L: Live, b: Band): string[] {
  const plan = plannedBays(b); if (!plan.length) return [];
  const occ = occupancy(L); if (!issues(L, b, plan, occ).length) return plan;
  const c0 = centre(plan); const lot = lotOf(plan); const far = (g: string[]) => Math.hypot(centre(g)[0] - c0[0], centre(g)[1] - c0[1]);
  const order = (g: string[], h: string[]) => g.length - h.length || far(g) - far(h) || (isFront(h[0]) ? 1 : 0) - (isFront(g[0]) ? 1 : 0);
  const lots = lot === 'A' ? ['A', 'B'] : lot === 'B' ? ['B', 'A'] : [lot];
  for (const l of lots) { const ok = groups(l, b).filter(g => fits(b, g) && !issues(L, b, g, occ).length).sort(order); if (ok.length) return ok[0]; }
  const cost = (g: string[]) => issues(L, b, g, occ).reduce((s, x) => s + x.w, 0) + far(g) / 20 + 5 * Math.max(0, g.length - plan.length);
  const all = [plan, ...lots.flatMap(l => groups(l, b))].filter(g => fits(b, g)).map(g => ({ g, c: cost(g) })).sort((x, y) => x.c - y.c || order(x.g, y.g));
  return all[0] && all[0].c < 1000 ? all[0].g : plan;
}
/** where to draw a school's planned trucks: moved from its planned front bay to the front bay it's in now (same lot only;
 *  null = another lot, the bays are filled but the trucks aren't drawn) */
export function shiftTo(L: Live, b: Band): ((p: Pt) => Pt) | null {
  const p = plannedBays(b), a = baysOf(L, b); if (!p.length || a.join() === p.join()) return q => q;
  if (lotOf(a) !== lotOf(p)) return null;
  const [ax, ay] = centre([p[0]]), [bx, by] = centre([a[0]]); return q => [q[0] + bx - ax, q[1] + by - ay];
}
/** can this phone move a school that's already in? (the gate attendant records where it parked; moves are for these jobs) */
export const MOVERS = ['parking-manager', 'parking-lead', 'gate-a-truck', 'gate-c-truck'];
export const canMove = (role: string, job?: string) => role === 'control' || (!!job && MOVERS.includes(job));
