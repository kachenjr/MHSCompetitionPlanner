// The check-in bar at the top of a checked-in volunteer's screens (job pages, parking app, guide screen).
import { useState } from 'react';
import { roleById, type Role } from '@site/lib/volunteers';
import { useVol, volChangeJob, volCheckOut } from '../lib/vol';
import { getSession } from '../lib/auth';

/** "Checked in as Sue · Gate C · 2:41 · Check out" at the top of every job page on a phone that checked in at #/hello */
export function VolBar({ here }: { here?: Role }) {
  const v = useVol(); const [ask, setAsk] = useState(false); const [busy, setBusy] = useState(false); const [err, setErr] = useState('');
  if (!v) return null;
  const job = roleById(v.job); const t = new Date(v.at).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' });
  if (v.out) return (<div className="volbar out"><span className="grow">Thanks, <b>{v.name}</b>! You’re checked out.</span><a className="btn" href="#/hello/change">Back for another shift?</a></div>);
  const run = async (f: () => Promise<void>) => { setBusy(true); setErr(''); try { await f(); setAsk(false); } catch (e) { setErr(String((e as Error).message || e)); } setBusy(false); };
  const myPost = here && v.job === 'parking' && here.group === 'parking' && here.id !== 'parking';
  return (<div className="volbar">
    <span className="grow">Checked in as <b>{v.name}</b>{job ? <> · <a href={`#/crew/${job.id}`}>{job.title}</a></> : null} · {t}</span>
    {myPost && <button className="btn" disabled={busy} onClick={() => run(() => volChangeJob(here!.id))}>This is my post</button>}
    {ask ? <><button className="btn warn" disabled={busy} onClick={() => run(volCheckOut)}>Yes, check me out</button><button className="link" onClick={() => setAsk(false)}>Cancel</button></>
      : <button className="btn primary" onClick={() => setAsk(true)}>Check out</button>}
    <a className="link small" href="#/hello/change">Not my job? Change</a>
    {getSession()?.role === 'control' && <a className="btn" href="#/control">Back to Control</a>}   {/* Control filling in for a job (Nov 6) */}
    {err && <p className="err">{err}</p>}
  </div>);
}

