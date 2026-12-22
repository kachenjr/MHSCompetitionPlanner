// MEPA Preview: the event's own cards on General information. The site map is drawn from app/mepa_map.json (made by
// school/reference/mepa_2026/gen_event_map.py from the MEPA map layer); the indoor floor plan is a picture laid on the aerial.
// Where things are: Meg's "MEPA Preview 2027" notes (Dec 14) and Jarrett's bus plan (Dec 15). © 2026 Short Guy Studios.
import { useState } from 'react';
import { Area, Dot, Label, Route, SiteMap } from '@site/components/SiteMap';
import { GateMark } from '@site/components/Layers';
import { SITE, fx, fy, type Pt } from '@site/lib/site';
import { EVENT } from '@site/lib/event';
import { SCHOOL } from '@school/school';
import MAP from './mepa_map.json';

/** first line of the Performance schedule card (null: none) */
export const SCHEDULE_INTRO = null;
/** where handicap parking is, for the live parking card */
export const HANDICAP_WHERE = '';

type Item = { name: string; kind: string; color: string; note: string };
const ROUTES = MAP.routes as (Item & { pts: Pt[] })[];
const AREAS = MAP.areas as (Item & { pts: Pt[] })[];
const POINTS = MAP.points as (Item & { at: Pt })[];
/** Preview only: no critique this show (Meg, Dec 14: "probably not needed for this show") */
const HIDE = new Set(['Critique']);
/** short labels for the map (the full names stay in mepa_map.json) */
const SHORT: Record<string, string> = {
  'Main Gym - PERFORM': 'Main Gym: performances', 'Auxiliary Gym - WARM UP': 'Aux Gym: warm-up',
  'Band Room - TARP (guard) / WARM UP B (winds, percussion)': 'Band Room', 'Commons - CONCESSIONS': 'Commons: concessions',
  'Equipment staging area': 'Equipment staging', 'Group check-in': 'Group check-in', 'Hospitality - Viking Conference Room': 'Judges (VCR)',
  'Performer Entrance (bus drop-off)': 'Performer Entrance', 'Prop/Equipment Entrance (Truck Unload)': 'Equipment in',
  'Prop/Equipment/Tarp Exit (Truck Re-Load)': 'Equipment out', 'Spectator Entrance': 'Spectator Entrance',
  'Gate D - EQUIPMENT ENTRANCE (S. Gebhart Church Rd.)': 'Gate D: equipment in, buses out', 'Gate C - BUS ENTRANCE (Belvo Rd.)': 'Gate C: buses in',
  'Gate A - bus parking': 'Gate A: bus parking', 'Gate B - spectators': 'Gate B: spectators', 'Bus drop-off at the Performer Entrance': 'Bus drop-off',
  'Bus parking: Lot A': 'Bus parking (Lot A)', 'Spectator parking (Lots A/B)': 'Spectator parking', 'Lot C: 12 painted stalls': 'Lot C: trucks and trailers',
  'Truck Area post (staff + cone + "Equip. Drop Off" sign)': 'Equipment drop-off' };
const VIEWS = { outside: { title: 'Getting here', focus: [-40, -290, 1540, 380] as [number, number, number, number], kinds: ['gate', 'bus', 'truck', 'spectator', 'post', 'stall'] },
                inside: { title: 'Inside the school', focus: [490, -200, 1250, 285] as [number, number, number, number], kinds: ['room', 'door'] } };

function IndoorPlan() {
  const [x0, y0, x1, y1] = MAP.indoor.box;
  return <image href={MAP.indoor.img} x={fx(x0)} y={fy(y1)} width={(x1 - x0) * SITE.map.S} height={(y1 - y0) * SITE.map.S} preserveAspectRatio="none" opacity={0.92} />;
}

function MepaMap() {
  const [view, setView] = useState<keyof typeof VIEWS>('outside'); const V = VIEWS[view];
  const pts = POINTS.filter(p => V.kinds.includes(p.kind) && !HIDE.has(p.name));
  return (<>
    <div className="tabs">{(Object.keys(VIEWS) as (keyof typeof VIEWS)[]).map(k => <button key={k} className={k === view ? 'on' : ''} onClick={() => setView(k)}>{VIEWS[k].title}</button>)}</div>
    <SiteMap height={440} focus={V.focus}>
      <IndoorPlan />
      {view === 'outside' && <>
        {AREAS.map(a => <Area key={a.name} pts={a.pts} fill={a.color + '33'} stroke={a.color} width={1} />)}
        {ROUTES.filter(r => r.kind !== 'gate').map(r => <Route key={r.name} pts={r.pts} color={r.color} width={3} dash={/stay/.test(r.name)} />)}
        {ROUTES.filter(r => r.kind === 'gate').map(r => <GateMark key={r.name} name="" pts={r.pts} />)}
      </>}
      {pts.map(p => <g key={p.name}><Dot at={p.at} color={p.color} r={view === 'inside' ? 5 : 6} /><Label at={p.at} text={SHORT[p.name] ?? p.name} size={view === 'inside' ? 11 : 12} dy={p.name.startsWith('Gate') ? 16 : -14} /></g>)}
    </SiteMap>
    {view === 'outside'
      ? <p className="legend"><span><i style={{ borderColor: '#e63946' }} />Buses</span><span><i style={{ borderColor: '#1e8ae3' }} />Equipment trucks and trailers</span><span><i style={{ borderColor: '#3cb44b' }} />Spectators</span></p>
      : <p className="muted">The floor plan is last year’s, redrawn: red = performers, blue = props and equipment, green = spectators.</p>}
  </>);
}

export function EventInfo() {
  return (<>
    <div className="card">
      <h2>Site map</h2>
      <MepaMap />
    </div>
    <div className="card">
      <h2>Tickets and getting here</h2>
      <ul>
        <li><b>{SCHOOL.name}</b>, <b>{EVENT.address}</b>.</li>
        <li><b>Spectators</b>: enter at Gate B on Belvo Rd and come in through the Spectator Entrance.</li>
        <li><b>Concessions</b> are in the Commons.</li>
        <li><b>Group buses</b>: in at Gate C, drop performers at the Performer Entrance, out at Gate D. Buses that stay go around to Gate A and park in Lot A.</li>
        <li><b>Equipment trucks and trailers</b>: in at Gate D on S. Gebhart Church Rd to the equipment drop-off.</li>
        {EVENT.schedule && <li>Spectator schedule: <a href={EVENT.schedule} target="_blank" rel="noopener">CompetitionSuite</a>.</li>}
      </ul>
    </div>
  </>);
}
