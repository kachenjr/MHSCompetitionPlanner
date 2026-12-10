import { Area, Label, Route, WU_COLOR, useUnit } from './SiteMap';
import { SITE, fx, fy, type Pt } from '../lib/site';

const cen = (ps: Pt[]): Pt => [ps.reduce((s, p) => s + p[0], 0) / ps.length, ps.reduce((s, p) => s + p[1], 0) / ps.length];

/** Warm-up zones, field, stands, bus lot and gate names. `only` limits warm-ups to the one(s) that matter. */
export function BaseLayers({ only, gates = true, field = true, fieldLabel = 'Performance field' }: { only?: string[]; gates?: boolean; field?: boolean; fieldLabel?: string }) {
  const L = SITE.layers;
  return (<g>
    {field && <Area pts={L.field} fill="#00d68f14" stroke="#00d68f" label={fieldLabel || undefined} />}
    {field && L.stands.visitor && <Area pts={L.stands.visitor} fill="#ffffff10" stroke="#9ad" dash label="Visitor stands" />}
    {field && L.stands.home && <Area pts={L.stands.home} fill="#ffffff10" stroke="#9ad" dash label="Home stands" />}
    {(['A', 'B', 'C'] as const).filter(k => !only || only.includes(k)).map(k => <Area key={k} pts={L.warmups[k]} fill="#00d68f30" stroke={WU_COLOR} width={2.5} label={`Warm-up ${k}`} />)}
    {gates && Object.entries(L.gates).map(([n, g]) => <GateMark key={n} name={n} pts={g} />)}
  </g>);
}
export function GateMark({ name, pts }: { name: string; pts: Pt[] }) {
  const u = useUnit(); const c = cen([pts[0], pts[pts.length - 1]]);
  return (<g><polyline points={pts.map(p => `${fx(p[0])},${fy(p[1])}`).join(' ')} stroke="#ffd60a" strokeWidth={4 * u} fill="none" /><Label at={c} text={name} color="#ffd60a" size={12} dy={-12} /></g>);
}
export function BusLot() { return <Area pts={SITE.layers.busLot} fill="#ffd60a18" stroke="#ffd60a" dash label="Bus lot (Gate E)" />; }
export function Monitor() { const u = useUnit(); return <>{SITE.layers.monitor.map(([x, y], i) => <g key={i}><circle cx={fx(x)} cy={fy(y)} r={6 * u} fill="#ff006e" /><Label at={[x, y]} text="Student crossing monitor" color="#ffb3d1" size={11} dy={-14} /></g>)}</>; }
export function NamedPath({ name, color, label, dash }: { name: string; color: string; label?: string; dash?: boolean }) { const p = SITE.layers.paths[name]; return p ? <Route pts={p} color={color} width={3} dash={dash} label={label} /> : null; }
