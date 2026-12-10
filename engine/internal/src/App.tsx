// Internal site: every public page (shared from ../site/src) plus staff, guide, Control, sign-in and the volunteer crew pages.
import { lazy, Suspense, useEffect, useState } from 'react';
import { getSession, setSession, sessionLabel, ROLE_HOME, ROLE_LABEL, type Session } from './lib/auth';
import { MsgButton, NamePrompt } from './components/Common';
import { LiveProvider } from './lib/live';
import { Toasts } from './components/Toasts';
import { toast } from './lib/notify';
import InternalHome from './pages/InternalHome';
import { Brandbar, ClockBadge, publicPage, useHash } from '@site/App';
import { Copyright, SiteFooter } from '@site/components/Brand';
import SignIn from './pages/SignIn';
import { getVol, workJobHref } from './lib/vol';
import { nowT } from '@site/lib/clock';
import { PRACTICE_UNTIL } from './data/setupTasks';
const Staff = lazy(() => import('./pages/Staff'));
const Guide = lazy(() => import('./pages/Guide'));
const Control = lazy(() => import('./pages/Control'));
const Crew = lazy(() => import('./pages/Crew'));
const Hello = lazy(() => import('./pages/Hello'));
const Setup = lazy(() => import('./pages/Setup'));

export default function App() {
  const hash = useHash(); const [s, setS] = useState<Session | null>(getSession()); const [askName, setAskName] = useState(false);
  useEffect(() => { const f = () => setS(getSession()); f(); addEventListener('invitational-session', f); addEventListener('hashchange', f); return () => { removeEventListener('invitational-session', f); removeEventListener('hashchange', f); }; }, []);   // f(): catch a ?t= sign-in that finished before this effect ran
  useEffect(() => { const f = () => { toast('Signed out', 'The code word for your crew was changed. Sign in with the new one.', 'alert'); location.hash = '#/signin'; };
    addEventListener('invitational-code-changed', f); return () => removeEventListener('invitational-code-changed', f); }, []);
  const saveName = (display: string) => { if (!s) return; const n = { ...s, display }; setSession(n); setS(n); setAskName(false); };
  const parts = hash.replace(/^#\/?/, '').split('/');
  const route = parts[0] || '';
  const signOut = () => { setSession(null); setS(null); location.hash = '#/'; };
  const needs = (roles: Session['role'][]) => !s ? <SignIn onSignedIn={setS} /> : !roles.includes(s.role) && s.role !== 'control' ? <NoAccess s={s} /> : null;
  let page;
  if (route === '') page = <InternalHome s={s} />;
  else if (route === 'hello') page = <Hello key={parts[1] ?? ''} change={parts[1] === 'change'} />;
  else if (route === 'crew') page = <Crew id={parts[1] ? decodeURIComponent(parts[1]) : undefined} />;
  else if (route === 'signin') page = <SignIn onSignedIn={(x) => { setS(x); location.hash = x.role === 'control' ? ROLE_HOME.control : '#/hello'; }} />;
  else if (route === 'staff') page = needs(['staff']) ?? <Staff />;
  else if (route === 'guide') page = needs(['guide']) ?? <Guide />;
  else if (route === 'control') page = needs(['control']) ?? <Control />;
  // before Friday 5:00 PM the checklist is a practice run anyone can try without a code (Jarrett, Nov 4); after that it needs sign-in
  else if (route === 'setup') page = !s && nowT() >= PRACTICE_UNTIL ? <SignIn onSignedIn={setS} /> : <Setup phase={parts[1] === 'teardown' ? 'teardown' : parts[1] === 'setup' ? 'setup' : undefined} />;   // setup/teardown checklist: anyone signed in
  else page = publicPage(route, parts) ?? <InternalHome s={s} />;
  const staffArea = ['staff', 'guide', 'control'].includes(route);
  const live = !!s && ((staffArea && (s.role === 'control' || s.role === route || (route === 'staff' && s.role === 'staff'))) || route === 'setup');   // a live screen this session may open
  const body = (<>
    <Brandbar>
      <span className="clock" title="Internal site: staff and volunteers">Internal</span>
      <ClockBadge />
      {live && <MsgButton />}
      {s ? <span className="who"><button className="whoname" onClick={() => setAskName(true)} title="Change your name">{s.display ?? s.name}</button> <small>{s.display ? `${s.name} · ` : ''}{ROLE_LABEL[s.role]}</small>{s.role === 'control' ? <>{route !== 'control' && <a href="#/control">Control</a>}<a href={workJobHref()}>work a job</a></>
        : <>{staffArea ? null : <a href={ROLE_HOME[s.role]}>open</a>}<a href="#/hello/change">change job</a></>}<button className="link" onClick={signOut}>sign out</button></span>
         : <a className="who" href="#/signin">Sign in</a>}
    </Brandbar>
    {s?.preview && <div className="previewbar"><b>Preview.</b> Look around: nothing you tap is saved or seen by anyone else. On the day you’ll get the real code at volunteer check-in.</div>}
    <main className={staffArea ? 'wide' : ''}><Suspense fallback={<p className="muted center">Loading…</p>}>{page}</Suspense></main>
    {!staffArea ? <SiteFooter /> : <Copyright />}
    {s && ((staffArea && !s.display) || (route === 'setup' && !s.display && !getVol()) || askName) && <NamePrompt card={s.name} roleLabel={ROLE_LABEL[s.role]} initial={s.display ?? ''} onSave={saveName} onClose={s.display ? () => setAskName(false) : undefined} />}
    <Toasts />
  </>);
  return live ? <LiveProvider key={s!.name} s={s!}>{body}</LiveProvider> : body;   // one live connection for the header's messages and the screen
}

function NoAccess({ s }: { s: Session }) {
  return <section className="card"><h2>This screen is for another job</h2><p>You are signed in as <b>{sessionLabel(s)}</b> ({ROLE_LABEL[s.role]}).</p><p><a className="btn" href={ROLE_HOME[s.role]}>Go to my screen</a> <a className="btn" href="#/hello/change">Pick a different job</a></p></section>;
}
