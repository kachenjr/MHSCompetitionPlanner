// Internal site home = the volunteer page: recruiting (Sign up -> SignUpGenius) and, on every job, a link to its day-of job page.
// Staff sign-in stays in the top bar.
import Volunteer from '@site/pages/Volunteer';
import type { Role } from '@site/lib/volunteers';
import { ROLE_HOME, previewOpen, sessionLabel, type Session } from '../lib/auth';

const jobHref = (r: Role) => r.dayof ? `#/crew/${r.id}` : r.id === 'parking' ? '#/crew/parking' : null;

export default function InternalHome({ s }: { s: Session | null }) {
  return <Volunteer jobHref={jobHref} top={<>
    <p>Already signed up? <a className="btn" href="#/crew">Click here to find your job: where to be and what to do!</a></p>
    {!s && previewOpen() && <p className="previewnote"><b>Curious what the app looks like on the day?</b> <a className="btn" href="#/signin">Take a look</a> It’s a preview: poke around all you like, nothing is saved.</p>}
    {s && <p className="muted">Signed in as {sessionLabel(s)} · <a href={ROLE_HOME[s.role]}>open my screen</a></p>}
  </>} />;
}
