// "Got the time? Sign up!" (Jarrett, Nov 6): one SignUpGenius link per job, on the volunteer page and on every crew job page. Our job names
// don't match SignUpGenius's item names, so the link says which item to look for, and scrolls there with a text fragment when it can.
// Open spots come from pkg/sug_status.py (counts only); every parking post signs up under the Parking items. © 2026 Short Guy Studios.
import sugRaw from '@event/app/sug_open.json';
import { EVENT } from '../lib/event';
import type { Role } from '../lib/volunteers';

export interface SugRole { sug: string; sugAll?: string[]; open: number; cap: number; slots: [string, number, number, string][]; friend?: boolean }
export const SUG = sugRaw as unknown as { asOf: string; roles: Record<string, SugRole>; mostNeeded: string[] };
export const SIGNUP = EVENT.signup;   // null until the event's SignUpGenius exists: no Sign up buttons, no open-spot counts
/** a parking post (Gate A, the crossing, ...): signs up under the shared Parking items, so its count isn't this post's alone */
export const PARKING_POST = (r: Role) => r.group === 'parking' && !['parking', 'parking-lead', 'parking-manager', 'shuttle'].includes(r.id);
export const sugOf = (r: Role): SugRole | undefined => !SIGNUP ? undefined : SUG.roles[r.id] ?? (PARKING_POST(r) || r.id === 'shuttle' ? SUG.roles.parking : undefined);
const titles = (st: SugRole) => st.sugAll ?? [st.sug];
const names = (st: SugRole) => titles(st).map(s => `“${s}”`).join(' or ');
// Scroll to the item (Jarrett, Nov 6: Chrome's "Copy link to highlight" gives ...#/:~:text=Admissions%20Booth%3A%20Prelims). A text fragment
// jumps to the first match on the page, so a name that's also the start of another item's name ("Concessions" vs "Concessions
// Managers") gets no fragment: the plain link and the "look for" line still work. '-' and '&' must be escaped inside a fragment.
const ALL = [...new Set(Object.values(SUG.roles).flatMap(titles))];
const frag = (t: string) => encodeURIComponent(t).replace(/-/g, '%2D');
const clash = (t: string) => ALL.some(o => o !== t && new RegExp(`(^|\\W)${t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(\\W|$)`, 'i').test(o));
/** the sign-up link, scrolled to this job's item(s) when the name is unique on the page */
export const signupHref = (st: SugRole) => { const ts = titles(st).filter(t => !clash(t)); return !SIGNUP || !ts.length ? SIGNUP : `${SIGNUP}:~:text=${ts.map(frag).join('&text=')}`; };

/** the button plus which SignUpGenius item to pick; nothing for a job that isn't on SignUpGenius or is full */
export function SignUpLink({ r, big }: { r: Role; big?: boolean }) {
  const st = sugOf(r); if (!SIGNUP || !st || st.open === 0 || r.full) return null;
  const post = PARKING_POST(r) || r.id === 'shuttle';
  return (<div className="signup">
    <a className={'btn primary' + (big ? ' big' : '')} href={signupHref(st) ?? SIGNUP} target="_blank" rel="noopener">Got the time? Sign up!</a>
    <p className="muted">{post ? <>On SignUpGenius every parking post signs up under <b>{names(st)}</b>: pick a shift and put “{r.title}” in the comment.</>
      : <>On SignUpGenius this job is listed as <b>{names(st)}</b>.</>} {signupHref(st) !== SIGNUP ? 'The button should take you right to it; if it doesn’t, scroll down to that name.' : 'Scroll down to that name.'}</p>
  </div>);
}
