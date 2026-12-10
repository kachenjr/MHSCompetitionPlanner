// Static plan data (exported from the simulation by pkg/build_site_data.py into events/<id>/app/site.json) and helpers to use it.
// Event-specific posts, directions, volunteer parking and exhibitions come from events/<id>/app/places.ts.
import raw from '@event/app/site.json';
import * as PLACES from '@event/app/places';

export type Pt = [number, number];
export type Leg = Pt[];
export interface Truck { id: string; kind: 'semi' | 'box' | 'trailer'; len: number; wid: number; park: [number, number, number]; routeIn: Leg; routeOut: Leg; tIn: number; tPark: number; tOut: number }
export interface Bus { id: string; drop: Pt; routeDrop: Leg; routeLot: Leg; park: Pt; tDrop: number; tLot: number | null }
export interface Step { key: string; t: number; label: string }
export interface Band {
  name: string; cls: string; students: number; checkin: number; wu: 'A' | 'B' | 'C'; wustart: number; perform: number;
  lotLabel: string; area: string; lotpt: Pt; bay: Pt[][]; trucks: Truck[]; buses: Bus[]; timeline: Step[];
  bays?: string[];   // parking bay ids (AA: 'A1', 'C8', 'L1'), see ParkBay
  walkIn: Leg; walkToWU: Leg | null; walkToField: Leg | null;
  onField?: Leg | null; walkBack?: Leg | null; walkToStands?: Leg | null; walkAfterAwards?: Leg[];
  props?: { in: Leg; stage: Leg; out: Leg } | null;
  gateIn?: string | null; gateOut?: string | null;   // where the trucks enter / leave campus
  logo?: string | null;   // field logo file under site/public/logos (null: none yet)
  host?: boolean; directorCheckin?: 'AB' | 'C' | null;   // host band (Miamisburg): no trucks or buses, starts at the band room
}
export interface Bay { name: string; style: string; pts: Pt[]; t0?: number; t1?: number }
/** A parking bay (Nov 2): a fixed, named place in the truck lots. Lots A/B: two per lane, A1 = top lane's right (front) half,
 *  A2 its left (back) half, ...; Lot C: one per stall, C1 (top) to C12; L1: the lane behind the school. len in feet. */
export interface ParkBay { id: string; lot: 'A' | 'B' | 'C' | 'L'; pts: Pt[]; len: number; label: string }
export interface SiteData {
  title: string; date: string; tz: string; t0: string; plan: string; version: string;
  map: { S: number; X0: number; Y0: number; W: number; H: number; img: string };
  geo: { lat0: number; lon0: number; ftPerDegLon: number; ftPerDegLat: number };
  layers: { warmups: Record<'A' | 'B' | 'C', Pt[]>; field: Pt[]; stands: { home: Pt[]; visitor: Pt[] }; staging: Pt[][]; busLot: Pt[]; spectatorEntrance?: Pt[];
    gates: Record<string, Pt[]>; paths: Record<string, Pt[]>; monitor: [number, number, string][];
    poi?: Partial<Record<'directorAB' | 'directorC' | 'volunteer' | 'hospitality' | 'restrooms' | 'flagPole' | 'picnic' | 'dumpsters', Pt[]>>; indoor?: Record<string, Pt[]> };
  bays: Bay[]; parkBays?: ParkBay[]; bands: Band[];
  spectators: { regularDay: number; regularEvening: number; handicap: number; lateOpens: number | null; awards: [number, number] };
}
export const SITE = raw as unknown as SiteData;
export const BANDS = SITE.bands;
// finals entries ("<School> (finals)", lib/finals.ts) register here so the guides app can look them up by name
export const EXTRA_BANDS: Band[] = [];
export const bandByName = (n: string) => BANDS.find(b => b.name === n) ?? EXTRA_BANDS.find(b => b.name === n);
export const slug = (n: string) => n.toLowerCase().replace(/[^a-z0-9]+/g, '-');
/** Volunteer parking for this event (events/<id>/app/places.ts; the options are in school/school.ts) */
export const VOL_PARKING = PLACES.VOL_PARKING;
/** Exhibition slots between classes (not scored); logo = file under the event's public/logos; park = where an exhibition's vehicle parks (park.t0-t1) */
export interface Exhibition { name: string; short?: string; t: number; end: number; logo: string; park?: { label: string; pts: Pt[]; t0: number; t1: number } }
export const EXHIBITIONS: Exhibition[] = PLACES.EXHIBITIONS;
export const bandBySlug = (s: string) => BANDS.find(b => slug(b.name) === s);

// local feet  <->  map image pixels
export const fx = (x: number) => (x - SITE.map.X0) * SITE.map.S;
export const fy = (y: number) => (SITE.map.Y0 - y) * SITE.map.S;
export const toPx = (p: Pt): Pt => [fx(p[0]), fy(p[1])];
export const ptsAttr = (ps: Pt[]) => ps.map(p => `${fx(p[0]).toFixed(1)},${fy(p[1]).toFixed(1)}`).join(' ');
// GPS -> local feet (same transform as the KML import)
export const geoToLocal = (lat: number, lon: number): Pt => [(lon - SITE.geo.lon0) * SITE.geo.ftPerDegLon, (lat - SITE.geo.lat0) * SITE.geo.ftPerDegLat];

// event times: minutes after 10:00 on the event day
const DAY_BEFORE = new Date(Date.parse(SITE.date + 'T12:00:00Z') - 864e5).toLocaleDateString('en-US', { weekday: 'short', timeZone: 'UTC' });   // 'Fri'
export const fmtT = (t: number): string => { if (t < -600) return `${DAY_BEFORE} ${fmtT(t + 1440)}`;   // the night before (AA setup: Friday 6:00-9:00 PM)
  const m = Math.round(t); const h = 10 + Math.floor(m / 60); const mm = ((m % 60) + 60) % 60; return `${((h + 11) % 12) + 1}:${String(mm).padStart(2, '0')} ${h < 12 ? 'AM' : 'PM'}`; };
export const fmtShort = (t: number) => fmtT(t).replace(/ [AP]M$/, '');
export const step = (b: Band, key: string) => b.timeline.find(s => s.key === key);
export const awardsOf = (b: Band) => step(b, 'awards')?.t ?? SITE.spectators.awards[1];
export const arrivalOf = (b: Band) => Math.min(...b.trucks.map(t => t.tIn), ...b.buses.map(x => x.routeDrop.length ? x.tDrop - 2 : 1e9), step(b, 'trucks_arrive')?.t ?? 1e9);

/** Plain-language truck and bus directions for a band, derived from its routes (the event's places.ts; field shows use the school's) */
export const directions = (b: Band) => PLACES.directions(b, SITE.layers.gates);

/** Bounding box (local feet) of a set of polylines, padded. */
export const centerOf = (ps: Pt[]): Pt => [ps.reduce((s, p) => s + p[0], 0) / ps.length, ps.reduce((s, p) => s + p[1], 0) / ps.length];
export function bbox(lines: Pt[][], pad = 40): [number, number, number, number] {
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (const l of lines) for (const [x, y] of l) { x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y); }
  return [x0 - pad, y0 - pad, x1 + pad, y1 + pad];
}
/** Trim a route to the part inside the campus (drop the long public-road approach). */
export function onCampus(leg: Leg): Leg { const i = leg.findIndex(p => p[1] < 372 && p[0] > 40 && p[0] < 1540); return i <= 0 ? leg : leg.slice(Math.max(0, i - 2)); }

// ---------------------------------------------------------------- parking posts and Lot B lanes
/** Where a parking card is standing. Schools are matched to a gate by the gate their trucks come in (gateIn) or leave by (gateOut). */
export interface Post { id: string; detail: string; lanes?: boolean; all?: boolean; gates?: string[] }
export const POSTS: Post[] = PLACES.POSTS;
export const postOf = (id?: string | null) => POSTS.find(p => p.id === id);
/** schools whose trucks come in at this post / leave by it (every school for the all-gates posts) */
const VISITING = BANDS.filter(b => b.trucks.length > 0);   // the host band has no trucks to check in or out
export const arrivalsAt = (post?: Post) => VISITING.filter(b => !post || post.all || (post.gates ? post.gates.includes(b.gateIn ?? '') : b.gateIn === post.id));
export const departuresAt = (post?: Post) => VISITING.filter(b => !post || post.all || (!post.gates && b.gateOut === post.id));
export const leaveOf = (b: Band) => Math.min(...b.trucks.map(t => t.tOut), 1e9);

/** Lot B spectator lanes (from the bays: "B4N (35): spectators", "B8S (17): handicap", "B2S (33): spectators from 5:32"; AA names
 *  them "Lane 4 (35): spectators", since B1-B12 are truck bays there). */
export interface Lane { id: string; label: string; spaces: number; opens?: number; parts: { name: string; pts: Pt[]; opens?: number }[] }
export type LaneStatus = 'open' | 'filling' | 'full';
export const LANES: Lane[] = (() => {
  const m = new Map<string, Lane & { late: boolean[] }>();
  for (const b of SITE.bays) {
    const r = /^(?:B|Lane )(\d+)[a-z]?[NS]?\s*\((\d+)\):\s*(spectators|handicap)/.exec(b.name); if (!r) continue;
    const id = r[3] === 'handicap' ? 'HC' : r[1];
    const l = m.get(id) ?? { id, label: id === 'HC' ? 'Handicap' : `Lane ${id}`, spaces: 0, late: [], parts: [] };
    l.spaces += +r[2]; l.late.push(b.t0 !== undefined); l.parts.push({ name: b.name, pts: b.pts as Pt[], opens: b.t0 });
    if (b.t0 !== undefined) l.opens = Math.max(l.opens ?? 0, b.t0);
    m.set(id, l);
  }
  // a lane "opens later" only if every part of it does (Lane 3's south half is open all day)
  return [...m.values()].map(({ late, ...l }) => (late.every(Boolean) ? l : { ...l, opens: undefined }))
    .sort((a, b) => (a.id === 'HC' ? 99 : +a.id) - (b.id === 'HC' ? 99 : +b.id));
})();
export const LANE_LABEL: Record<LaneStatus, string> = { open: 'Open', filling: 'Filling', full: 'Full' };
