// Day-of volunteer pages (#/crew, #/crew/<role>): what is happening at your post right now and next, your shifts, where to be,
// your job, and who to call. Opened from a shared link (?crew=CODE); no staff sign-in needed.
import { useState } from 'react';
import { EVENT } from '@site/lib/event';
import { PageHead } from '@site/components/Brand';
import { Area, Dot, SiteMap } from '@site/components/SiteMap';
import { BaseLayers } from '@site/components/Layers';
import { useNow, isRehearsal } from '@site/lib/clock';
import { VOL_PARKING, bbox, centerOf, fmtT, type Pt } from '@site/lib/site';
import { NOTICE, VOL, roleById, type Role } from '@site/lib/volunteers';
import { crewOk, tryCrewCode } from '../lib/crew';
import { crewWord } from '../lib/vol';
import { VolBar } from '../components/VolBar';
import { VolSign } from '../components/VolSign';
import { SignUpLink } from '@site/components/SignUp';
import { DAYS, TASK_KINDS, dayOf, tasksFor } from '../data/setupTasks';
import shiftNames from '../data/shift_names.json';

// Who signed up for each shift (Jarrett, Nov 4): first names only, from the SignUpGenius export (pkg/sug_status.py). Anyone with the
// link can read them. [start, end, band (guides), first names, spots still open]
type ShiftRow = [number | null, number | null, string, string[], number];
const WHO = (shiftNames as unknown as { asOf: string; roles: Record<string, ShiftRow[]> });
function ShiftList({ rows, now }: { rows: ShiftRow[]; now: number }) {
  return (<ul className="shiftnames">{rows.map(([a, b, band, names, open], i) => <li key={i}>
    <span className={'chip shift' + (a != null && b != null && now >= a && now <= b ? ' on' : '')}>{a == null || b == null ? 'All day' : `${fmtT(a)}–${fmtT(b)}`}</span>
    {band && <b>{band}: </b>}{names.length ? names.join(', ') : <span className="muted">nobody yet</span>}
    {open > 0 && <span className="needed">{open} open</span>}</li>)}</ul>);
}

function Gate({ onOk }: { onOk: () => void }) {
  const [v, setV] = useState(''); const [err, setErr] = useState(false);
  return (<section><PageHead eyebrow={`${EVENT.short} volunteers`} title="Volunteer pages" />
    <div className="card narrow"><p>These pages are for {EVENT.short} volunteers. Open them from the link in your volunteer message, or type the code from it.</p>
      <form className="signin" onSubmit={e => { e.preventDefault(); if (tryCrewCode(v)) onOk(); else setErr(true); }}>
        <input value={v} onChange={e => { setV(e.target.value); setErr(false); }} placeholder="Code" autoCapitalize="characters" aria-label="Volunteer code" />
        <button className="btn primary" type="submit">Open</button></form>
      {err && <p className="err">That code doesn’t match. Check the link you were sent.</p>}
      <p className="muted">Want to help? <a href="#/volunteer">See the jobs and sign up</a>.</p></div></section>);
}

/** All jobs, or (crew = a sign-up-only role like "Parking crew") just that crew's posts. */
function Landing({ crew }: { crew?: Role }) {
  return (<section className="crew">
    {crew && <VolBar />}
    {crew
      ? <PageHead back={{ href: '#/crew', label: 'All jobs' }} eyebrow={EVENT.date} title={`${crew.title}: the posts`}>
          <p>Check in at volunteer check-in first; the parking lead gives you your post when your shift starts. Tap a post to see where it is, what happens there and when.</p></PageHead>
      : <PageHead eyebrow={EVENT.date} title="Choose your job"><p>Your page shows where to be, what’s happening right now and next, and who to call. Bookmark it.</p>
          <p>Know someone who could help? <a href={VOL.sug} target="_blank" rel="noopener">Click here to sign up</a>.</p></PageHead>}
    {VOL.groups.filter(g => !crew || g.id === crew.group).map(g => { const rs = VOL.roles.filter(r => r.group === g.id && r.dayof); if (!rs.length) return null;
      return (<div key={g.id}><h2 className="dayhead">{g.title}</h2><ul className="schools">{rs.map(r =>
        <li key={r.id}><a href={`#/crew/${r.id}`}><b>{r.title}</b><span>{r.shifts.length ? (r.id === 'band-guide' ? 'One band each' : r.shifts.map(([a, b]) => `${fmtT(a)}–${fmtT(b)}`).join(' · ')) : ''}</span></a></li>)}</ul></div>); })}
  </section>);
}

/** Now and next: the role's timeline around the current (or rehearsal) time. */
function NowNext({ r, now }: { r: Role; now: number }) {
  const ev = r.events; if (!ev.length) return null;
  // before show day: no countdowns, just the first few things
  if (now < -180) return (<div className="card nownext"><h2>First up on Saturday</h2>
    <ul className="evlist">{ev.slice(0, 4).map(([t, s], i) => <li key={i}><b>{fmtT(t)}</b><span>{s}</span></li>)}</ul>
    <p className="muted">On Saturday this card shows what’s happening at your post right now and next.</p></div>);
  const cur = ev.filter(([t]) => t <= now && t > now - 4); const next = ev.filter(([t]) => t > now).slice(0, 4);
  const onShift = r.shifts.some(([a, b]) => now >= a && now <= b);
  return (<div className="card nownext"><h2>Right now <small className="stopt">{fmtT(now)}{isRehearsal() ? ' (rehearsal clock)' : ''}</small></h2>
    {r.shifts.length > 0 && r.id !== 'band-guide' && <p className="muted">{onShift ? 'You’re on shift.' : 'Not on shift right now.'}</p>}
    {cur.length > 0 ? <ul className="evlist now">{cur.map(([t, s], i) => <li key={i}><b>{fmtT(t)}</b><span>{s}</span></li>)}</ul> : <p className="muted">Nothing scheduled this minute.</p>}
    {next.length > 0 && <><h3>Next</h3><ul className="evlist">{next.map(([t, s], i) => <li key={i}><b>{fmtT(t)}</b><span>{s}</span><em>in {Math.max(1, Math.round(t - now))} min</em></li>)}</ul></>}
    {next.length === 0 && now > ev[ev.length - 1][0] && <p className="muted">That’s everything on the schedule for your post. Thank you!</p>}
  </div>);
}

function WhereMap({ r }: { r: Role }) {
  if (!r.where.length) return null;
  const all = r.where.map(w => w.pts as Pt[]);
  const small = all.every(p => p.length <= 3) && all.length <= 2;   // one or two pins: zoom out enough to see the surroundings
  return (<SiteMap focus={bbox(all, small ? 260 : 80)} height={340}>
    <BaseLayers only={[]} gates />
    {r.where.map((w, i) => w.pts.length > 3
      ? <Area key={i} pts={w.pts as Pt[]} fill="#19b6c133" stroke="#2cc4cf" label={w.name} />
      : <Dot key={i} at={centerOf(w.pts as Pt[])} color="#f078c8" r={7} label={w.name} />)}
  </SiteMap>);
}

/** A small simulation zoomed on this post, starting just before the next thing happens here (or the start of the day's action). */
function PostSim({ r, now }: { r: Role; now: number }) {
  if (!r.watch || !r.where.length) return null;   // indoor / stand jobs: the Where map is enough
  const pts = r.where.flatMap(w => w.pts as Pt[]); const [x0, y0, x1, y1] = bbox([pts], 0);
  const span = Math.max(x1 - x0, y1 - y0); const z = span < 150 ? 3.2 : span < 500 ? 2.2 : 1.4;
  const nextEv = r.events.find(([t]) => t > now - 2) ?? r.events[0];
  const t0 = Math.max(0, Math.round((nextEv ? nextEv[0] : (r.shifts[0]?.[0] ?? 180)) - 3));
  const marks = r.where.filter(w => w.pts.length <= 3).slice(0, 3).map(w => { const c = centerOf(w.pts as Pt[]); return `${Math.round(c[0])},${Math.round(c[1])},${encodeURIComponent(w.name)}`; });
  if (!marks.length) { const c = centerOf(pts); marks.push(`${Math.round(c[0])},${Math.round(c[1])},${encodeURIComponent('You')}`); }
  const cars = r.group === 'parking' ? 1 : 0;
  const src = `sim/full.html?embed=1&cars=${cars}&t=${t0}&cx=${Math.round((x0 + x1) / 2)}&cy=${Math.round((y0 + y1) / 2)}&z=${z}&mark=${marks.join(';')}`;
  return (<div className="card"><h2>Watch your post</h2>
    <p className="muted">The day’s plan, played out at your spot (pink). It starts at {fmtT(t0)}{nextEv ? ', just before your next event' : ''}; tap Play.{cars ? ' Spectator cars are shown.' : ''}</p>
    <iframe className="postsim" src={src} title={`Simulation: ${r.title}`} loading="lazy" />
    <p><a href={src.replace('embed=1&', '')} target="_blank" rel="noopener">Open full screen ↗</a></p>
  </div>);
}

// Where each job goes after volunteer check-in (Jarrett: everyone checks in first; parking and concessions then see their lead).
const CONCESSIONS = ['concession-setup', 'concessions', 'concessions-rush', 'grill', 'bake-sale', 'bakers'];
function nextStop(r: Role): string {
  if (r.id === 'parking-lead') return 'Head to the truck lots. The parking crew checks in with you.';
  if (r.id === 'concession-managers') return 'Head to the concession stand. The concessions crew checks in with you.';
  if (r.group === 'parking') return 'Check in with the parking lead, who will send you to your post.';
  if (CONCESSIONS.includes(r.id)) return 'Check in with the concession managers at the concession stand.';
  if (r.id === 'band-guide') return 'At your shift start, meet your band at its trucks (20 minutes before its warm-up).';
  if (r.id === 'setup-crew') return 'Open the setup checklist and pick a task that isn’t taken.';
  return r.where.length ? 'Head to your job area (map below).' : 'Head to your job area.';
}
function FirstThing({ r }: { r: Role }) {
  if (r.id === 'parking-manager' || r.id === 'competition-manager') return null;
  const park = <li><b>Park at {VOL_PARKING.name}</b>, {VOL_PARKING.across} (<a href={VOL_PARKING.maps} target="_blank" rel="noopener">map</a>), not in the school lots. Walk in at Gate C and around the east side of the school (about {VOL_PARKING.minutes} minutes), or ask the Gate C attendant for a ride.</li>;
  // setup crew (Jarrett, Nov 4): Friday night is its own section (park anywhere at the high school during band practice), then Saturday morning
  if (r.id === 'setup-crew') return (<div className="card firstthing"><h2>When you get here</h2>
    <h3 className="kindhead">Friday night, 6:00 to 9:00 PM</h3>
    <ol><li><b>Park anywhere at the high school.</b> The band is at practice, so any open spot is fine.</li>
      <li>Open the setup checklist and pick a task that isn’t taken. Each task says where to get it and where it goes.</li></ol>
    <h3 className="kindhead">Saturday morning</h3>
    <ol>{park}
      <li><b>Report to volunteer check-in</b> (outside the band room) and scan the QR code there to check in. Grab a coffee and a donut, and the gear you need for your job.</li>
      <li>{nextStop(r)}</li></ol>
    <p className="muted">Not sure what to do next? Ask for Jarrett or Jason.</p>
  </div>);
  return (<div className="card firstthing"><h2>When you get here</h2>
    {r.id === 'volunteer-checkin'
      ? <ol><li><b>Park at {VOL_PARKING.name}</b>, {VOL_PARKING.across} (<a href={VOL_PARKING.maps} target="_blank" rel="noopener">map</a>), not in the school lots. Walk in at Gate C and around the east side of the school (about {VOL_PARKING.minutes} minutes), or ask the Gate C attendant for a ride.</li>
          <li>You are volunteer check-in (outside the band room): every volunteer starts with you. Set out the QR sign; coffee and donuts are there too.</li>
          <li>Point each person at the QR sign (scan, first name, pick their job; no phone? write their name and job down), hand out the gear for their job, then send parking to the parking lead, concessions to the concession managers, and everyone else to their job area.</li></ol>
      : <ol><li><b>Park at {VOL_PARKING.name}</b>, {VOL_PARKING.across} (<a href={VOL_PARKING.maps} target="_blank" rel="noopener">map</a>), not in the school lots. Walk in at Gate C and around the east side of the school (about {VOL_PARKING.minutes} minutes), or ask the Gate C attendant for a ride.</li>
          <li><b>Report to volunteer check-in</b> (outside the band room) and scan the QR code there to check in. Grab a coffee and a donut, and the gear you need for your job.</li>
          <li>{nextStop(r)}</li></ol>}
    <p className="muted">Not sure what to do next? Ask for Jarrett or Jason.</p>
  </div>);
}

function RolePage({ r }: { r: Role }) {
  const now = useNow(15000); const [all, setAll] = useState(false);
  const g = VOL.groups.find(x => x.id === r.group);
  const contacts = VOL.contacts.filter(([k]) => (r.group === 'parking' ? k.startsWith('Parking') : r.group === 'field' ? k.startsWith('On the field') : false) || k.startsWith('Everything'));
  const ev = all ? r.events : r.events.filter(([t]) => t >= now - 10);
  return (<section className="crew">
    <VolBar here={r} />
    <PageHead back={{ href: '#/crew', label: 'All jobs' }} eyebrow={g?.title} title={r.title}><p>{r.pitch}</p>{NOTICE[r.id] && <p className="jobnotice"><b>{NOTICE[r.id]}</b></p>}</PageHead>
    {r.id === 'volunteer-checkin' && crewWord() && <details className="card"><summary><b>Show the volunteer check-in QR code</b> (for the table)</summary><VolSign word={crewWord()!} />
      <p className="noprint"><button className="btn" onClick={() => print()}>Print it</button></p></details>}
    {r.id === 'setup-crew' && <div className="card"><p><a className="btn primary big" href="#/setup">Open the setup checklist</a></p>
      <p className="muted">Saturday morning you check in at volunteer check-in first; the checklist is where you claim a task and mark it done. After awards, the same list runs in reverse: <a href="#/setup/teardown">teardown checklist</a>.</p></div>}
    <FirstThing r={r} />
    {r.id === 'setup-crew' && <SetupPreview />}
    <NowNext r={r} now={now} />
    <div className="card"><h2>Your shifts</h2>
      {WHO.roles[r.id] ? <>{r.id === 'band-guide' && <p className="muted">Meet your band at its trucks at the start time (20 minutes before warm-up).</p>}
          {r.id === 'band-guide' ? <details><summary><b>Who’s guiding which band</b></summary><ShiftList rows={WHO.roles[r.id]} now={now} /></details> : <ShiftList rows={WHO.roles[r.id]} now={now} />}
          <p className="muted small">Who’s signed up (first names), from the sign-up as of {WHO.asOf}.</p></>
        : r.id === 'band-guide' ? <p className="muted">Your shift is on the sign-up: meet your band at its trucks at the start time (20 minutes before warm-up).</p>
        : r.shifts.length === 0 ? <p>All day.</p>
        : <p>{r.shifts.map(([a, b, n], i) => <span key={i} className={'chip shift' + (now >= a && now <= b ? ' on' : '')}>{fmtT(a)}–{fmtT(b)}{n ? ` · ${n}` : ''}</span>)}</p>}
      {now < -600 && <SignUpLink r={r} />}{/* Nov 6: until event day; it says which SignUpGenius item to pick */}
    </div>
    {r.duties.length > 0 && <div className="card"><h2>Your job</h2><ul>{r.duties.map((d, i) => <li key={i}>{d}</li>)}</ul>
      {r.gear && <p className="muted"><b>Bring / you’ll get:</b> {r.gear}</p>}
      {r.app && <p className="muted"><b>App:</b> {r.app}. <a href="#/signin">Staff sign-in</a></p>}</div>}
    {r.where.length > 0 && <div className="card"><h2>Where</h2><WhereMap r={r} /></div>}
    <PostSim r={r} now={now} />
    {r.events.length > 0 && <div className="card"><h2>What happens when</h2>
      <ul className="evlist">{ev.map(([t, s], i) => <li key={i} className={t < now ? 'past' : ''}><b>{fmtT(t)}</b><span>{s}</span></li>)}</ul>
      {ev.length < r.events.length && <button className="link" onClick={() => setAll(true)}>Show earlier ({r.events.length - ev.length})</button>}</div>}
    <div className="card"><h2>Who to call</h2><ul>{contacts.map(([k, v]) => <li key={k}><b>{k}</b>: {v} (radio)</li>)}</ul>
      <p className="muted">Short-handed or need a break? Tell volunteer check-in (outside the band room).</p></div>
  </section>);
}

export default function Crew({ id }: { id?: string }) {
  const [ok, setOk] = useState(crewOk());
  if (!ok) return <Gate onOk={() => setOk(true)} />;
  const r = id ? roleById(id) : undefined;
  if (id && !r) return <section><a href="#/crew" className="back">← All jobs</a><h1>Job not found</h1></section>;
  if (r && !r.dayof) return <Landing crew={r} />;   // sign-up-only crew (Parking crew): its posts
  return r ? <RolePage r={r} /> : <Landing />;
}

/** Read-only preview of the setup / teardown list for the Setup crew job page (no sign-in needed to read it). */
function SetupPreview() {
  return (<div className="card setuppreview"><h2>What needs to be done</h2>
    <p className="muted">The whole list, so you can see it ahead of time. Most of it goes out <b>Friday 6:00 to 9:00 PM</b>, during band practice (rainy or windy: stage the tables folded where they go instead of setting them up); the rest Saturday morning. On the day, pick one in the checklist and tap “I’m on it” so nobody doubles up. Tables: 15 in the Athletics Hallway by the west-side restroom door (call Jarrett if they aren’t outside; grab a Gator or a pickup). Sign frames, cones and yard markers: the visitor admissions booth. Sign inserts: the band room, on top of the first cage (if they aren’t already out in front of the band room).</p>
    {DAYS.map(d => <div key={d.id}><h3>{d.title}</h3>{TASK_KINDS.map(g => { const ts = tasksFor('setup').filter(t => dayOf(t) === d.id && t.kind === g.id); return ts.length ? <div key={g.id}><h4 className="taskh">{g.title}</h4><ol className="previewlist">{ts.map(t =>
      <li key={t.id}><b>{t.title}</b>{t.by != null && <span className="chip shift">by {fmtT(t.by)}</span>}<br /><small>{t.qty} · {t.where}</small></li>)}</ol></div> : null; })}</div>)}
    <details><summary><b>Teardown: where everything goes back</b></summary><ul className="previewlist">{tasksFor('teardown').map(t => <li key={t.id}><b>{t.title}</b><br /><small>{t.back}</small></li>)}</ul></details>
  </div>);
}
