// Aerial map of the campus with pan / pinch-zoom, drawn in the aerial's pixel space. Children are SVG in image pixels
// (use fx/fy or the shape helpers below, which take local-feet points).
import { createContext, useContext, useEffect, useLayoutEffect, useRef, useState, type ReactNode } from 'react';
import { SITE, fx, fy, ptsAttr, type Pt } from '../lib/site';

const ZoomCtx = createContext(1);   // image px per screen px (for text and marker sizing)
export const useUnit = () => useContext(ZoomCtx);

type VB = [number, number, number, number];
export function SiteMap({ focus, children, height = 380, className = '', onTapBackground }: { focus?: [number, number, number, number]; children?: ReactNode; height?: number | string; className?: string; onTapBackground?: () => void }) {
  const W = SITE.map.W, H = SITE.map.H;
  const ref = useRef<SVGSVGElement>(null); const [px, setPx] = useState(1);
  /** box to show: the focus area grown to the element's shape, kept on the aerial where it fits */
  const shape = (v: VB): VB => {
    const r = ref.current?.getBoundingClientRect(); const ar = r && r.width && r.height ? r.width / r.height : 1.4;
    let [x, y, w, h] = v; const cx = x + w / 2, cy = y + h / 2; if (w / h > ar) h = w / ar; else w = h * ar;
    x = cx - w / 2; y = cy - h / 2;
    if (w <= W) x = Math.min(Math.max(0, x), W - w); if (h <= H) y = Math.min(Math.max(0, y), H - h);
    return [x, y, w, h];
  };
  const fit = (): VB => {
    if (!focus) return shape([0, 0, W, H * 0.62]);
    const [x0, y0, x1, y1] = focus; const a = fx(x0), b = fy(y1); return shape([a, b, fx(x1) - a, fy(y0) - b]);
  };
  const [vb, setVb] = useState<VB>(() => [0, 0, W, H]);
  const key = focus ? focus.join(',') : 'all';
  useLayoutEffect(() => { setVb(fit()); }, [key]);
  useLayoutEffect(() => {
    const el = ref.current; if (!el) return;
    const ro = new ResizeObserver(() => setVb(fit())); ro.observe(el); return () => ro.disconnect();
  }, [key]);
  useEffect(() => { const el = ref.current; if (el) setPx(vb[2] / Math.max(1, el.getBoundingClientRect().width)); }, [vb]);
  // pan / pinch / wheel
  const ptrs = useRef(new Map<number, { x: number; y: number }>()); const moved = useRef(false);
  const toImg = (cx: number, cy: number, v: VB) => { const r = ref.current!.getBoundingClientRect(); return [v[0] + ((cx - r.left) / r.width) * v[2], v[1] + ((cy - r.top) / r.height) * v[3]]; };
  const zoomAt = (cx: number, cy: number, k: number) => setVb(v => { const [ix, iy] = toImg(cx, cy, v); const w = Math.min(W * 1.2, Math.max(60, v[2] * k)); const kk = w / v[2]; const h = v[3] * kk; return [ix - (ix - v[0]) * kk, iy - (iy - v[1]) * kk, w, h]; });
  const onDown = (e: React.PointerEvent) => { (e.target as Element).setPointerCapture?.(e.pointerId); ptrs.current.set(e.pointerId, { x: e.clientX, y: e.clientY }); moved.current = false; };
  const onMove = (e: React.PointerEvent) => {
    const P = ptrs.current; const prev = P.get(e.pointerId); if (!prev) return;
    if (P.size === 1) { const r = ref.current!.getBoundingClientRect(); const dx = e.clientX - prev.x, dy = e.clientY - prev.y; if (Math.abs(dx) + Math.abs(dy) > 2) moved.current = true;
      setVb(v => [v[0] - (dx / r.width) * v[2], v[1] - (dy / r.height) * v[3], v[2], v[3]]); }
    else if (P.size === 2) { const [a, b] = [...P.values()]; const other = a === prev ? b : a; const d0 = Math.hypot(prev.x - other.x, prev.y - other.y), d1 = Math.hypot(e.clientX - other.x, e.clientY - other.y);
      if (d0 > 0 && d1 > 0) zoomAt((e.clientX + other.x) / 2, (e.clientY + other.y) / 2, d0 / d1); moved.current = true; }
    P.set(e.pointerId, { x: e.clientX, y: e.clientY });
  };
  const onUp = (e: React.PointerEvent) => { ptrs.current.delete(e.pointerId); };
  useEffect(() => { const el = ref.current; if (!el) return; const f = (e: WheelEvent) => { e.preventDefault(); zoomAt(e.clientX, e.clientY, e.deltaY > 0 ? 1.15 : 1 / 1.15); }; el.addEventListener('wheel', f, { passive: false }); return () => el.removeEventListener('wheel', f); }, []);
  return (
    <div className={'map ' + className} style={{ height }}>
      <svg ref={ref} viewBox={vb.join(' ')} preserveAspectRatio="xMidYMid meet" onPointerDown={onDown} onPointerMove={onMove} onPointerUp={onUp} onPointerCancel={onUp}
        onClick={(e) => { if (!moved.current && e.target === e.currentTarget.querySelector('image')) onTapBackground?.(); }} role="img" aria-label="Campus map">
        <defs>
          <marker id="arr" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke" /></marker>
        </defs>
        <image href={SITE.map.img} x={0} y={0} width={W} height={H} preserveAspectRatio="none" />
        <ZoomCtx.Provider value={px}>{children}</ZoomCtx.Provider>
      </svg>
      <div className="mapctl">
        <button aria-label="Zoom in" onClick={() => { const r = ref.current!.getBoundingClientRect(); zoomAt(r.left + r.width / 2, r.top + r.height / 2, 1 / 1.4); }}>+</button>
        <button aria-label="Zoom out" onClick={() => { const r = ref.current!.getBoundingClientRect(); zoomAt(r.left + r.width / 2, r.top + r.height / 2, 1.4); }}>−</button>
        <button aria-label="Reset view" onClick={() => setVb(fit())}>⟲</button>
      </div>
    </div>
  );
}

// ---------------------------------------------------------------- shapes (local-feet input)
export function Area({ pts, fill = '#ffffff22', stroke = '#fff', dash, label, labelAt, onClick, width = 1.5, opacity = 1 }: { pts: Pt[]; fill?: string; stroke?: string; dash?: boolean; label?: string; labelAt?: Pt; onClick?: () => void; width?: number; opacity?: number }) {
  const u = useUnit(); const c: Pt = labelAt ?? [pts.reduce((s, p) => s + p[0], 0) / pts.length, pts.reduce((s, p) => s + p[1], 0) / pts.length];
  return (<g onClick={onClick} style={{ cursor: onClick ? 'pointer' : undefined }} opacity={opacity}>
    <polygon points={ptsAttr(pts)} fill={fill} stroke={stroke} strokeWidth={width * u} strokeDasharray={dash ? `${5 * u} ${3 * u}` : undefined} />
    {label && <Label at={c} text={label} />}
  </g>);
}
export function Route({ pts, color = '#fca311', width = 4, dash, arrow = true, label }: { pts: Pt[]; color?: string; width?: number; dash?: boolean; arrow?: boolean; label?: string }) {
  const u = useUnit(); if (!pts || pts.length < 2) return null;
  return (<g>
    <polyline points={ptsAttr(pts)} fill="none" stroke="#000" strokeOpacity={0.45} strokeWidth={(width + 3) * u} strokeLinejoin="round" strokeLinecap="round" />
    <polyline points={ptsAttr(pts)} fill="none" stroke={color} strokeWidth={width * u} strokeLinejoin="round" strokeLinecap="round" strokeDasharray={dash ? `${8 * u} ${6 * u}` : undefined} markerEnd={arrow ? 'url(#arr)' : undefined} />
    {label && <Label at={pts[Math.floor(pts.length / 2)]} text={label} color={color} />}
  </g>);
}
export function Label({ at, text, color = '#fff', size = 13, anchor = 'middle', dy = 0 }: { at: Pt; text: string; color?: string; size?: number; anchor?: 'start' | 'middle' | 'end'; dy?: number }) {
  const u = useUnit();
  return <text x={fx(at[0])} y={fy(at[1]) + dy * u} fontSize={size * u} fill={color} stroke="#000" strokeWidth={3 * u} paintOrder="stroke" textAnchor={anchor} dominantBaseline="middle" fontWeight={600} style={{ pointerEvents: 'none' }}>{text}</text>;
}
export function Dot({ at, color = '#e63946', r = 7, label, onClick, pulse }: { at: Pt; color?: string; r?: number; label?: string; onClick?: () => void; pulse?: boolean }) {
  const u = useUnit();
  return (<g onClick={onClick} style={{ cursor: onClick ? 'pointer' : undefined }}>
    {pulse && <circle cx={fx(at[0])} cy={fy(at[1])} r={r * 2.2 * u} fill={color} opacity={0.25}><animate attributeName="r" values={`${r * u};${r * 3 * u}`} dur="1.6s" repeatCount="indefinite" /><animate attributeName="opacity" values="0.5;0" dur="1.6s" repeatCount="indefinite" /></circle>}
    <circle cx={fx(at[0])} cy={fy(at[1])} r={r * u} fill={color} stroke="#fff" strokeWidth={2 * u} />
    {label && <Label at={at} text={label} dy={-(r + 10)} />}
  </g>);
}
/** A vehicle footprint (true size in feet) at x,y with heading (deg, map frame). */
export function Vehicle({ x, y, h, len, wid, color, outline = '#000', onClick, gone }: { x: number; y: number; h: number; len: number; wid: number; color: string; outline?: string; onClick?: () => void; gone?: boolean }) {
  const S = SITE.map.S; const u = useUnit();
  return (<g transform={`translate(${fx(x)},${fy(y)}) rotate(${-h})`} onClick={onClick} style={{ cursor: onClick ? 'pointer' : undefined }} opacity={gone ? 0.35 : 1}>
    <rect x={(-len / 2) * S} y={(-wid / 2) * S} width={len * S} height={wid * S} fill={color} stroke={outline} strokeWidth={1.2 * u} strokeDasharray={gone ? `${3 * u} ${2 * u}` : undefined} />
    {len > 60 && !gone && <rect x={(len / 2 - 18) * S} y={(-wid / 2) * S} width={18 * S} height={wid * S} fill="#c83232" />}
    {onClick && <rect x={(-len / 2 - 6) * S} y={(-wid / 2 - 6) * S} width={(len + 12) * S} height={(wid + 12) * S} fill="transparent" />}
  </g>);
}
export const TRUCK_COLOR: Record<string, string> = { semi: '#3c3c3c', box: '#2878c8', trailer: '#6b6b6b' };
export const WU_COLOR = '#00d68f';
