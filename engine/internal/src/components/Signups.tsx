// Control -> Sign-ups: the final SignUpGenius list, by hour then job, with who signed up. Names only.
// The site's files are public, so the list ships encrypted (pkg/sug_roster.py); it unlocks with the control code word.
import { useEffect, useMemo, useState } from 'react';
import { useNow } from '@site/lib/clock';
import { fmtT } from '@site/lib/site';
import enc from '@event/app/roster.enc.json';
import { getSession } from '../lib/auth';
import { key } from '@site/lib/event';

interface Slot { start: number | null; end: number | null; cap: number; note: string; names: [string, number][] }
interface Roster { asOf: string; items: { job: string; slots: Slot[] }[] }
const KEY = key('rosterWord');
const b64 = (s: string) => Uint8Array.from(atob(s), c => c.charCodeAt(0));
async function unlock(word: string): Promise<Roster> {
  const km = await crypto.subtle.importKey('raw', new TextEncoder().encode(word.trim().toUpperCase()), 'PBKDF2', false, ['deriveKey']);
  const key = await crypto.subtle.deriveKey({ name: 'PBKDF2', salt: b64(enc.salt), iterations: enc.iter, hash: 'SHA-256' }, km, { name: 'AES-GCM', length: 256 }, false, ['decrypt']);
  const pt = await crypto.subtle.decrypt({ name: 'AES-GCM', iv: b64(enc.iv) }, key, b64(enc.ct));
  return JSON.parse(new TextDecoder().decode(pt));
}
const ITEMS_ONLY = new Set(['Bake Sale Items']);   // a count of baked goods, not people

export function Signups() {
  const [r, setR] = useState<Roster | null>(null); const [word, setWord] = useState(''); const [err, setErr] = useState(''); const [q, setQ] = useState('');
  const now = useNow(60000);
  useEffect(() => {   // try the control sign-in code word, then a word typed here before
    const tries = [getSession()?.token.split(':')[1] ?? '', (() => { try { return sessionStorage.getItem(KEY) ?? ''; } catch { return ''; } })()].filter(Boolean);
    (async () => { for (const w of tries) { try { setR(await unlock(w)); return; } catch { /* next */ } } })();
  }, []);
  const groups = useMemo(() => {
    if (!r) return [];
    const rows = r.items.flatMap(it => it.slots.map(s => ({ job: it.job, ...s })));
    const m = new Map<number | null, typeof rows>();
    for (const x of rows) { const h = x.start == null ? null : Math.floor(x.start / 60) * 60; m.set(h, [...(m.get(h) ?? []), x]); }
    return [...m.entries()].sort((a, b) => (a[0] ?? -1e9) - (b[0] ?? -1e9)).map(([h, xs]) => ({ h, xs: xs.sort((a, b) => (a.start ?? 0) - (b.start ?? 0) || a.job.localeCompare(b.job)) }));
  }, [r]);
  if (!r) return (<div className="card narrow"><h3>Sign-ups (final SignUpGenius list)</h3>
    <p className="muted">The list of names is locked. It opens with the control code word.</p>
    <form className="signin" onSubmit={async e => { e.preventDefault(); try { setR(await unlock(word)); try { sessionStorage.setItem(KEY, word); } catch { /* */ } } catch { setErr('That word doesn’t unlock it.'); } }}>
      <input value={word} onChange={e => { setWord(e.target.value); setErr(''); }} placeholder="Control code word" autoCapitalize="characters" aria-label="Control code word" />
      <button className="btn primary" type="submit">Unlock</button></form>{err && <p className="err">{err}</p>}</div>);
  const ql = q.trim().toLowerCase(); const hit = (n: string) => !!ql && n.toLowerCase().includes(ql);
  const nowH = Math.floor(now / 60) * 60;
  const people = r.items.reduce((n, it) => n + it.slots.reduce((m, s) => m + (ITEMS_ONLY.has(it.job) ? 0 : s.names.reduce((k, x) => k + x[1], 0)), 0), 0);
  return (<div className="signups">
    <div className="card"><h3>Sign-ups: final SignUpGenius list</h3>
      <p className="muted">As of {r.asOf} · {people} volunteer spots filled. By start time, then job. ×2 = signed up for 2 spots (bringing someone).</p>
      <div className="row"><input className="search" value={q} onChange={e => setQ(e.target.value)} placeholder="Find a name" aria-label="Find a name" />
        {groups.some(g => g.h === nowH) && <button className="btn" onClick={() => document.getElementById('su-' + nowH)?.scrollIntoView({ behavior: 'smooth', block: 'start' })}>Jump to now</button>}</div></div>
    {groups.map(g => { const xs = ql ? g.xs.filter(x => x.names.some(([n]) => hit(n)) || x.job.toLowerCase().includes(ql)) : g.xs; if (!xs.length) return null;
      return (<div key={String(g.h)} id={'su-' + g.h} className={'card suhour' + (g.h === nowH ? ' nowhour' : '')}>
        <h3>{g.h == null ? 'All day' : `Starting ${fmtT(g.h)}`}{g.h === nowH && <span className="chip open">now</span>}</h3>
        <ul className="sulist">{xs.map((x, i) => { const filled = x.names.reduce((k, n) => k + n[1], 0); const open = ITEMS_ONLY.has(x.job) ? 0 : Math.max(0, x.cap - filled);
          return <li key={i}><div className="suhead"><b>{x.job}</b>{x.note && <span className="muted"> · {x.note}</span>}
            <span className="sutime">{x.start == null ? 'all day' : `${fmtT(x.start)}–${fmtT(x.end!)}`}</span>{open > 0 && <span className="chip warn">{open} open</span>}</div>
            <div className="sunames">{x.names.length ? x.names.map(([n, k], j) => <span key={j} className={hit(n) ? 'hit' : ''}>{n}{k > 1 && !ITEMS_ONLY.has(x.job) ? ` ×${k}` : ''}{j < x.names.length - 1 ? ', ' : ''}</span>) : <span className="muted">nobody yet</span>}</div></li>; })}</ul>
      </div>); })}
  </div>);
}
