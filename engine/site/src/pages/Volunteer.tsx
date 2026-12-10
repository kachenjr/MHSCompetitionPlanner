// Recruiting page: every job, what it is, its shifts, and a Sign up button that goes to the live SignUpGenius page.
// Public but not linked from the home page; share #/volunteer. The internal site uses it as its home page with jobHref set,
// so each job also links to its day-of job page.
import type { ReactNode } from 'react';
import { PageHead } from '../components/Brand';
import { VolParking } from '../components/VolParking';
import { fmtT } from '../lib/site';
import { NOTICE, VOL, type Role } from '../lib/volunteers';
import { EVENT } from '../lib/event';
import { PARKING_POST, SIGNUP, SUG, SignUpLink, sugOf, type SugRole } from '../components/SignUp';
const spots = (n: number) => `${n} spot${n === 1 ? '' : 's'}`;
/** pooled: a parking post, which shares the one "Parking" item on SignUpGenius, so its count isn't this post's alone */
function OpenShifts({ st, pooled }: { st: SugRole; pooled?: boolean }) {
  const open = st.slots.filter(x => x[1] > 0);
  if (!open.length) return <p className="muted vshifts">All shifts are filled. Thank you!</p>;
  return (<p className="vshifts"><b>{pooled ? 'Parking shifts still open:' : 'Still open:'}</b> {open.map(([t, n, , band], i) => <span key={i} className="chip shift">{band ? `${band}, ` : ''}{t.replace(/:00 /g, ' ')}{pooled ? '' : ` · ${spots(n)}`}</span>)}</p>);
}
const WALKUP = new Set(['setup-crew']);   // jobs that aren't on SignUpGenius: just show up
const PARKING_NOTE = 'Every parking post signs up under the Parking items: pick a shift and put the post you’d like in the comment (for example “Gate A truck attendant”). The parking lead confirms posts.';

const shiftText = (r: Role) => {
  if (r.id === 'band-guide') { const s = r.shifts; return `One band each, about 1½ hours: shifts from ${fmtT(s[0][0])} to ${fmtT(s[s.length - 1][1])}`; }
  return r.shifts.map(([a, b, n]) => `${fmtT(a)}–${fmtT(b)}${n ? ` (${n})` : ''}`).join(' · ');
};

type JobHref = (r: Role) => string | null;
function RoleCard({ r, jobHref }: { r: Role; jobHref?: JobHref }) {
  const job = jobHref?.(r); const st = sugOf(r); const pooled = PARKING_POST(r);
  const full = r.full || (st ? st.open === 0 : false); const needed = !!st && st.open > 0;
  return (<div className={'card vrole' + (needed ? ' needed' : '')} id={r.id}>
    <div className="vhead"><h3>{r.title}</h3>{full ? <span className="chip">Filled</span> : needed && <span className="chip open">{r.id === 'bakers' ? 'Bakers wanted' : pooled ? 'Help wanted' : `${spots(st!.open)} open`}</span>}<small>{r.count}</small></div>
    <p>{r.pitch}</p>
    {NOTICE[r.id] && <p className="jobnotice"><b>{NOTICE[r.id]}</b></p>}
    {st && !r.full ? <OpenShifts st={st} pooled={pooled} /> : r.shifts.length > 0 && <p className="muted vshifts">{shiftText(r)}</p>}
    {st?.friend && !full && <p className="muted">We need one person per slot; the second spot is for bringing a friend.</p>}
    {r.id === 'parking' && needed && <p><b>Can you do two shifts?</b> Parking needs the most hands of any job. Sign up for back-to-back shifts if you can.</p>}
    {r.id === 'parking' ? <p className="muted">{PARKING_NOTE}</p> : null}
    {!WALKUP.has(r.id) && <SignUpLink r={r} />}
    {job && <p className="vbtns"><a className="btn" href={job}>Click here for full details!</a></p>}
  </div>);
}

/** first name of the contact whose label starts with this (volunteer_roles.py CONTACTS) */
const ASK = (label: string) => VOL.contacts.find(([k]) => k.startsWith(label))?.[1].split(',')[0];

export default function Volunteer({ jobHref, top }: { jobHref?: JobHref; top?: ReactNode } = {}) {
  const posts = VOL.roles.filter(r => r.group === 'parking' && r.recruit && r.id !== 'parking');
  return (<section className="volunteer">
    <PageHead eyebrow={EVENT.date} title={`Volunteer at the ${EVENT.short}`}>
      <p>{EVENT.bands && `${EVENT.bands}, and a full house in the stands. `}It takes a lot of hands, and every job below is thought out ahead of time:
        on the day you get a page for your job that shows where to be and what is happening right now.{SIGNUP ? ' Pick a job, then tap Sign up.' : ''}</p>
      {SIGNUP ? <><p><a className="btn primary big signupbig" href={SIGNUP} target="_blank" rel="noopener">Click here to sign up</a></p>
        <p className="muted">Opens our SignUpGenius page with every job and open shift. Open spots below are as of {SUG.asOf}; the sign-up page is always current.</p></>
        : <p className="muted">Sign-up opens soon. Look over the jobs below in the meantime.</p>}
      {top}
    </PageHead>
    {SIGNUP && <div className="card"><h2>Most needed</h2><p className="chips">{SUG.mostNeeded.map(id => { const r = VOL.roles.find(x => x.id === id); const n = SUG.roles[id]?.open ?? 0;
      return r ? <a key={id} className="chip link" href={`#/volunteer`} onClick={e => { e.preventDefault(); document.getElementById(id)?.scrollIntoView({ behavior: 'smooth' }); }}>{r.title} · {n} open</a> : null; })}</p>
      {SUG.roles.parking?.open > 0 && <p><b>Parking needs the most help:</b> if you can, sign up for two parking shifts.</p>}
</div>}
    <VolParking />
    {VOL.groups.map(g => { const rs = VOL.roles.filter(r => r.group === g.id && r.recruit && r.id !== 'bakers' && (g.id !== 'parking' || r.id === 'parking' || r.id === 'crossing'));
      if (!rs.length) return null;
      return (<div key={g.id} className="vgroup">
        <h2 className="dayhead">{g.title}</h2>{g.blurb && <p className="muted">{g.blurb}</p>}
        {rs.map(r => <RoleCard key={r.id} r={r} jobHref={jobHref} />)}
        {g.id === 'parking' && <details className="card"><summary>The parking posts</summary>
          <p className="muted">{PARKING_NOTE}</p>
          <ul className="vposts">{posts.filter(r => r.id !== 'crossing').map(r => { const j = jobHref?.(r); const st = SIGNUP ? SUG.roles[r.id] : undefined;
            return <li key={r.id}><b>{r.title}</b>{r.full || (st && st.open === 0) ? ' (filled)' : ''}: {r.pitch}{j && <> <a href={j}>Click here for full details!</a></>}</li>; })}</ul></details>}
      </div>); })}
    {SIGNUP && <div className="card cta"><h2>Ready to help?</h2><p>Pick any open shift; we’ll handle the rest on the day.</p>
      <a className="btn primary big signupbig" href={SIGNUP} target="_blank" rel="noopener">Click here to sign up</a></div>}
    {(ASK('Parking') || ASK('Everything')) && <p className="muted center">Questions? {ASK('Parking') && <>Parking: {ASK('Parking')}. </>}{ASK('Everything') && <>Everything else: {ASK('Everything')}.</>}</p>}
  </section>);
}
