// #/hello: where the volunteer QR sign lands (one day code for everyone). "Hi, thanks for volunteering!" -> first name ->
// what kind of job (parking, band guides, check-in tables, ...) -> the job -> confirm -> the right screen. A phone already checked in
// gets "welcome back". #/hello/change: pick a different job any time, no code needed (Oct 29: two-layer picker, one code).
import { useState } from 'react';
import { PageHead } from '@site/components/Brand';
import { VOL, roleById, type Role } from '@site/lib/volunteers';
import { getSession } from '../lib/auth';
import { landAfterCheckIn, roleForJob, useVol, volChangeJob, volCheckIn } from '../lib/vol';
import { EVENT } from '@site/lib/event';

const HIDE = new Set(['parking-manager', 'competition-manager']);
const byGroup = (g: string, except: string[] = []) => (r: Role) => r.group === g && !except.includes(r.id);
const byIds = (ids: string[]) => (r: Role) => ids.includes(r.id);
/** The top layer of the picker. A type with one job goes straight to that job. */
export const TYPES: { id: string; title: string; note: string; has: (r: Role) => boolean }[] = [
  { id: 'parking', title: 'Parking & traffic', note: 'Gates, truck lots, bus lot, crossing, shuttle', has: byGroup('parking') },
  { id: 'guides', title: 'Band guides', note: 'Walk a visiting band through its day', has: byIds(['band-guide']) },
  { id: 'checkin', title: 'Check-in tables', note: 'Director check-in (Lots A/B, Lot C) and volunteer check-in', has: byIds(['director-checkin-ab', 'director-checkin-c', 'volunteer-checkin']) },
  { id: 'setup', title: 'Setup & teardown', note: 'Signs, cones and tables out, and back in', has: byIds(['setup-crew']) },
  { id: 'field', title: 'On the field', note: 'Field manager, field monitors, water table', has: byGroup('field', ['band-guide']) },
  { id: 'hosp', title: 'Hospitality & building', note: 'Hospitality room and hall monitor', has: byIds(['hospitality-lead', 'hospitality', 'hall-monitor']) },
  { id: 'stands', title: 'Stands & food', note: 'Admissions, concessions, bake sale, popcorn, 50/50', has: byGroup('stands') },
  { id: 'press', title: 'Press box', note: 'Announcer, scores, judges', has: byGroup('press') },
  { id: 'money', title: 'Money', note: 'Accountants', has: byGroup('money') },
];
// Day-of jobs none of the types above cover (an event with its own groups, e.g. an indoor show) get a type per group, from volunteers.json.
const FIXED = TYPES.slice();
for (const g of VOL.groups) {
  const left = VOL.roles.filter(r => r.group === g.id && r.dayof && !HIDE.has(r.id) && !FIXED.some(t => t.has(r)));
  if (left.length) TYPES.push({ id: `g-${g.id}`, title: g.title, note: left.map(r => r.title).join(', '), has: r => left.includes(r) });
}
const jobsOf = (typeId: string) => { const t = TYPES.find(x => x.id === typeId); return t ? VOL.roles.filter(r => !HIDE.has(r.id) && t.has(r)) : []; };
const typeOf = (job: string) => TYPES.find(t => jobsOf(t.id).some(r => r.id === job))?.id ?? '';
const SCREEN = { staff: 'Open the parking app', guide: 'Open the band guide screen', crew: 'Open my job page' } as const;

export default function Hello({ change }: { change?: boolean }) {
  const v = useVol(); const s = getSession();
  const [name, setName] = useState(v?.name ?? s?.display ?? ''); const [step, setStep] = useState<'name' | 'type' | 'job' | 'confirm'>(change && v ? 'type' : 'name');
  const [type, setType] = useState<string>(v ? typeOf(v.job) : ''); const [job, setJob] = useState<string>(v?.job ?? '');
  const [busy, setBusy] = useState(false); const [err, setErr] = useState('');
  const r = roleById(job);
  if (!s) return (<section className="card narrow"><h1>Volunteer check-in</h1><p>Scan the QR code on the volunteer sign (at the volunteer check-in table) to check in.</p>
    <p><a className="btn" href="#/crew">See the volunteer jobs</a></p></section>);
  if (v && !v.out && !change) {
    const vr = roleById(v.job);
    return (<section className="hello"><PageHead eyebrow={EVENT.dateLong} title={`Welcome back, ${v.name}!`}>
      <p>You’re checked in{vr ? <> as <b>{vr.title}</b></> : null}.</p></PageHead>
      <div className="card narrow stack"><button className="btn primary big" onClick={async () => { location.hash = await landAfterCheckIn(v.job); }}>{SCREEN[roleForJob(v.job) as keyof typeof SCREEN]}</button>
        <a className="btn" href={`#/crew/${v.job}`}>My job page</a>
        <a className="btn" href="#/hello/change">Pick a different job</a></div></section>);
  }
  const pickType = (id: string) => { const js = jobsOf(id); setType(id); if (js.length === 1) { setJob(js[0].id); setStep('confirm'); } else setStep('job'); };
  const go = async () => {
    setBusy(true); setErr('');
    try { if (change && v && !v.out) await volChangeJob(job); else await volCheckIn(name.trim(), job); location.hash = await landAfterCheckIn(job); }
    catch (e) { setErr(String((e as Error).message || e)); }
    setBusy(false);
  };
  const back = (to: typeof step) => <button className="link" onClick={() => setStep(to)}>‹ Back</button>;
  return (<section className="hello">
    <PageHead eyebrow={EVENT.dateLong} title={change ? 'Pick a different job' : 'Hi, thanks for volunteering!'} />
    {step === 'name' && <form className="card narrow stack" onSubmit={e => { e.preventDefault(); if (name.trim().length >= 2) setStep('type'); }}>
      <label><b>What’s your first name?</b><input autoFocus value={name} onChange={e => setName(e.target.value)} placeholder="First name" autoComplete="given-name" autoCapitalize="words" maxLength={30} /></label>
      <button className="btn primary big" type="submit" disabled={name.trim().length < 2}>Next</button></form>}
    {step === 'type' && <div className="card">
      <h2>{change ? 'What kind of job are you working now?' : `Great, ${name.trim()}! What kind of job did you sign up for?`}</h2>
      <div className="jobpick">{TYPES.filter(t => jobsOf(t.id).length).map(t =>
        <button key={t.id} className={type === t.id ? 'on' : ''} onClick={() => pickType(t.id)}><b>{t.title}</b><small>{t.note}</small></button>)}</div>
      {!change && back('name')}{change && v && <a className="link" href="#/hello">‹ Back</a>}
    </div>}
    {step === 'job' && <div className="card">
      <h2>{TYPES.find(t => t.id === type)?.title}: which job?</h2>
      <div className="jobpick">{jobsOf(type).map(x =>
        <button key={x.id} className={job === x.id ? 'on' : ''} onClick={() => { setJob(x.id); setStep('confirm'); }}>
          <b>{x.title}</b>{x.id === 'parking' && <small>Don’t know your post yet? Pick this; the parking lead will give you one.</small>}</button>)}</div>
      {back('type')}
    </div>}
    {step === 'confirm' && r && <div className="card narrow stack">
      <h2>{change ? `Switch to ${r.title}?` : `${name.trim()}, working ${r.title}. Is that right?`}</h2>
      <button className="btn primary big" disabled={busy} onClick={go}>{busy ? 'Saving…' : 'Yes, go!'}</button>
      <button className="btn" onClick={() => setStep(jobsOf(type).length > 1 ? 'job' : 'type')}>No, change the job</button>
      {!change && <button className="link" onClick={() => setStep('name')}>Fix my name</button>}
      {err && <p className="err">{err}</p>}
    </div>}
  </section>);
}
