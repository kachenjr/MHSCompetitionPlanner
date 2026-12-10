// Setup crew checklist (#/setup) and the same list in reverse for teardown (#/setup/teardown). Anyone signed in can use it.
// One person per task: "I'm on it" claims it, "Done" checks it off; finished tasks stay on the list with who and when.
import { useState } from 'react';
import { PageHead } from '@site/components/Brand';
import { Dot, SiteMap } from '@site/components/SiteMap';
import { BaseLayers } from '@site/components/Layers';
import { useNow } from '@site/lib/clock';
import { fmtShort, fmtT, type Pt } from '@site/lib/site';
import { useLiveOpt } from '../lib/live';
import { useVol } from '../lib/vol';
import { personLabel } from '../lib/auth';
import { toast } from '../lib/notify';
import { ConnBar, Sheet } from '../components/Common';
import { VolBar } from '../components/VolBar';
import { DAYS, PRACTICE_UNTIL, SETUP_WHEN, TASK_KINDS, TEARDOWN_FROM, TEARDOWN_WHEN, dayOf, taskState, tasksFor, type Phase, type SetupTask } from '../lib/setup';
import { ASK_FOR } from '@event/app/places';


/** A drawing of an A-frame sign with its insert's words, so the crew can match insert to spot. A real photo (task.photo, a file in
 *  internal/public/signs/) replaces the drawing when we have one. */
export function SignPicture({ t }: { t: SetupTask }) {
  if (t.photo) return <img className="signpic" src={t.photo} alt={`The ${t.title} sign`} />;
  const words = t.title.replace(/\s*\([^)]*\)/g, '').trim().split(/\s+/); const lines: string[] = [];
  for (const w of words) { const l = lines[lines.length - 1]; if (l && (l + ' ' + w).length <= 11) lines[lines.length - 1] = l + ' ' + w; else lines.push(w); }
  const arrows = /arrow/i.test(t.title + ' ' + t.qty); const fs = lines.length > 3 ? 20 : 24; const top = (arrows ? 83 : 95) - lines.length * fs * 0.55 + fs * 0.8;
  return (<svg className="signpic" viewBox="0 0 200 230" role="img" aria-label={`Drawing of the ${t.title} sign`}>
    <path d="M40 210 L62 18 M160 210 L138 18" stroke="#555" strokeWidth="8" strokeLinecap="round" />
    <path d="M58 22 H142 L156 168 H44 Z" fill="#1d1d1d" stroke="#555" strokeWidth="4" strokeLinejoin="round" />
    <rect x="56" y="34" width="88" height="122" rx="3" fill="#fff" />
    {lines.map((l, i) => <text key={i} x="100" y={top + i * fs * 1.1} textAnchor="middle" fontFamily="Bebas Neue, Impact, sans-serif" fontSize={fs} fill="#111"
      textLength={l.length > 7 ? 80 : undefined} lengthAdjust="spacingAndGlyphs">{l}</text>)}
    {arrows && <text x="100" y="146" textAnchor="middle" fontSize="26" fill="#111">➜</text>}
  </svg>);
}

function TaskMap({ at }: { at: Pt }) {
  return (<SiteMap focus={[at[0] - 240, at[1] - 170, at[0] + 240, at[1] + 170]} height={240}>
    <BaseLayers gates field /><Dot at={at} color="#ff4fd8" r={9} pulse />
  </SiteMap>);
}

export default function Setup({ phase: initial }: { phase?: Phase }) {
  const c = useLiveOpt(); const vol = useVol(); const now = useNow(15000);   // no live connection = not signed in (practice run only)
  const L = c?.live; const sName = c?.s.name ?? 'guest';
  const phase: Phase = initial ?? (now >= TEARDOWN_FROM ? 'teardown' : 'setup');
  const [show, setShow] = useState<'all' | 'open' | 'mine'>('all'); const [sel, setSel] = useState<SetupTask | null>(null);
  const me = c?.s.display ?? vol?.name ?? null; const tear = phase === 'teardown';
  // practice run until Friday 5:00 PM: taps are kept on this phone only (nothing is written to the shared list)
  const practice = now < PRACTICE_UNTIL || !c;
  const [pr, setPr] = useState<Record<string, { state: 'on' | 'done'; by: string; name?: string; et: number; id: string }>>({});
  const stOf = (id: string) => practice || !L ? pr[`${phase}:${id}`] : taskState(L, phase, id);
  const TASKS = tasksFor(phase);   // teardown has one extra task (the gate barricades, Nov 6)
  const sts = TASKS.map(t => stOf(t.id)); const p = { done: sts.filter(x => x?.state === 'done').length, on: sts.filter(x => x?.state === 'on').length, total: TASKS.length };
  const act = (t: SetupTask, text: 'on' | 'done' | 'open', ok: string) => {
    if (practice) { setPr(m => { const k = `${phase}:${t.id}`; const n = { ...m }; if (text === 'open') delete n[k]; else n[k] = { state: text, by: sName, name: me ?? 'you', et: now, id: k }; return n; });
      toast(ok, 'Practice run: not saved'); return; }
    c!.add({ kind: 'TASK', text, actorName: me, data: { task: t.id, phase } }).then(() => toast(ok)).catch(e => toast('Not saved', String((e as Error).message), 'alert'));
  };
  const visible = (t: SetupTask) => { const st = stOf(t.id); return show === 'all' || (show === 'open' ? st?.state !== 'done' : st?.by === sName); };
  return (<section className="setup">
    {c && <ConnBar />}<VolBar />
    <PageHead eyebrow={tear ? TEARDOWN_WHEN : SETUP_WHEN} title={tear ? 'Teardown checklist' : 'Setup checklist'}>
      <p>{tear ? 'Everything that went out comes back. Pick a task, tap “I’m on it”, bring it back where it says, then tap “Done”.'
        : 'One person per task (bring a friend if it’s heavy). Pick one, tap “I’m on it”, set it out where it says, then tap “Done”.'} Not sure? Ask for {ASK_FOR}.</p>
    </PageHead>
    {practice && <div className="card practicebar"><b>Practice run.</b> Try it, no code needed: pick a task, tap “I’m on it” and “Done”. Your taps stay on this phone and aren’t saved.
      The real checklist starts {fmtT(PRACTICE_UNTIL)}, an hour before setup ({fmtT(PRACTICE_UNTIL + 60)}); from then you sign in with the volunteer code.</div>}
    <div className="card setupbar">
      <div className="prog"><b>{p.done} of {p.total} done</b>{p.on > 0 && <span> · {p.on} in progress</span>}<span className="track"><i style={{ width: `${(100 * p.done) / p.total}%` }} /></span></div>
      <div className="row">
        <a className={'btn' + (!tear ? ' primary' : '')} href="#/setup/setup">Setup</a><a className={'btn' + (tear ? ' primary' : '')} href="#/setup/teardown">Teardown</a>
        <span className="seg">{(['all', 'open', 'mine'] as const).map(k => <button key={k} className={show === k ? 'on' : ''} onClick={() => setShow(k)}>{{ all: 'All', open: 'Not done', mine: 'Mine' }[k]}</button>)}</span>
      </div>
    </div>
    {/* setup: Friday night, then Saturday morning (AA, Nov 2), each by kind; teardown: by kind */}
    {(tear ? [null] : DAYS).map(d => { const dts = TASKS.filter(t => visible(t) && (!d || dayOf(t) === d.id)); if (!dts.length) return null;
      return (<div key={d?.id ?? 'all'}>{d && <><h2 className="dayhead">{d.title}</h2><p className="muted">{d.sub}</p></>}
      {TASK_KINDS.map(g => { const ts = dts.filter(t => t.kind === g.id); if (!ts.length) return null;
      return (<div key={g.id}>{d ? <h3 className="kindhead">{g.title}</h3> : <h2 className="dayhead">{g.title}</h2>}<ul className="tasks">{ts.map(t => { const st = stOf(t.id);
        const late = !tear && t.by != null && now > t.by && st?.state !== 'done';
        return <li key={t.id} className={'task ' + (st?.state ?? 'open') + (late ? ' late' : '')}><button className="rowmain" onClick={() => setSel(t)}>
          <span className="tick" aria-hidden>{st?.state === 'done' ? '✓' : st?.state === 'on' ? '◐' : '○'}</span>
          {t.photo && <img className="signthumb" src={t.photo} alt="" loading="lazy" />}
          <span className="tx"><b>{t.title}</b><small>{tear ? `Back to: ${t.back}` : `${t.qty} · ${t.where}`}</small>
            {st?.state === 'done' && <em>Done by {st.name ?? personLabel(st.by)} at {fmtShort(st.et)}</em>}
            {st?.state === 'on' && <em>{st.by === sName ? 'You’re on it' : `${st.name ?? personLabel(st.by)} is on it`} (since {fmtShort(st.et)})</em>}</span>
          {!tear && t.by != null && st?.state !== 'done' && <span className={'by' + (late ? ' bad' : '')}>by {fmtT(t.by)}</span>}
        </button></li>; })}</ul></div>); })}</div>); })}
    {sel && (() => { const t = sel; const st = stOf(t.id); const mine = st?.by === sName;
      return (<Sheet title={t.title} onClose={() => setSel(null)}>
        <dl className="taskinfo">
          <dt>What</dt><dd>{t.qty}</dd>
          {tear ? <><dt>Where it is</dt><dd>{t.where}</dd><dt>Bring it back to</dt><dd>{t.back}</dd></>
            : <><dt>Get it from</dt><dd>{t.from}</dd><dt>Where it goes</dt><dd>{t.where}</dd>{t.by != null && <><dt>Out by</dt><dd>{fmtT(t.by)}</dd></>}</>}
          {t.note && <><dt>Note</dt><dd>{t.note}</dd></>}
          {st && <><dt>Status</dt><dd>{st.state === 'done' ? `Done by ${st.name ?? personLabel(st.by)} at ${fmtShort(st.et)}` : `${mine ? 'You are' : `${st.name ?? personLabel(st.by)} is`} on it (since ${fmtShort(st.et)})`}</dd></>}
        </dl>
        {t.kind === 'sign' && <><h4 className="taskh">What the sign looks like</h4><SignPicture t={t} /></>}
        {t.at && <><h4 className="taskh">{tear && !t.only ? 'Where it is now' : 'Where it goes'} (the pink dot)</h4><TaskMap at={t.at} /></>}
        <div className="row taskbtns">
          {st?.state !== 'done' && !mine && <button className="btn" onClick={() => act(t, 'on', `You’re on it: ${t.title}`)}>{st?.state === 'on' ? 'Take it over' : 'I’m on it'}</button>}
          {st?.state !== 'done' && <button className="btn primary" onClick={() => { act(t, 'done', `Done: ${t.title}. Thank you!`); setSel(null); }}>Done ✓</button>}
          {st && <button className="link" onClick={() => act(t, 'open', st.state === 'done' ? 'Marked not done' : 'Let go: someone else can take it')}>{st.state === 'done' ? 'Not done after all' : 'Let it go'}</button>}
        </div>
      </Sheet>); })()}
  </section>);
}
