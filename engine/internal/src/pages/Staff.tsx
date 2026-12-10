// Parking staff: pick your post (a gate, Lot B, or roaming); check schools in as they arrive at your gate (everyone else gets an alert),
// mark them gone when they leave by your gate, keep the Lot B lane status current, tap a bay or truck on the map to update it.
import { useEffect, useState } from 'react';
import { ConnBar, Feed, Inbox, Sheet } from '../components/Common';
import { VolBar } from '../components/VolBar';
import { LotMap, Legend, bayStatus, STATUS_STYLE } from '../components/LotMap';
import { BusMap, TruckMap } from '@site/components/BandViews';
import { useLive, laneNow, lotLanes } from '../lib/live';
import { useNow } from '@site/lib/clock';
import { toast } from '../lib/notify';
import { VOL, roleById } from '@site/lib/volunteers';
import { postForJob } from '../lib/vol';
import { BAY, BAYS, LOT_NAME, bayInfo, bayText, baysOf, canMove, heldFor, lotOf, needFt, occupancy, plannedBays, problems, sortBays, spotText, suggestBays, whereText } from '../lib/spots';
import { BANDS, LANES, LANE_LABEL, POSTS, arrivalOf, arrivalsAt, departuresAt, directions, fmtShort, fmtT, leaveOf, postOf, type Band, type LaneStatus } from '@site/lib/site';

type Tab = 'arrivals' | 'leaving' | 'lanes' | 'map' | 'log';
const TAB_LABEL: Record<Tab, string> = { arrivals: 'Arrivals', leaving: 'Leaving', lanes: 'Spectator lanes', map: 'Lot map', log: 'Activity' };
const firstTab = (id?: string): Tab => { const p = postOf(id); if (!p) return 'arrivals'; if (p.lanes) return 'lanes'; return arrivalsAt(p).length ? 'arrivals' : 'leaving'; };

export default function Staff() {
  const { live: L, add, s, ready } = useLive(); const now = useNow(5000);
  const myPost = L.posts[s.name]?.post; const post = postOf(myPost); const myJob = roleById(L.posts[s.name]?.job ?? '');
  const [tab, setTab] = useState<Tab>(firstTab(myPost)); const [all, setAll] = useState(false); const [pick, setPick] = useState(false);
  useEffect(() => { setTab(firstTab(myPost)); setAll(false); }, [myPost]);
  const [sel, setSel] = useState<Band | null>(null); const [bay, setBay] = useState<Band | null>(null); const [truck, setTruck] = useState<{ b: Band; id: string } | null>(null);
  const ins = all ? BANDS : arrivalsAt(post); const outs = all ? BANDS : departuresAt(post);
  const order = [...ins].sort((a, b) => arrivalOf(a) - arrivalOf(b));
  // Trucks and directors check in separately (they often arrive 30+ minutes apart). Director check-in tables record the director;
  // every other post records the trucks.
  const dirPost = !!myPost?.startsWith('Check-in'); const doneMap = dirPost ? L.checkins : L.trucksIn;
  const pending = order.filter(b => !doneMap[b.name] && !L.checkouts[b.name]); const done = order.filter(b => doneMap[b.name]);
  const safe = async (f: () => Promise<void>, ok: string) => { try { await f(); toast(ok); } catch (e) { toast('Not saved', String((e as Error).message), 'alert'); } };
  const [spotFor, setSpotFor] = useState<Band | null>(null); const [emptyBay, setEmptyBay] = useState<string | null>(null);
  const trucksIn = (b: Band) => setSpotFor(b);   // asks which bays they're taking (suggested: the plan's, or the nearest open)
  const dirIn = (b: Band) => safe(() => add({ kind: 'CHECKIN', band: b.name }), `${b.name}: director checked in`);
  const checkIn = dirPost ? dirIn : trucksIn;
  const other = (b: Band) => dirPost ? (L.trucksIn[b.name] ? `trucks ✓ ${fmtShort(L.trucksIn[b.name].et)}` : 'trucks not in yet')
    : (L.checkins[b.name] ? `director ✓ ${fmtShort(L.checkins[b.name].et)}` : 'director not checked in');
  const filterNote = post && !post.all && !all;
  return (<section className="staff">
    <ConnBar />
    <VolBar />
    <div className="postbar"><span className="postpin" aria-hidden>📍</span><div><b>{myJob?.title ?? myPost ?? 'No job picked yet'}</b><small>{post ? `${myJob ? post.id + ': ' : ''}${post.detail}` : 'Pick your parking job'}{myJob && <> · <a href={`#/crew/${myJob.id}`}>job details</a></>}</small></div>
      <button className="btn" onClick={() => setPick(true)}>{myPost ? 'Change' : 'Pick job'}</button></div>
    <nav className="tabs">{(['arrivals', 'leaving', 'lanes', 'map', 'log'] as const).map(t => <button key={t} className={tab === t ? 'on' : ''} onClick={() => setTab(t)}>{TAB_LABEL[t]}</button>)}</nav>
    <Inbox limit={3} />
    {L.lotFull?.full && tab !== 'lanes' && <p className="lotfullbar">Spectator lot is FULL: send spectators to street parking <small>({L.lotFull.by} {fmtShort(L.lotFull.et)})</small></p>}
    {tab === 'arrivals' && <div>
      <h2>Arriving next{filterNote ? ` at ${myPost}` : ''}</h2>
      {pending.length === 0 && <p className="muted">{ins.length ? (dirPost ? 'Every director due here has checked in.' : 'Every school due here has its trucks in.') : `No school’s trucks come in at ${myPost}.`}</p>}
      <ul className="arrivals">{pending.map(b => { const st = bayStatus(b, L, now); const a = arrivalOf(b);
        return <li key={b.name} className={'st-' + st}>
          <button className="rowmain" onClick={() => setSel(b)}><b>{b.name}</b><span>{dirPost ? `check in by ${fmtT(b.checkin)}` : fmtT(a)} · {b.lotLabel.replace(/ \(after.*\)/, '')}{all || post?.all ? ` · in at ${b.gateIn}` : ''} · {other(b)}</span><em style={{ color: STATUS_STYLE[st].stroke }}>{STATUS_STYLE[st].label}</em></button>
          <button className="btn primary" onClick={() => checkIn(b)}>{dirPost ? 'Director here' : 'Trucks in'}</button></li>; })}</ul>
      {done.length > 0 && <><h2>{dirPost ? 'Directors checked in' : 'Trucks in'}</h2><ul className="arrivals">{done.map(b => <li key={b.name} className="st-in">
        <button className="rowmain" onClick={() => setSel(b)}><b>{b.name}</b><span>{fmtShort(doneMap[b.name].et)} by {doneMap[b.name].by} · {whereNow(L, b)} · {other(b)}</span>{L.checkouts[b.name] && <em>left the site {fmtShort(L.checkouts[b.name].et)}</em>}</button></li>)}</ul></>}
      {filterNote && <button className="link" onClick={() => setAll(true)}>Show every school</button>}
    </div>}
    {tab === 'leaving' && <Leaving outs={outs} post={filterNote ? myPost : undefined} onAll={filterNote ? () => setAll(true) : undefined} safe={safe} onSel={setSel} />}
    {tab === 'lanes' && <LanePanel />}
    {tab === 'map' && <div><Legend /><LotMap L={L} now={now} height="70vh" onBay={setBay} onEmptyBay={setEmptyBay} onTruck={(b, id) => setTruck({ b, id })} /><p className="muted">Tap an empty bay to say who’s parking there. Tap a school’s bay to say its trucks have left, that they moved, or report a problem. Tap a truck to mark it gone.</p></div>}
    {tab === 'log' && <div className="card"><Feed items={L.feed} /></div>}

    {sel && <Sheet title={sel.name} onClose={() => setSel(null)}>
      <p><b>{sel.lotLabel}</b> · expected {fmtT(arrivalOf(sel))} · {sel.trucks.map(t => t.kind).join(', ')} · {sel.buses.length} buses</p>
      <p className="muted">Trucks in at {sel.gateIn ?? '—'}, out by {sel.gateOut ?? '—'} (due out about {fmtT(leaveOf(sel))}).</p>
      <p>{directions(sel).truck}</p>
      <TruckMap b={sel} height={300} />
      <details><summary>Buses</summary><p>{directions(sel).bus}</p><BusMap b={sel} height={260} /></details>
      <div className="row">{L.trucksIn[sel.name] ? <span className="okchip">✓ Trucks in {fmtShort(L.trucksIn[sel.name].et)} by {L.trucksIn[sel.name].by}</span>
        : <button className={'btn big' + (dirPost ? '' : ' primary')} onClick={() => { trucksIn(sel); setSel(null); }}>{sel.name}: trucks in</button>}</div>
      <div className="row">{L.checkins[sel.name] ? <span className="okchip">✓ Director checked in {fmtShort(L.checkins[sel.name].et)} by {L.checkins[sel.name].by}</span>
        : <button className={'btn big' + (dirPost ? ' primary' : '')} onClick={() => { dirIn(sel); setSel(null); }}>{sel.name}: director checked in</button>}</div>
    </Sheet>}
    {bay && <BaySheet b={bay} onClose={() => setBay(null)} safe={safe} />}
    {spotFor && <SpotPicker b={spotFor} onClose={() => setSpotFor(null)} safe={safe} />}
    {emptyBay && <EmptyBaySheet id={emptyBay} onClose={() => setEmptyBay(null)} safe={safe} />}
    {truck && <TruckSheet b={truck.b} id={truck.id} onClose={() => setTruck(null)} onBay={() => { setBay(truck.b); setTruck(null); }} safe={safe} />}
    {ready && !!s.display && (pick || (!myPost && s.role === 'staff')) && <PostPicker onClose={myPost || s.role !== 'staff' ? () => setPick(false) : undefined}
      current={myJob?.id ?? undefined} onPick={(p, job) => { safe(() => add({ kind: 'POST', text: p, data: { job } }), `You’re on ${roleById(job)?.title ?? p}`); setPick(false); }} />}
  </section>);
}

/** "Which parking job are you working?" — the same parking jobs (and titles) as the volunteer page; each opens the app at its post.
 *  Asked once a parking card has a name; again from the job bar. */
export function PostPicker({ current, onPick, onClose }: { current?: string; onPick: (post: string, job: string) => void; onClose?: () => void }) {
  const jobs = VOL.roles.filter(r => postForJob(r.id));
  return (<div className="sheetbg" onClick={onClose}><div className="sheet postpick" onClick={e => e.stopPropagation()} role="dialog" aria-label="Your job">
    <div className="sheethead"><h3>Which job are you working?</h3>{onClose && <button type="button" className="link" onClick={onClose} aria-label="Close">✕</button>}</div>
    <p className="muted">Same jobs as the volunteer page. Your screen shows the schools for that job’s gate. You can change it any time.</p>
    <div className="postlist">{jobs.map(r => { const p = postOf(postForJob(r.id))!; const i = arrivalsAt(p).length, o = departuresAt(p).length;
      return <button key={r.id} className={'postopt' + (r.id === current ? ' on' : '')} onClick={() => onPick(p.id, r.id)}>
        <b>{r.id === 'parking' ? 'Parking crew (no post yet / roaming)' : r.title}</b><span>{p.id}: {p.detail}</span><small>{p.all ? (p.lanes ? 'Spectator lanes · all schools' : 'All schools') : [i ? `${i} school${i > 1 ? 's' : ''} in` : '', o ? `${o} out` : ''].filter(Boolean).join(' · ')}{p.lanes && !p.all ? ' · spectator lanes' : ''}</small></button>; })}</div>
  </div></div>);
}

/** Schools leaving by this post: one tap when a school's trucks and buses are off the site. */
function Leaving({ outs, post, onAll, safe, onSel }: { outs: Band[]; post?: string; onAll?: () => void; safe: (f: () => Promise<void>, ok: string) => void; onSel: (b: Band) => void }) {
  const { live: L, add } = useLive();
  const still = [...outs].filter(b => !L.checkouts[b.name]).sort((a, b) => leaveOf(a) - leaveOf(b));
  const gone = [...outs].filter(b => L.checkouts[b.name]).sort((a, b) => L.checkouts[b.name].et - L.checkouts[a.name].et);
  return (<div>
    <h2>Leaving{post ? ` by ${post}` : ''}</h2>
    {still.length === 0 && <p className="muted">{outs.length ? 'Every school due out here has left.' : `No school’s trucks leave by ${post}.`}</p>}
    <ul className="arrivals">{still.map(b => { const gt = b.trucks.filter(t => L.trucks[t.id]?.gone).length;
      return <li key={b.name} className={L.trucksIn[b.name] ? 'st-in' : ''}>
        <button className="rowmain" onClick={() => onSel(b)}><b>{b.name}</b><span>trucks due out about {fmtT(leaveOf(b))} · {b.lotLabel.replace(/ \(after.*\)/, '')}{!post ? ` · out by ${b.gateOut}` : ''}</span>
          <em>{!L.trucksIn[b.name] ? 'trucks not in' : gt ? `${gt} of ${b.trucks.length} trucks gone` : 'on site'}</em></button>
        <button className="btn primary" onClick={() => safe(() => add({ kind: 'CHECKOUT', band: b.name }), `${b.name} has left`)}>Left site</button></li>; })}</ul>
    {gone.length > 0 && <><h2>Gone</h2><ul className="arrivals">{gone.map(b => { const c = L.checkouts[b.name];
      return <li key={b.name}><div className="rowmain"><b>{b.name}</b><span>left {fmtShort(c.et)} · {c.by}</span></div>
        <button className="btn" onClick={() => safe(() => add({ kind: 'UNDO', data: { target: c.id }, text: 'undo: CHECKOUT' }), `${b.name} back on site`)}>Undo</button></li>; })}</ul></>}
    {onAll && <button className="link" onClick={onAll}>Show every school</button>}
  </div>);
}

/** Lot B: one tap per lane (Open / Filling / Full) and the whole-lot FULL switch. Also feeds the public General information page. */
export function LanePanel({ compact = false }: { compact?: boolean }) {
  const { live: L, add, backend } = useLive(); const now = useNow(30000); const [confirm, setConfirm] = useState(false);
  const push = (id: string, status: string) => { backend?.setLot(id, status).catch(e => console.error('lot snapshot', e)); };
  const setLane = async (id: string, st: LaneStatus) => { try { await add({ kind: 'LANE', bay: id, text: st }); push(id, st); toast(`${LANES.find(l => l.id === id)?.label}: ${LANE_LABEL[st]}`); }
    catch (e) { toast('Not saved', String((e as Error).message), 'alert'); } };
  const full = !!L.lotFull?.full;
  const allFull = lotLanes(L).every(l => laneNow(L, l) === 'full');
  const setFull = async (f: boolean) => { setConfirm(false); try { await add({ kind: 'LOT_FULL', text: f ? 'full' : 'open' }); push('lot', f ? 'full' : 'open'); toast(f ? 'Alert sent: spectator lot is FULL' : 'Spectator lot has space again'); }
    catch (e) { toast('Not saved', String((e as Error).message), 'alert'); } };
  return (<div className={'lanes' + (compact ? ' compact' : '')}>
    {!compact && <><h2>Spectator lot lanes</h2><p className="muted">Every lane starts Open. Tap what you see. It shows on the public General information page, and Control sees it live.</p></>}
    <ul className="lanelist">{LANES.map(l => { const st = L.lanes[l.id]; const eff = laneNow(L, l); const later = l.opens !== undefined && now < l.opens;
      const halfLate = l.opens === undefined && l.parts.some(p => p.opens !== undefined);
      return <li key={l.id} className={'ls-' + eff}>
        <div className="lanename"><b>{l.label}</b><small>{l.spaces} spaces{eff === 'closed' ? ` · closed: truck Lot B${later ? ` until ~${fmtShort(l.opens!)}` : ''}` : ''}{halfLate ? ' · north half is truck Lot B until ~' + fmtShort(Math.max(...l.parts.map(p => p.opens ?? 0))) : ''}{st ? ` · ${st.by} ${fmtShort(st.et)}` : ''}</small></div>
        <div className="seg" role="group" aria-label={l.label}>{(['open', 'filling', 'full'] as const).map(k =>
          <button key={k} className={'s-' + k + (eff === k ? ' on' : '')} aria-pressed={eff === k} onClick={() => setLane(l.id, k)}>{LANE_LABEL[k]}</button>)}</div>
      </li>; })}</ul>
    {full ? <button className="btn bad big" onClick={() => setFull(false)}>Spectator lot is FULL · tap when space opens up</button>
      : confirm ? <div className="row"><button className="btn warn big" onClick={() => setFull(true)}>Yes: alert everyone, spectators to the street</button><button className="btn" onClick={() => setConfirm(false)}>Cancel</button></div>
      : <><button className="btn warn big" disabled={!allFull} onClick={() => setConfirm(true)}>Send alert: spectator lot is FULL</button>
          <p className="muted small">{allFull ? 'Every lane is Full. This alerts all parking staff and Control, and the public page says the lot is full.'
            : <>Turns on when every lane above is marked Full. <button className="link" onClick={() => setConfirm(true)}>Send it anyway</button></>}</p></>}
  </div>);
}

/** Tapping a truck on the map: confirm before marking it gone (a school's last truck gone = its bay is empty and drops off the map). */
export function TruckSheet({ b, id, onClose, onBay, safe }: { b: Band; id: string; onClose: () => void; onBay: () => void; safe: (f: () => Promise<void>, ok: string) => void }) {
  const { live: L, add } = useLive(); const t = L.trucks[id]; const k0 = b.trucks.find(x => x.id === id)?.kind ?? 'truck'; const kind = ({ box: 'box truck', semi: 'semi', trailer: 'trailer' } as Record<string, string>)[k0] ?? k0;
  const left = b.trucks.filter(x => x.id !== id && !L.trucks[x.id]?.gone).length;
  return (<Sheet title={`${b.name}: ${kind}`} onClose={onClose}>
    {t?.gone ? <><p>Marked gone {fmtShort(t.et)} by {t.by}.</p>
      <button className="btn big" onClick={() => { safe(() => add({ kind: 'TRUCK_BACK', truck: id, band: b.name }), 'Marked back on site'); onClose(); }}>It’s still here (undo)</button></>
      : <><p className="muted">{left ? `${b.name} has ${left} other vehicle${left > 1 ? 's' : ''} here.` : `This is ${b.name}’s last vehicle here: marking it gone empties the bay.`}</p>
        <button className="btn warn big" onClick={() => { safe(() => add({ kind: 'TRUCK_GONE', truck: id, band: b.name }), `${b.name} ${kind} marked gone`); onClose(); }}>This {kind} has left the site</button></>}
    <button className="btn" onClick={onBay}>Open {b.name}’s bay instead</button>
  </Sheet>);
}

/** "Where are they parking?" (Jarrett, Nov 2): the gate attendant picks the school that pulled in; its bays are suggested (the
 *  plan's if they're open, else the nearest open bays that fit) and one tap records them. Other bays can be tapped instead; a choice
 *  that differs from the suggestion is confirmed, with what's wrong with it (taken, held for a school still to come, boxed in, too
 *  short). move = the school is already in and has moved (parking lead/manager, truck attendants, Control). start = bays to begin
 *  with (an empty bay tapped on the map). */
export function SpotPicker({ b, onClose, safe, move, start }: { b: Band; onClose: () => void; safe: (f: () => Promise<void>, ok: string) => void; move?: boolean; start?: string[] }) {
  const { live: L, add } = useLive(); const plan = plannedBays(b); const occ = occupancy(L);
  const sug = move ? baysOf(L, b) : suggestBays(L, b);
  const [sel, setSel] = useState<string[]>(start ?? []); const [ask, setAsk] = useState(false);
  const lot = lotOf(sug.length ? sug : plan); const [more, setMore] = useState(!!start?.length && lotOf(start) !== lot);
  const commit = (ids: string[]) => { const t = spotText(ids);
    safe(() => move ? add({ kind: 'SPOT', band: b.name, text: t }) : add({ kind: 'TRUCKS_IN', band: b.name, data: { spot: t } }), `${b.name}: ${move ? 'now in' : 'trucks in,'} ${bayText(ids)}`); onClose(); };
  const same = (x: string[], y: string[]) => spotText(x) === spotText(y);
  const toggle = (id: string) => { setAsk(false); setSel(s => s.includes(id) ? s.filter(x => x !== id) : lotOf(s) && lotOf(s) !== lotOf([id]) ? [id] : sortBays([...s, id])); };
  const note = (ids: string[]) => { const w = ids.map(id => bayInfo(L, id, b, occ)); const inn = w.flatMap(x => x.who.map(o => o.name)); const held = w.flatMap(x => x.held.map(o => o.name));
    return inn.length ? `${[...new Set(inn)].join(', ')} in it` : held.length ? `held for ${[...new Set(held)].join(', ')}` : 'open'; };
  const sugProblems = problems(L, b, sug, occ); const planProblems = plan.length ? problems(L, b, plan, occ) : []; const selProblems = sel.length ? problems(L, b, sel, occ) : [];
  const grid = (l: string) => { const ids = BAYS.filter(x => x.lot === l).map(x => x.id);
    // Lots A/B as the lot looks on the map (up = north): one row per lane, back (left, even) bay then front (right, odd)
    const order = l === 'A' || l === 'B' ? ids.flatMap((id, k) => k % 2 ? [] : [ids[k + 1], id]).filter(Boolean) : ids;
    return <div className={'spotgrid baygrid' + (l === 'A' || l === 'B' ? ' lane2' : '')} role="group" aria-label={LOT_NAME[l]}>{order.map(id => { const x = bayInfo(L, id, b, occ);
      return <button key={id} className={'btn bay-' + x.state + (sel.includes(id) ? ' on' : '') + (plan.includes(id) ? ' planned' : '')} aria-pressed={sel.includes(id)} onClick={() => toggle(id)}>
        <b>{id}</b><small>{x.who.length ? x.who.map(o => o.name).join(', ') : x.held.length ? `held: ${x.held.map(o => o.name).join(', ')}` : 'open'}{plan.includes(id) ? ' · planned' : ''}</small></button>; })}</div>; };
  const lots = (lot === 'A' ? ['A', 'B'] : lot === 'B' ? ['B', 'A'] : [lot]); const others = ['A', 'B', 'C', 'L'].filter(l => !lots.includes(l));
  if (ask && sel.length) return (<Sheet title={`${b.name}: ${bayText(sel)}?`} onClose={onClose}>
    <p>Put <b>{b.name}</b> in <b>{whereText(sel)}</b> instead of {move ? 'where they are now' : 'the suggested'} {bayText(sug)}?</p>
    {selProblems.length > 0 && <ul className="err">{selProblems.map(p => <li key={p}>{p}</li>)}</ul>}
    <p className="muted">{move ? `${bayText(sug)} opens up.` : `${bayText(sug)} stays open${!same(sug, plan) ? ` (${b.name} was planned in ${bayText(plan)})` : ''}.`}</p>
    <button className="btn primary big" onClick={() => commit(sel)}>Yes, {bayText(sel)}</button>
    <button className="btn big" onClick={() => setAsk(false)}>Back</button>
  </Sheet>);
  return (<Sheet title={move ? `${b.name}: which bays are they in now?` : `${b.name}: where are they parking?`} onClose={onClose}>
    <p className="muted">{move ? `Now in ${bayText(sug)}. Tap the bays their trucks are in now.` : `${b.trucks.length} vehicle${b.trucks.length === 1 ? '' : 's'}: ${b.trucks.map(t => t.kind).join(', ')} (about ${Math.round(needFt(b))} ft). Tap the suggestion, or tap other bays below.`}</p>
    {!move && <button className="btn primary big spotsug" onClick={() => commit(sug)}>{whereText(sug)}{same(sug, plan) ? ' (planned)' : ` (instead of planned ${bayText(plan)})`}<small>{sugProblems.length ? sugProblems[0] : planProblems.length && !same(sug, plan) ? planProblems[0] : note(sug)}</small></button>}
    <h4 className="taskh">{move ? 'Bays' : 'Other bays'} in {lots.map(l => LOT_NAME[l]).join(' and ')}</h4>
    {lots.map(l => <div key={l}>{lots.length > 1 && <small className="muted">{LOT_NAME[l]}{l === 'A' || l === 'B' ? ' (left = back half, right = front half)' : ''}</small>}{grid(l)}</div>)}
    {more ? others.map(l => <div key={l}><small className="muted">{LOT_NAME[l]}</small>{grid(l)}</div>) : <button className="link" onClick={() => setMore(true)}>Another lot…</button>}
    {sel.length > 0 && <div className="spotgo">{same(sel, sug)
      ? <button className="btn primary big" onClick={() => commit(sel)}>{move ? 'Keep' : 'Park in'} {bayText(sel)}</button>
      : <button className="btn warn big" onClick={() => setAsk(true)}>{move ? 'Move to' : 'Park in'} {bayText(sel)} instead…</button>}</div>}
  </Sheet>);
}
/** "Lot A · Bays A3–A4" (where the trucks are), with the planned bays when they differ */
export const whereNow = (L: ReturnType<typeof useLive>['live'], b: Band) => { const a = baysOf(L, b), p = plannedBays(b); return !p.length ? b.lotLabel : spotText(a) === spotText(p) ? whereText(p) : `${whereText(a)} (planned ${bayText(p)})`; };
/** An empty bay tapped on the map: "Who's parking here?" Schools not in yet, the one(s) it's held for first, then by arrival time. */
export function EmptyBaySheet({ id, onClose, safe }: { id: string; onClose: () => void; safe: (f: () => Promise<void>, ok: string) => void }) {
  const { live: L } = useLive(); const [b, setB] = useState<Band | null>(null);
  const held = heldFor(L, id); const rest = BANDS.filter(o => o.trucks.length && !L.trucksIn[o.name] && !L.checkouts[o.name] && !held.includes(o)).sort((x, y) => arrivalOf(x) - arrivalOf(y));
  if (b) { const plan = plannedBays(b); const start = plan.includes(id) ? plan : [id]; return <SpotPicker b={b} onClose={onClose} safe={safe} start={start} />; }
  return (<Sheet title={`${bayText([id])}: who’s parking here?`} onClose={onClose}>
    <p className="muted">{BAY.get(id)?.label}. {held.length ? `Held for ${held.map(o => o.name).join(' and ')}.` : 'Open.'}</p>
    <ul className="arrivals">{[...held, ...rest].map(o => <li key={o.name}><button className="rowmain" onClick={() => setB(o)}><b>{o.name}</b><span>{fmtT(arrivalOf(o))} · planned {bayText(plannedBays(o))}</span></button></li>)}</ul>
  </Sheet>);
}

export function BaySheet({ b, onClose, safe }: { b: Band; onClose: () => void; safe: (f: () => Promise<void>, ok: string) => void }) {
  const { live: L, add, s } = useLive(); const now = useNow(30000); const [issue, setIssue] = useState(false); const [note, setNote] = useState(''); const [pick, setPick] = useState<'in' | 'move' | null>(null);
  const mover = canMove(s.role, L.posts[s.name]?.job);   // moving a school that's in: parking lead/manager, truck attendants, Control
  const st = L.bays[b.name]; const ci = L.trucksIn[b.name]; const dir = L.checkins[b.name]; const S = bayStatus(b, L, now);
  // A bay fills when the school's trucks are in: from the gate (Arrivals), the truck lots, Control, or right here. Directors check in separately.
  const stateLine = S === 'issue' ? null : S === 'left' ? `Trucks have left${st?.status === 'left' ? ` · ${st.by} ${fmtShort(st.et)}` : ''}`
    : ci ? `Trucks are in · ${ci.by} ${fmtShort(ci.et)}` : `Empty · trucks due about ${fmtShort(arrivalOf(b))}`;
  if (pick) return <SpotPicker b={b} move={pick === 'move'} onClose={onClose} safe={safe} />;
  return (<Sheet title={`${ci ? whereNow(L, b) : b.lotLabel.replace(/ \(after.*\)/, '')} — ${b.name}`} onClose={onClose}>
    {st?.status === 'issue' && <p className="err">Issue: {st.actualBand ? st.actualBand + ' is parked here. ' : ''}{st.note ?? ''} · {st.by} {fmtShort(st.et)}</p>}
    {stateLine && <p className="muted">{stateLine}</p>}
    <p className="muted">{dir ? `Director checked in ${fmtShort(dir.et)} (${dir.by})` : `Director not checked in yet (due by ${fmtShort(b.checkin)})`}</p>
    {!issue && <div className="stack">
      {!ci && S !== 'left' && <button className="btn primary big" onClick={() => setPick('in')}>{b.name}’s trucks are here</button>}
      {ci && S !== 'left' && (mover ? <button className="btn big" onClick={() => setPick('move')}>They moved to other bays</button>
        : <p className="muted small">In the wrong bays? The parking lead, a truck attendant or Control can move them on the app.</p>)}
      {ci && S !== 'left' && <button className="btn primary big" onClick={() => { safe(() => add({ kind: 'BAY_LEFT', bay: b.name, band: b.name }), `${b.name}: trucks left`); onClose(); }}>Trucks have left this bay</button>}
      {S === 'left' && <button className="btn primary big" onClick={() => { safe(() => add({ kind: 'BAY_BACK', bay: b.name, band: b.name }), `${b.name}: trucks back`); onClose(); }}>Trucks are back in the bay (undo “left”)</button>}
      {(ci || S === 'left') && <button className="btn big" onClick={() => { safe(() => add({ kind: 'BAY_RESET', bay: b.name, band: b.name }), `${b.name}: bay empty`); onClose(); }}>Reset to empty (trucks not here yet)</button>}
      <button className="btn warn big" onClick={() => setIssue(true)}>Report a problem (blocked lane, truck too long…)</button>
      {st?.status === 'issue' && <button className="btn" onClick={() => { safe(() => add({ kind: 'BAY_CLEAR', bay: b.name, band: b.name }), 'Cleared'); onClose(); }}>Clear the issue</button>}
    </div>}
    {issue && <form className="stack" onSubmit={e => { e.preventDefault(); safe(() => add({ kind: 'BAY_ISSUE', bay: b.name, band: b.name, text: note || null }), 'Problem reported'); onClose(); }}>
      <label>What’s wrong<input value={note} onChange={e => setNote(e.target.value)} placeholder="e.g. semi too long, blocking the lane" /></label>
      <button className="btn warn big" type="submit">Send issue to everyone</button>
    </form>}
  </Sheet>);
}
