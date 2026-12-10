// Live lot map for parking staff and control: the parking bays (A1..., C1..., L1), each coloured by the school in it (or held for),
// and the trucks of schools that are in. © 2026 Short Guy Studios.
import { Area, Dot, Label, SiteMap, TRUCK_COLOR, Vehicle } from '@site/components/SiteMap';
import { BaseLayers, Monitor } from '@site/components/Layers';
import { BANDS, EXHIBITIONS, LANES, SITE, arrivalOf, fx, fy, step, type Band, type Pt } from '@site/lib/site';
import { laneNow, type Live, type LaneNow } from '../lib/live';
import { BAYS, baysOf, heldFor, occupancy, shiftTo } from '../lib/spots';

export type BayStatus = 'issue' | 'in' | 'soon' | 'late' | 'later' | 'left' | 'done';
export function bayStatus(b: Band, L: Live, now: number): BayStatus {
  const st = L.bays[b.name];
  if (st?.status === 'issue') return 'issue';
  if (L.checkouts[b.name]) return 'left';
  if (st?.status === 'left') return 'left';
  const allGone = b.trucks.length > 0 && b.trucks.every(t => L.trucks[t.id]?.gone);
  if (L.trucksIn[b.name]) return allGone ? 'left' : 'in';   // a bay fills when the trucks are in (the director checks in separately)
  const a = arrivalOf(b);
  if (now > b.trucks[0]?.tOut) return 'done';
  if (now > a + 10) return 'late';
  if (now > a - 45) return 'soon';
  return 'later';
}
export const STATUS_STYLE: Record<BayStatus, { fill: string; stroke: string; label: string }> = {
  issue: { fill: '#e6394666', stroke: '#ff4d5a', label: 'Issue reported' },
  in: { fill: '#2dc65355', stroke: '#2dc653', label: 'Trucks in' },
  soon: { fill: '#fca31155', stroke: '#fca311', label: 'Arriving soon' },
  late: { fill: '#ff7b0066', stroke: '#ff7b00', label: 'Overdue' },
  later: { fill: '#ffffff14', stroke: '#cfd8e3', label: 'Later' },
  left: { fill: '#00000000', stroke: '#8899aa', label: 'Trucks left' },
  done: { fill: '#00000000', stroke: '#8899aa', label: 'Past' },
};
const OPEN = { fill: '#ffffff08', stroke: '#cfd8e3aa' };
const plannedFirst = (b: Band) => b.bays?.[0];
const bayWindow = (b: Band) => { const ent = SITE.bays.find(x => x.style === 'truck' && x.name.replace(' (evening)', '') === b.name); return { t0: ent?.t0, t1: ent?.t1 }; };
const bayCentre = (ids: string[]): Pt => { const ps = BAYS.filter(x => ids.includes(x.id)).flatMap(x => x.pts); return ps.length ? [ps.reduce((s, p) => s + p[0], 0) / ps.length, ps.reduce((s, p) => s + p[1], 0) / ps.length] : [0, 0]; };

const LANE_STYLE: Record<LaneNow, { fill: string; stroke: string }> = {
  open: { fill: '#2dc65322', stroke: '#2dc653' }, filling: { fill: '#fca31133', stroke: '#fca311' }, full: { fill: '#e6394644', stroke: '#ff4d5a' }, closed: { fill: '#00000000', stroke: '#8899aa' } };
/** Spectator lanes, tinted by status and labelled at their east end ("Lane 4", "Handicap"), so nobody needs our naming convention. */
function SpectatorLanes({ L }: { L: Live }) {
  return (<>{LANES.map(l => { const S = LANE_STYLE[laneNow(L, l)];
    return l.parts.map((p, i) => { const xs = p.pts.map(q => q[0]), ys = p.pts.map(q => q[1]);
      const at: Pt = [Math.max(...xs) - 34, (Math.min(...ys) + Math.max(...ys)) / 2];
      return <Area key={l.id + i} pts={p.pts} fill={S.fill} stroke={S.stroke} width={1} dash label={i === 0 ? l.label : undefined} labelAt={at} />; }); })}</>);
}
/** One label per truck lot ("Truck Lot A/B/C") above its bays; the bays inside carry their names and schools. */
function TruckLotLabels() {
  const box = new Map<string, number[]>();   // lot -> [minX, maxX, maxY]
  for (const x of BAYS) { if (x.lot === 'L') continue;
    for (const [px, py] of x.pts) { const k = box.get(x.lot) ?? [1e9, -1e9, -1e9]; box.set(x.lot, [Math.min(k[0], px), Math.max(k[1], px), Math.max(k[2], py)]); } }
  return <>{[...box].map(([k, [x0, x1, y1]]) => <Label key={k} at={[(x0 + x1) / 2, y1 + 10]} text={`Truck Lot ${k}`} size={12} color="#ffe08a" />)}</>;
}

/** Who is on the performance field at `now`: a band from its perform time until it is due off the field (or its guide taps
 *  "left the field"), or an exhibition in its slot. */
export function onField(L: Live, now: number): { name: string; logo: string | null } | null {
  const logo = (n: string) => n.toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '');
  const b = BANDS.find(b => now >= b.perform && now < (step(b, 'back_to_trucks')?.t ?? b.perform + 10) && L.bandLoc[b.name]?.to !== 'done');
  if (b) return { name: b.name, logo: b.logo === undefined ? logo(b.name) : b.logo };   // site.json says which logos exist; none: just the name
  const x = EXHIBITIONS.find(x => now >= x.t && now < x.end);
  return x ? { name: x.short ?? x.name, logo: x.logo } : null;
}
/** The band's logo on the field while it performs. */
export function FieldLogo({ L, now }: { L: Live; now: number }) {
  const on = onField(L, now); if (!on) return null;
  const f = SITE.layers.field.slice(0, 4) as Pt[]; const xs = f.map(p => p[0]), ys = f.map(p => p[1]);
  const cx = (Math.min(...xs) + Math.max(...xs)) / 2, cy = (Math.min(...ys) + Math.max(...ys)) / 2, half = Math.min(Math.max(...xs) - Math.min(...xs), Math.max(...ys) - Math.min(...ys)) * 0.235;
  return (<g className="fieldlogo" pointerEvents="none">
    <rect x={fx(cx - half * 1.08)} y={fy(cy + half * 1.08)} width={fx(cx + half * 1.08) - fx(cx - half * 1.08)} height={fy(cy - half * 1.08) - fy(cy + half * 1.08)} rx={4} fill="#0b1f12" fillOpacity={0.55} />
    {on.logo && <image key={on.logo} href={`logos/${on.logo}.png`} x={fx(cx - half)} y={fy(cy + half)} width={fx(cx + half) - fx(cx - half)} height={fy(cy - half) - fy(cy + half)} preserveAspectRatio="xMidYMid meet" />}
    <Label at={[cx, cy - half * 1.08 - 12]} text={`On the field: ${on.name}`} size={13} />
  </g>);
}

export function LotMap({ L, now, onBay, onEmptyBay, onTruck, focusBand, height = 520, children, showAll, showField }: {
  L: Live; now: number; onBay?: (b: Band) => void; onEmptyBay?: (id: string) => void; onTruck?: (b: Band, id: string) => void; focusBand?: Band | null; height?: number | string; children?: React.ReactNode; showAll?: boolean; showField?: boolean }) {
  // Every school's planned bay shows its name from the start (Nov 6, Jarrett: "see what school is supposed to be in which bay"), not only
  // when it's due; a bay two schools share (B12) names the one whose first bay it is. Schools whose day is over drop off (showAll keeps them).
  const visible = BANDS.filter(b => { if (showAll) return true; const st = bayStatus(b, L, now); return st !== 'left' && st !== 'done'; });
  // due soon (its bay window +-30 min): only then is the bay coloured for it and does a tap open its sheet; otherwise a tap asks who's parking
  const due = (b: Band) => { const st = bayStatus(b, L, now); if (st === 'issue' || st === 'in') return true; const w = bayWindow(b); return now >= (w.t0 ?? -1e9) - 30 && now <= (w.t1 ?? 1e9) + 30; };
  const occ = occupancy(L);
  const firstBay = new Map<string, string>();   // school -> the bay its name goes on (its first)
  for (const [id, who] of occ) for (const b of who) if (!firstBay.has(b.name) || id < firstBay.get(b.name)!) firstBay.set(b.name, id);
  const narrow = typeof window !== 'undefined' && window.innerWidth < 760;   // phones: start zoomed on Truck Lots A/B so the school names are readable (pan right for Lot C)
  return (<SiteMap height={height} focus={narrow ? [70, 30, 360, 350] : [40, -260, 1480, 420]}>
    <BaseLayers gates field fieldLabel={showField && onField(L, now) ? '' : undefined} />
    <SpectatorLanes L={L} />
    <TruckLotLabels />
    <Monitor />
    {/* every bay: with trucks in, coloured by its school and named; empty, the school it's held for (dashed, when due soon) or open */}
    {BAYS.map(x => { const who = occ.get(x.id) ?? []; const held = heldFor(L, x.id).filter(o => visible.includes(o)).sort((a, c) => arrivalOf(a) - arrivalOf(c));
      const soon = held.filter(due); const b = who[0] ?? soon[0]; const st = b ? bayStatus(b, L, now) : 'done'; const S = b ? STATUS_STYLE[st] : OPEN; const foc = !!b && focusBand?.name === b.name;
      const names = who.filter(o => firstBay.get(o.name) === x.id).map(o => o.name).concat(!who.length ? held.filter(o => plannedFirst(o) === x.id).map(o => o.name) : []);
      const tap = who.length ? (onBay ? () => onBay(who[0]) : undefined) : soon[0] && onBay ? () => onBay(soon[0]) : onEmptyBay ? () => onEmptyBay(x.id) : undefined;   // held for a school due soon: its bay sheet
      return <Area key={x.id} pts={x.pts} fill={S.fill} stroke={foc ? '#fff' : S.stroke} width={foc ? 4 : who.length ? 2 : 1.2} dash={!who.length}
        onClick={tap} label={names.length ? `${x.id} ${names.join(' + ')}` : x.id} />; })}
    {BANDS.filter(b => L.trucksIn[b.name] && L.bays[b.name]?.status !== 'left').flatMap(b => { const mv = shiftTo(L, b); if (!mv) return [];
      return b.trucks.map(t => { const [x, y] = mv([t.park[0], t.park[1]]);
        return <Vehicle key={t.id} x={x} y={y} h={t.park[2]} len={t.len} wid={t.wid} color={TRUCK_COLOR[t.kind]} gone={!!L.trucks[t.id]?.gone} onClick={onTruck ? () => onTruck(b, t.id) : undefined} />; }); })}
    {Object.entries(L.bays).filter(([, v]) => v.status === 'issue').map(([n]) => { const b = BANDS.find(x => x.name === n); return b ? <Dot key={'i' + n} at={bayCentre(baysOf(L, b))} color="#ff4d5a" r={6} pulse /> : null; })}
    {EXHIBITIONS.filter(x => x.park && now >= x.park.t0 && now <= x.park.t1).map(x => <Area key={x.name} pts={x.park!.pts} fill="#ff4fd855" stroke="#ff4fd8" width={2} label={x.park!.label} />)}
    {showField && <FieldLogo L={L} now={now} />}
    {children}
  </SiteMap>);
}
export function Legend({ items = ['in', 'soon', 'late', 'issue', 'later'] as BayStatus[] }) {
  return <div className="legend">{items.map(k => <span key={k}><i style={{ background: STATUS_STYLE[k].fill, borderColor: STATUS_STYLE[k].stroke }} />{STATUS_STYLE[k].label}</span>)}</div>;
}
export { Label };
