// Per-band pieces used by the school page, the staff "where it goes" view and the guide screen.
import { Area, Dot, Label, Route, SiteMap, TRUCK_COLOR, Vehicle, WU_COLOR } from './SiteMap';
import { BaseLayers, BusLot, Monitor } from './Layers';
import { SITE, awardsOf, bbox, centerOf, directions, fmtT, onCampus, step, type Band, type Pt } from '../lib/site';

export function ScheduleTable({ b, now }: { b: Band; now?: number }) {
  const g = (k: string) => step(b, k)?.t;
  const rows: [string, number | undefined, string?][] = [
    ['Trucks & buses arrive', g('trucks_arrive'), 'within the 30 minutes before check-in'],
    ['Check-in', b.checkin],
    [`Leave trucks for Warm-up ${b.wu}`, g('leave_for_wu')],
    [`Warm-up ${b.wu}`, b.wustart, `until ${fmtT(g('leave_for_field') ?? b.perform - 10)}`],
    ['Perform', b.perform],
    ['Back to trucks', g('back_to_trucks')],
    ['Awards', awardsOf(b)],
    ['Buses load', g('to_buses')],
    ['Trucks leave', g('trucks_leave'), 'approximately'],
  ];
  if (b.name === 'Lakota West') rows.splice(3, 0, ['Exhibition', g('exhibition')]);
  return (<table className="sched"><tbody>{rows.filter(r => r[1] !== undefined).map(([k, t, note]) =>
    <tr key={k} className={now !== undefined && t !== undefined && now >= t - 0.01 ? 'past' : ''}><th>{fmtT(t!)}</th><td>{k}{note && <small> · {note}</small>}</td></tr>)}</tbody></table>);
}

export function BayShape({ b, color = '#fca311', label = true }: { b: Band; color?: string; label?: boolean }) {
  return <>{b.bay.map((p, i) => <Area key={i} pts={p as Pt[]} fill={color + '55'} stroke={color} width={3} label={label && i === 0 ? b.name : undefined} />)}</>;
}
export function Trucks({ b, gone = {}, onTap }: { b: Band; gone?: Record<string, unknown>; onTap?: (id: string) => void }) {
  return <>{b.trucks.map(t => <Vehicle key={t.id} x={t.park[0]} y={t.park[1]} h={t.park[2]} len={t.len} wid={t.wid} color={TRUCK_COLOR[t.kind]} gone={!!gone[t.id]} onClick={onTap ? () => onTap(t.id) : undefined} />)}</>;
}

// ---- points of interest from the Oct 20 KML
const POI = () => SITE.layers.poi ?? {};
const HOSP = '#f078c8';
export function DirectorCheckin({ b }: { b: Band }) {
  const d = b.directorCheckin === 'AB' ? POI().directorAB : b.directorCheckin === 'C' ? POI().directorC : undefined;
  return d ? <Dot at={centerOf(d)} color="#ffffff" r={7} label="Director check-in" /> : null;
}
export function Hospitality() {
  const h = POI().hospitality, r = POI().restrooms;
  return <>{h && <Dot at={centerOf(h)} color={HOSP} r={7} label="Hospitality entrance (Commons)" />}{r && <Dot at={centerOf(r)} color={HOSP} r={5} label="Restrooms + hospitality" />}</>;
}
export function FlagPole() { const f = POI().flagPole; return f ? <Dot at={centerOf(f)} color="#ffffff" r={5} label="Flag pole: drum majors report here" /> : null; }
export function PicnicDumpsters() {
  const p = POI().picnic, d = POI().dumpsters;
  return <>{p && <Area pts={p} fill="#78c85a33" stroke="#96dc6e" dash label="Picnic area" />}{d && <Area pts={d} fill="#5a5a5a99" stroke="#cccccc" label="Dumpsters" />}</>;
}
/** Good to know: where hospitality, the critique room door, restrooms, the flag pole, the picnic area and the dumpsters are. */
export function GoodToKnowMap({ b, height = 360 }: { b: Band; height?: number }) {
  const P = POI(); const pts = [P.hospitality, P.restrooms, P.flagPole, P.picnic, P.dumpsters].filter(Boolean) as Pt[][];
  return (<SiteMap focus={bbox(pts.length ? pts : [fieldBox()], 70)} height={height}>
    <BaseLayers only={[]} gates={false} />
    <MainEntrance /><PicnicDumpsters /><Hospitality /><FlagPole />
    {Object.entries(SITE.layers.indoor ?? {}).map(([k, p]) => <Route key={k} pts={p} color={HOSP} width={2} dash arrow={false} />)}
    {!b.host && <DirectorCheckin b={b} />}
  </SiteMap>);
}

export function TruckMap({ b, height = 360 }: { b: Band; height?: number }) {
  const r = onCampus(b.trucks[0]?.routeIn ?? []);
  const d = b.directorCheckin === 'AB' ? POI().directorAB : b.directorCheckin === 'C' ? POI().directorC : undefined;
  return (<SiteMap focus={bbox([r, ...(b.bay as Pt[][]), ...(d ? [d] : [])], 60)} height={height}>
    <DirectorCheckin b={b} />
    <BaseLayers gates field={false} only={[]} />
    <Route pts={r} color="#fca311" width={5} label="Truck route in" />
    <BayShape b={b} />
    <Trucks b={b} />
  </SiteMap>);
}
export function BusMap({ b, height = 360 }: { b: Band; height?: number }) {
  const x = b.buses[0]; if (!x) return null;
  const inR = onCampus(x.routeDrop); const out = x.routeLot.length ? x.routeLot : [];
  return (<SiteMap focus={bbox([inR, out.length ? out : [x.drop], SITE.layers.busLot], 60)} height={height}>
    <BaseLayers gates field={false} only={[]} />
    <BusLot />
    <Route pts={inR} color="#ffd60a" width={5} label="Bus route to drop-off" />
    {out.length > 0 && <Route pts={out} color="#ff9f1c" width={4} dash label="Then to the bus lot" />}
    {b.buses.map((y, i) => <Dot key={y.id} at={y.drop} color="#ffd60a" r={6} label={i === 0 ? 'Drop off here' : undefined} />)}
    <BayShape b={b} color="#fca311" label={false} />
  </SiteMap>);
}
export function WarmupMap({ b, height = 360, extra }: { b: Band; height?: number; extra?: React.ReactNode }) {
  const w = b.walkToWU ?? [b.lotpt, b.lotpt]; const wu = SITE.layers.warmups[b.wu];
  return (<SiteMap focus={bbox([w, wu, ...(b.bay as Pt[][])], 60)} height={height}>
    <BaseLayers only={[b.wu]} gates={false} field={false} />
    <Monitor />
    <BayShape b={b} />
    <Route pts={w} color={WU_COLOR} width={4} dash label={`Walk to Warm-up ${b.wu}`} />
    <Dot at={b.lotpt} color="#fca311" r={7} label={b.host ? 'Band room (check-in)' : 'Your trucks'} />
    {extra}
  </SiteMap>);
}
// ---- the rest of the journey (V1.4): field, off the field, stands, after awards
const PROPS = '#a3e635'; const LESS_STEEP = 'Less Steep Entrance for Frontline or Smaller Props';
function Staging() { const L = SITE.layers; return <>{L.staging.map((p, i) => <Area key={i} pts={p} fill="#a3e63522" stroke={PROPS} dash label={i === 0 ? 'Prop Staging 1' : undefined} />)}</>; }
function MainEntrance() { const e = SITE.layers.spectatorEntrance; return e ? <Area pts={e} fill="#ffffff30" stroke="#fff" width={2.5} label="Spectator gate (main entrance)" /> : null; }
function LessSteep() { const p = SITE.layers.paths[LESS_STEEP]; return p ? <Route pts={p} color="#d9d9d9" width={3} dash arrow={false} label="Less steep (front line / small props)" /> : null; }
const fieldBox = () => SITE.layers.field;
export function FieldMap({ b, height = 360 }: { b: Band; height?: number }) {
  const w = b.walkToField ?? []; const on = b.onField ?? []; const pr = b.props;
  return (<SiteMap focus={bbox([fieldBox(), w.length ? w : fieldBox(), ...(pr ? [pr.stage] : [])], 50)} height={height}>
    <BaseLayers only={[]} gates={false} />
    <Staging /><LessSteep />
    {pr && <Route pts={pr.in} color={PROPS} width={3} dash label="Props to Prop Staging 1" />}
    {pr && <Route pts={pr.stage} color={PROPS} width={4} dash label="Props: end zone, then on" />}
    <BaseLayers only={[b.wu]} gates={false} field={false} />
    {w.length > 1 && <Route pts={w} color="#ffd166" width={4} label={b.wu === 'C' ? 'West around the school to the band entrance' : 'To the band entrance'} />}
    {on.length > 1 && <Route pts={on} color="#ffd166" width={5} label="On the field" />}
    <Dot at={[662, -405]} color="#ffd166" r={6} label="North end zone: band + props stage" />
  </SiteMap>);
}
export function ExitMap({ b, height = 360 }: { b: Band; height?: number }) {
  const back = b.walkBack ?? []; const pr = b.props;
  return (<SiteMap focus={bbox([fieldBox(), back, ...(b.bay as Pt[][])], 50)} height={height}>
    <BaseLayers only={[]} gates={false} />
    <LessSteep />
    <BayShape b={b} />
    {pr && <Route pts={pr.out} color={PROPS} width={3} dash label="Props out (Band Exit Option 2)" />}
    {back.length > 1 && <Route pts={back} color="#ef476f" width={4} label={b.host ? 'Band back to the band room' : 'Band back to the trucks'} />}
    <Dot at={b.lotpt} color="#fca311" r={7} label={b.host ? 'Band room' : 'Your trucks'} />
  </SiteMap>);
}
export function StandsMap({ b, height = 360 }: { b: Band; height?: number }) {   // free time: no walking route, just where the gate and the stands are
  const e = SITE.layers.spectatorEntrance ?? fieldBox();
  const f = POI().flagPole;
  return (<SiteMap focus={bbox([e, fieldBox(), SITE.layers.stands.visitor, ...(f ? [f] : [])], 60)} height={height}>
    <BaseLayers only={[]} gates={false} />
    <MainEntrance /><FlagPole />
    <Dot at={[805, -540]} color="#a78bfa" r={7} label="Visitor stands: awards" />
  </SiteMap>);
}
/** Drum majors: flag pole area, then on in show order to the east sideline, centered on the 50. */
export function DrumMajorMap({ height = 360 }: { b?: Band; height?: number }) {
  const f = POI().flagPole; const fl = fieldBox(); const xs = fl.map(p => p[0]), ys = fl.map(p => p[1]);
  const east = Math.max(...xs) - 8, mid = (Math.min(...ys) + Math.max(...ys)) / 2;
  return (<SiteMap focus={bbox([fl, ...(f ? [f] : [])], 50)} height={height}>
    <BaseLayers only={[]} gates={false} />
    <FlagPole />
    <Route pts={[[east, mid + 70], [east, mid - 70]]} color="#ffd166" width={6} arrow={false} label="Line up: east sideline, centered on the 50" />
  </SiteMap>);
}
export function AfterAwardsMap({ b, height = 360 }: { b: Band; height?: number }) {
  const ls = b.walkAfterAwards ?? []; const end = ls.length ? ls[ls.length - 1][ls[ls.length - 1].length - 1] : b.lotpt;
  return (<SiteMap focus={bbox([...ls, fieldBox()], 50)} height={height}>
    <BaseLayers only={[]} gates={false} />
    {end[1] < -1100 && <BusLot />}
    <MainEntrance /><BayShape b={b} label={false} />
    {ls.map((l, i) => <Route key={i} pts={l} color="#4cc9f0" width={4} label={i === ls.length - 1 ? 'To your buses' : 'To your trucks'} />)}
    <Dot at={end} color="#4cc9f0" r={7} label="Buses" />
  </SiteMap>);
}
const len = (p: Pt[]) => p.slice(1).reduce((s, q, i) => s + Math.hypot(q[0] - p[i][0], q[1] - p[i][1]), 0);
export function walkMinutes(b: Band) { return b.walkToWU ? Math.max(2, Math.round(len(b.walkToWU) / 220)) : null; }
export { directions, Label };
