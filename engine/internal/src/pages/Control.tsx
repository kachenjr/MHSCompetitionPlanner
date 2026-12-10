// Control: the actual state from everyone's inputs — check-ins, bays, trucks, where every band is (GPS or last "moving" mark),
// issues and late arrivals — plus messages to everyone, a role, or one person, and the sign-in card sheet.
import { useEffect, useMemo, useState } from 'react';
import QRCode from 'qrcode';
import { ConnBar, Feed, Inbox } from '../components/Common';
import { LotMap, Legend, bayStatus } from '../components/LotMap';
import { Dot } from '@site/components/SiteMap';
import { BaySheet, EmptyBaySheet, LanePanel, TruckSheet, whereNow } from './Staff';
import { STOPS, labelOf, laneNow, stopLabel, useLive } from '../lib/live';
import { Signups } from '../components/Signups';
import { TEARDOWN_FROM, progress, taskState, tasksFor, type Phase } from '../lib/setup';
import { isRehearsal, useNow } from '@site/lib/clock';
import { ROLE_LABEL } from '../lib/auth';
import { VOL, roleById } from '@site/lib/volunteers';
import { landAfterCheckIn, useVol, workJobHref } from '../lib/vol';
import { VolSign, volLink } from '../components/VolSign';
import { toast } from '../lib/notify';
import { BANDS, LANES, POSTS, arrivalOf, fmtShort, fmtT, geoToLocal, type Band, type Pt } from '@site/lib/site';
import type { Activity } from '../lib/backend';
import { EVENT } from '@site/lib/event';

export default function Control() {
  const { live: L, add, positions } = useLive(); const now = useNow(5000); const me = useVol();
  const [bay, setBay] = useState<Band | null>(null); const [emptyBay, setEmptyBay] = useState<string | null>(null); const [truck, setTruck] = useState<{ b: Band; id: string } | null>(null); const [tab, setTab] = useState<'live' | 'people' | 'signups' | 'log' | 'cards'>('live');
  const safe = async (f: () => Promise<void>, ok: string) => { try { await f(); toast(ok); } catch (e) { toast('Not saved', String((e as Error).message), 'alert'); } };
  const VIS = BANDS.filter(b => b.trucks.length > 0);   // visiting schools (the host has no trucks or director check-in)
  const trucksInN = VIS.filter(b => L.trucksIn[b.name]).length; const dirsN = VIS.filter(b => L.checkins[b.name]).length;
  const dirLate = VIS.filter(b => !L.checkins[b.name] && !L.checkouts[b.name] && now > b.checkin);
  const late = BANDS.filter(b => bayStatus(b, L, now) === 'late');
  const issues = Object.entries(L.bays).filter(([, v]) => v.status === 'issue');
  const left = BANDS.filter(b => L.checkouts[b.name]).length;
  const openLanes = LANES.filter(l => l.id !== 'HC' && ['open', 'filling'].includes(laneNow(L, l))).length;
  const onSite = BANDS.filter(b => L.trucksIn[b.name] && !L.checkouts[b.name] && L.bays[b.name]?.status !== 'left').reduce((n, b) => n + b.trucks.filter(t => !L.trucks[t.id]?.gone).length, 0);
  // where each band is: fresh GPS from its guide, else the last "moving to" mark
  const dots = useMemo(() => BANDS.map(b => {
    const p = Object.values(positions).filter(x => x.band === b.name && Date.now() - Date.parse(x.at) < 180000).sort((a, c) => c.at.localeCompare(a.at))[0];
    if (p) return { b, at: geoToLocal(p.lat, p.lon), src: 'gps' as const, who: labelOf(L, p.id) };
    const m = L.bandLoc[b.name]; if (m && m.to !== 'done') { const st = STOPS.find(x => x.key === m.to); if (st) return { b, at: st.at(b) as Pt, src: 'mark' as const, who: m.by }; }
    return null;
  }).filter(Boolean) as { b: Band; at: Pt; src: 'gps' | 'mark'; who: string }[], [positions, L.bandLoc, L.people]);
  const undo = (a: Activity) => safe(() => add({ kind: 'UNDO', data: { target: a.id }, text: `undo: ${a.kind}` }), 'Undone');
  return (<section className="control">
    <ConnBar />
    {/* fill in for a job without signing in again (Nov 6, Jarrett): check in as a volunteer from here; the job's screen has a Control link back */}
    <div className="card row workjob">{me && !me.out
      ? <><span className="grow">You’re checked in as <b>{roleById(me.job)?.title ?? me.job}</b>.</span>
          <button className="btn primary" onClick={async () => { location.hash = await landAfterCheckIn(me.job); }}>Open my job</button><a className="btn" href={workJobHref(me)}>Switch job</a></>
      : <><span className="grow">Filling in for someone?</span><a className="btn primary" href={workJobHref(me)}>Work a job</a></>}</div>
    <div className="stats">
      <div><b>{trucksInN}/{VIS.length}</b><span>trucks in{left ? ` · ${left} left` : ''}</span></div>
      <div className={dirLate.length ? 'warn' : ''}><b>{dirsN}/{VIS.length}</b><span>directors checked in</span></div>
      <div><b>{onSite}</b><span>trucks on site</span></div>
      <div className={issues.length ? 'bad' : ''}><b>{issues.length}</b><span>issues</span></div>
      <div className={late.length ? 'warn' : ''}><b>{late.length}</b><span>overdue</span></div>
      <div><b>{Object.keys(L.guides).length}</b><span>guides on</span></div>
      <div className={L.lotFull?.full ? 'bad' : ''}><b>{L.lotFull?.full ? 'FULL' : openLanes}</b><span>{L.lotFull?.full ? 'Spectator lot' : 'Spectator lanes with room'}</span></div>
    </div>
    <nav className="tabs">{(['live', 'people', 'signups', 'log', 'cards'] as const).map(t => <button key={t} className={tab === t ? 'on' : ''} onClick={() => setTab(t)}>{{ live: 'Live map', people: 'Bands & people', signups: 'Sign-ups', log: 'Activity', cards: 'Volunteer sign' }[t]}</button>)}</nav>
    <div className="cols">
      <div className="colmain">
        {tab === 'live' && <><Legend /><LotMap L={L} now={now} height="68vh" showField onBay={setBay} onEmptyBay={setEmptyBay} onTruck={(b, id) => setTruck({ b, id })}>
          {dots.map(d => <Dot key={d.b.name} at={d.at} color={d.src === 'gps' ? '#4361ee' : '#9d4edd'} r={7} label={d.b.name} pulse={d.src === 'gps'} />)}
        </LotMap><p className="muted">Blue dots = live GPS from the band’s guide; purple = the guide’s last “moving to” mark. Tap a bay or truck to change it.</p></>}
        {tab === 'people' && <><VolunteersCard now={now} /><BandsTable now={now} onBand={setBay} /><PostsCard /><PeopleTable /></>}
        {tab === 'signups' && <Signups />}
        {tab === 'log' && <><StartFresh /><div className="card"><Feed items={L.feed} onUndo={undo} limit={300} /></div></>}
        {tab === 'cards' && <Cards />}
      </div>
      <aside className="colside">
        {(issues.length > 0 || late.length > 0 || dirLate.length > 0) && <div className="card alertcard"><h3>Needs attention</h3>
          {issues.map(([n, v]) => <p key={n}><b>{n}</b>: {v.actualBand ? `${v.actualBand} is parked here. ` : ''}{v.note} <small>({v.by} {fmtShort(v.et)})</small></p>)}
          {late.map(b => <p key={b.name}><b>{b.name}</b> trucks overdue — expected {fmtT(arrivalOf(b))}{L.checkins[b.name] ? ' (director is here)' : ''}</p>)}
          {dirLate.map(b => <p key={'d' + b.name}><b>{b.name}</b> director not checked in — due by {fmtT(b.checkin)}{L.trucksIn[b.name] ? ' (trucks are here)' : ''}</p>)}</div>}
        <div className={'card' + (L.lotFull?.full ? ' alertcard' : '')}><h3>Spectator lot</h3><LanePanel compact /></div>
        <SetupCard />
        <Compose />
        <Inbox limit={4} />
        <div className="card"><h3>Latest</h3><Feed items={L.feed} limit={12} /></div>
        <div className="card"><h3>Rehearsal</h3><p className="muted">Add <code>?clock=13:20</code> (and <code>&amp;speed=10</code>) to the address to run the screens on a pretend clock; <code>?clock=off</code> to stop. {isRehearsal() ? <b>Rehearsal clock is on in this tab.</b> : null}</p></div>
      </aside>
    </div>
    {bay && <BaySheet b={bay} onClose={() => setBay(null)} safe={safe} />}
    {emptyBay && <EmptyBaySheet id={emptyBay} onClose={() => setEmptyBay(null)} safe={safe} />}
    {truck && <TruckSheet b={truck.b} id={truck.id} onClose={() => setTruck(null)} onBay={() => { setBay(truck.b); setTruck(null); }} safe={safe} />}
  </section>);
}

function BandsTable({ now, onBand }: { now: number; onBand: (b: Band) => void }) {
  const { live: L, positions } = useLive();
  const guideOf = (n: string) => Object.entries(L.guides).filter(([, b]) => b === n).map(([g]) => g);
  return (<div className="card"><p className="muted">Tap a school to open its bay (also for bays that have emptied and dropped off the map).</p><table className="grid"><thead><tr><th>Band</th><th>Arrive</th><th>Perform</th><th>Status</th><th>Where</th><th>Guide</th></tr></thead><tbody>
    {[...BANDS].sort((a, b) => a.perform - b.perform).map(b => { const st = bayStatus(b, L, now); const m = L.bandLoc[b.name]; const g = guideOf(b.name);
      const gp = g.map(x => positions[x]).find(p => p && Date.now() - Date.parse(p.at) < 180000);
      return <tr key={b.name}><td><button className="link" onClick={() => onBand(b)} title="Open the bay"><b>{b.name}</b></button><br /><small>{whereNow(L, b)}</small></td><td>{fmtShort(arrivalOf(b))}{b.trucks.length > 0 && <><br /><small>{L.trucksIn[b.name] ? `trucks ✓ ${fmtShort(L.trucksIn[b.name].et)}` : 'trucks —'}<br />{L.checkins[b.name] ? `director ✓ ${fmtShort(L.checkins[b.name].et)}` : `director — (by ${fmtShort(b.checkin)})`}</small></>}</td><td>{fmtShort(b.perform)}</td>
        <td className={'st-' + st}>{L.checkouts[b.name] ? `left ${fmtShort(L.checkouts[b.name].et)}` : st === 'in' ? 'on site' : st}</td><td>{m ? `${stopLabel(m.to, b)} (${fmtShort(m.et)})` : '—'}</td><td>{g.map(x => labelOf(L, x)).join(', ') || <span className="muted">none</span>}{gp && <small> · GPS</small>}</td></tr>; })}
  </tbody></table></div>);
}

/** Volunteers who checked in with the QR at volunteer check-in: by job, who is here since when, who has left, and anyone still
 *  checked in after their job's last shift ended (clear the list at teardown). */
function VolunteersCard({ now }: { now: number }) {
  const { live: L } = useLive();
  const all = Object.entries(L.vols); const here = all.filter(([, v]) => !v.out); const gone = all.filter(([, v]) => v.out);
  const byJob = new Map<string, typeof here>(); for (const x of here) { const k = x[1].job; byJob.set(k, [...(byJob.get(k) ?? []), x]); }
  const order = VOL.roles.map(r => r.id).filter(id => byJob.has(id)).concat([...byJob.keys()].filter(k => !roleById(k)));
  const lastEnd = (id: string) => { const r = roleById(id); return r && r.shifts.length ? Math.max(...r.shifts.map(x => x[1])) : null; };
  return (<div className="card"><h3>Volunteers checked in <small className="muted">· {here.length} here{gone.length ? ` · ${gone.length} checked out` : ''}</small></h3>
    {here.length === 0 ? <p className="muted">Nobody has checked in with the QR code yet.</p> :
    <table className="grid"><thead><tr><th>Job</th><th>Here now</th></tr></thead><tbody>
      {order.map(id => { const end = lastEnd(id); return <tr key={id}><td><b>{roleById(id)?.title ?? id}</b></td>
        <td>{byJob.get(id)!.sort((a, b) => a[1].since - b[1].since).map(([k, v]) => <span key={k} className={'chip vname' + (end !== null && now > end + 15 ? ' fullc' : '')} title={end !== null && now > end + 15 ? 'Still checked in after the last shift ended' : ''}>{v.name} · {fmtShort(v.since)}</span>)}</td></tr>; })}
    </tbody></table>}
    {gone.length > 0 && <details><summary>Checked out ({gone.length})</summary><p>{gone.map(([k, v]) => <span key={k} className="chip vname">{v.name} · {roleById(v.job)?.title ?? v.job} · {fmtShort(v.since)}–{fmtShort(v.out!)}</span>)}</p></details>}
    <p className="muted">Red = still checked in after that job’s last shift ended.</p>
  </div>);
}

/** Everyone who has signed in: the name they typed, this phone's identity (Parking 7F3), and what they did last. */
function PeopleTable() {
  const { live: L } = useLive();
  const people = Object.values(L.people).sort((a, b) => a.role.localeCompare(b.role) || a.card.localeCompare(b.card, undefined, { numeric: true }));
  return (<div className="card"><h3>People signed in</h3>{people.length === 0 ? <p className="muted">Nobody has signed in yet.</p> :
    <table className="grid"><thead><tr><th>Name</th><th>Phone</th><th>Post / guiding</th><th>Last action</th></tr></thead><tbody>
    {people.map(p => <tr key={p.card}><td><b>{p.name ?? <span className="muted">no name yet</span>}</b></td><td>{p.card}<br /><small>{ROLE_LABEL[p.role as keyof typeof ROLE_LABEL] ?? p.role}</small></td>
      <td>{L.posts[p.card]?.post ?? L.guides[p.card] ?? (p.role !== 'control' ? <span className="muted">—</span> : '')}</td>
      <td>{p.last || <span className="muted">signed in</span>} <small>· {fmtShort(p.lastEt)}</small></td></tr>)}
    </tbody></table>}</div>);
}

function Compose() {
  const { add, live: L } = useLive(); const [to, setTo] = useState('all'); const [text, setText] = useState('');
  const send = async (e: React.FormEvent) => { e.preventDefault(); if (!text.trim()) return; try { await add({ kind: 'MESSAGE', to, text: text.trim() }); setText(''); toast('Message sent'); } catch (er) { toast('Not sent', String((er as Error).message), 'alert'); } };
  return (<form className="card compose" onSubmit={send}><h3>Send a message</h3>
    <select value={to} onChange={e => setTo(e.target.value)} aria-label="Send to">
      <option value="all">Everyone signed in</option><option value="role:staff">All parking staff</option><option value="role:guide">All band guides</option><option value="role:control">Control</option>
      <optgroup label="One person">{Object.values(L.people).filter(p => p.role in ROLE_LABEL).sort((a, b) => (a.name ?? a.card).localeCompare(b.name ?? b.card)).map(p =>
        <option key={p.card} value={`user:${p.card}`}>{labelOf(L, p.card)}{L.guides[p.card] ? ` (${L.guides[p.card]})` : ''} — {ROLE_LABEL[p.role as keyof typeof ROLE_LABEL]}</option>)}</optgroup>
    </select>
    <textarea value={text} onChange={e => setText(e.target.value)} rows={3} placeholder="e.g. Hold trucks at Gate A for 5 minutes" />
    <button className="btn primary" type="submit">Send</button></form>);
}

/** The printable volunteer sign for the one day code (the words themselves live in AWS Parameter Store). Nothing is uploaded. */

/** Start fresh: a RESET marker in the activity log; every screen ignores what came before it (nothing is deleted, and undoing
 *  the RESET line in this log brings it all back). Also puts the public parking card back to the defaults. Passphrase: RUFUS. */
function StartFresh() {
  const { add, backend } = useLive(); const [p, setP] = useState(''); const ok = p.trim().toUpperCase() === 'RUFUS';
  const go = async () => {
    try {
      await add({ kind: 'RESET', text: 'start fresh' });
      for (const l of LANES) await backend?.setLot(l.id, l.opens !== undefined ? 'closed' : 'open').catch(() => {});
      await backend?.setLot('lot', 'open').catch(() => {});
      setP(''); toast('Started fresh', 'Earlier taps are ignored. Undo the “Started fresh” line in the log to bring them back.');
    } catch (e) { toast('Not saved', String((e as Error).message), 'alert'); }
  };
  return (<div className="card"><h3>Start fresh</h3>
    <p className="muted">Clears every check-in, bay, truck, lane, post, guide band and volunteer check-in from all screens (after testing, and {EVENT.weekday} morning before the gates open). Nothing is deleted: undo the “Started fresh” line below to bring it back. Type the passphrase to turn the button on.</p>
    <p className="row"><input value={p} onChange={e => setP(e.target.value)} placeholder="passphrase" autoCapitalize="characters" autoComplete="off" aria-label="Start fresh passphrase" />
      <button className="btn warn" disabled={!ok} onClick={go}>Start fresh</button></p></div>);
}

function Cards() {
  const [w, setW] = useState(''); const word = w.replace(/[^A-Za-z0-9]/g, '').toUpperCase(); const link = volLink(w);
  return (<div className="card cards"><h3>Volunteer sign</h3>
    <p className="muted noprint">Every volunteer uses one day code; their job decides which screen they get, and they can change jobs without a new code.
      A day code only works during its window (Control works any time): a test word now, the event word from setup through event night. Change the words, or their times, in AWS Systems Manager → Parameter Store →
      <code> {EVENT.backend.codesParam}</code> (takes effect within ~10 minutes; phones on an old word are signed out). Type the day code to make the sign for the volunteer check-in table, then print.</p>
    <p className="noprint"><input value={w} onChange={e => setW(e.target.value)} placeholder="day code" autoCapitalize="characters" aria-label="Day code" />
      {word.length >= 3 && <> <code>{link}</code> <button className="link" onClick={() => navigator.clipboard?.writeText(link).then(() => toast('Link copied'))}>copy</button> <button className="btn" onClick={() => print()}>Print sign</button></>}</p>
    {word.length >= 3 && <VolSign word={w} />}
  </div>);
}

/** Who is standing where: each parking post and the cards that picked it. */
function PostsCard() {
  const { live: L } = useLive();
  const at = (id: string) => Object.entries(L.posts).filter(([, v]) => v.post === id).map(([card, v]) => labelOf(L, card) + (v.job && roleById(v.job) && v.job !== 'parking' ? ` · ${roleById(v.job)!.title.replace(/ \(.*\)$/, '')}` : ''));
  const unplaced = Object.values(L.people).filter(p => p.role === 'staff' && !L.posts[p.card]).map(p => labelOf(L, p.card));
  return (<div className="card"><h3>Parking posts</h3><table className="grid"><tbody>
    {POSTS.map(p => { const who = at(p.id); return <tr key={p.id}><th>{p.id}<br /><small className="muted">{p.detail}</small></th><td>{who.length ? who.join(', ') : <span className="muted">nobody</span>}</td></tr>; })}
  </tbody></table>{unplaced.length > 0 && <p className="muted">Signed in, no post yet: {unplaced.join(', ')}</p>}</div>);
}

/** Setup / teardown checklist progress: what is still open, what is late. */
function SetupCard() {
  const { live: L } = useLive(); const now = useNow(30000);
  const phase: Phase = now >= TEARDOWN_FROM ? 'teardown' : 'setup'; const p = progress(L, phase);
  const open = tasksFor(phase).filter(t => taskState(L, phase, t.id)?.state !== 'done');
  const late = phase === 'setup' ? open.filter(t => t.by != null && now > t.by) : [];
  if (phase === 'setup' && p.done === p.total && now > 360) return null;
  return (<div className={'card' + (late.length ? ' warncard' : '')}><h3>{phase === 'setup' ? 'Setup' : 'Teardown'}: {p.done} of {p.total} done{p.on ? ` · ${p.on} in progress` : ''}</h3>
    {late.length > 0 && <p><b>Late:</b> {late.map(t => `${t.title} (by ${fmtT(t.by!)})`).join('; ')}</p>}
    {open.length > 0 && <details><summary>{open.length} not done</summary><ul className="plain">{open.map(t => { const st = taskState(L, phase, t.id);
      return <li key={t.id}>{t.title}{st?.state === 'on' ? <small className="muted"> · {st.name ?? st.by} is on it</small> : null}</li>; })}</ul></details>}
    <p><a href={phase === 'setup' ? '#/setup/setup' : '#/setup/teardown'}>Open the checklist</a></p></div>);
}
