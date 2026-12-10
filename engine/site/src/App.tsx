import { useEffect, useState, type ReactNode } from 'react';
import { EVENT } from './lib/event';
import { isRehearsal, useNow } from './lib/clock';
import { fmtT, SITE } from './lib/site';
import Home from './pages/Home';
import Schools from './pages/Schools';
import School from './pages/School';
import Info from './pages/Info';
import Volunteer from './pages/Volunteer';
import Finals from './pages/Finals';
import { INTERNAL_URL } from './lib/edition';
import { M_LOGO, SiteFooter } from './components/Brand';

// Staff, guide, control, sign-in and volunteer job pages live in the internal app (internal/ folder).
const INTERNAL_ROUTES = ['signin', 'staff', 'guide', 'control', 'crew'];
function Moved() {
  return (<section className="card narrow"><h1>Staff and volunteer pages moved</h1>
    <p>They are on the internal site now.</p><p><a className="btn primary" href={INTERNAL_URL + location.hash}>Open the internal site</a></p></section>);
}

export function useHash() {
  const [h, setH] = useState(location.hash || '#/');
  useEffect(() => { const f = () => { setH(location.hash || '#/'); window.scrollTo(0, 0); }; addEventListener('hashchange', f); return () => removeEventListener('hashchange', f); }, []);
  return h;
}

/** Public pages for a route, or null when the route is not a public page */
export function publicPage(route: string, parts: string[]) {
  if (route === '') return <Home />;
  if (route === 'schools') return <Schools />;
  if (route === 'school') return <School slugName={decodeURIComponent(parts[1] || '')} />;
  if (route === 'info') return <Info />;
  if (route === 'volunteer') return <Volunteer />;
  if (route === 'finals' && EVENT.finals) return <Finals />;   // "Made finals?" (one page for every school; events with finals)
  return null;
}

export function Brandbar({ children }: { children?: ReactNode }) {
  return (<header className="top">
    <a href="#/" className="brand" aria-label={SITE.title}><img className="logo" src={M_LOGO} width={36} height={36} alt="" /><span className="bt"><b>{EVENT.brandTop}</b><i>{EVENT.brandSub}</i><small>{EVENT.dateShort} · {EVENT.venue}</small></span></a>
    <div className="topr">{children}</div>
  </header>);
}

export function ClockBadge() {
  const t = useNow(15000); const r = isRehearsal();
  if (!r && (t < -180 || t > 780)) return null;
  return <span className={'clock' + (r ? ' rehearsal' : '')} title={r ? 'Rehearsal clock (?clock=off to stop)' : 'Show-day time'}>{r ? 'Rehearsal ' : ''}{fmtT(t)}</span>;
}

export default function App() {
  const hash = useHash();
  const parts = hash.replace(/^#\/?/, '').split('/');
  const route = parts[0] || '';
  const page = INTERNAL_ROUTES.includes(route) ? <Moved /> : publicPage(route, parts) ?? <Home />;
  return (<>
    <Brandbar><ClockBadge /></Brandbar>
    <main>{page}</main>
    <SiteFooter />
  </>);
}
