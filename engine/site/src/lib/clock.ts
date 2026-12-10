// Event clock in "minutes after 10:00 AM on the event day" (the unit the plan uses).
// Real mode: the actual time in Ohio. Rehearsal mode: add ?clock=13:20 (24 h or 1:20pm) and optionally &speed=10 to any URL;
// it sticks for the browser tab until ?clock=off.
import { useEffect, useState } from 'react';
import { SITE } from './site';
import { key } from './event';

type Rehearsal = { startT: number; realStart: number; speed: number };
const KEY = key('clock');

function parseClock(s: string): number | null {
  const m = s.trim().toLowerCase().match(/^(fri\s*)?(\d{1,2}):(\d{2})\s*(am|pm)?$/);   // 'fri 5:30pm': the night before (AA setup)
  if (!m) return null;
  let h = +m[2]; const mm = +m[3];
  if (m[4] === 'pm' && h < 12) h += 12; if (m[4] === 'am' && h === 12) h = 0;
  if (!m[4] && h < 8) h += 12;   // "1:20" means 1:20 PM on show day
  return (h - 10) * 60 + mm - (m[1] ? 1440 : 0);
}
(function initFromUrl() {
  try {
    const q = new URLSearchParams(location.search);
    const c = q.get('clock');
    if (c === 'off') sessionStorage.removeItem(KEY);
    else if (c) { const t = parseClock(c); if (t !== null) sessionStorage.setItem(KEY, JSON.stringify({ startT: t, realStart: Date.now(), speed: +(q.get('speed') || 1) } as Rehearsal)); }
  } catch { /* storage blocked: real clock */ }
})();
function rehearsal(): Rehearsal | null { try { const s = sessionStorage.getItem(KEY); return s ? JSON.parse(s) : null; } catch { return null; } }
export const isRehearsal = () => !!rehearsal();

/** minutes after 10:00 AM, event day (negative before 10, can be days off when it isn't show day) */
export function nowT(): number {
  const r = rehearsal();
  if (r) return r.startT + ((Date.now() - r.realStart) / 60000) * r.speed;
  const parts = new Intl.DateTimeFormat('en-US', { timeZone: SITE.tz, year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false })
    .formatToParts(new Date()).reduce((a, p) => ((a[p.type] = p.value), a), {} as Record<string, string>);
  const day = Date.UTC(+parts.year, +parts.month - 1, +parts.day); const [y, mo, d] = SITE.date.split('-').map(Number);
  const dayOff = Math.round((day - Date.UTC(y, mo - 1, d)) / 86400000);
  return dayOff * 1440 + (+parts.hour % 24 - 10) * 60 + +parts.minute + +parts.second / 60;
}
export const isShowDay = () => { const t = nowT(); return t > -600 && t < 840; };

export function useNow(ms = 1000) {
  const [t, setT] = useState(nowT());
  useEffect(() => { const id = setInterval(() => setT(nowT()), ms); return () => clearInterval(id); }, [ms]);
  return t;
}
export function fmtCountdown(min: number) {
  const s = Math.max(0, Math.round(min * 60)); const h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), ss = s % 60;
  return h ? `${h}h ${String(m).padStart(2, '0')}m` : `${m}:${String(ss).padStart(2, '0')}`;
}
