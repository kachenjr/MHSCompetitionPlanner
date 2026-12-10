import type { ReactNode } from 'react';
import { EVENT } from '../lib/event';
import { FlagIcon, ShowArt, Sponsor, StarIcon, Wave } from '../components/Brand';

// children: the internal site adds its "Signed in as" line here.
export default function Home({ children }: { children?: ReactNode }) {
  return (<section className="home">
    <div className="hero stage">
      <h1 className="sr-only">{EVENT.name} 2026</h1>
      <ShowArt />
      <p className="when"><span>{EVENT.date}</span><span>{EVENT.venue}</span></p>
      <Wave className="herowave" />
    </div>
    <p className="lead center">Welcome! Are you with a visiting school, or looking for general information?</p>
    <div className="choices">
      <a className="choice" href="#/schools"><span className="ico"><FlagIcon /></span><b>I’m with a visiting school</b><span>Your director packet: schedule, where your trucks and buses go, warm-up, and the route to the field.</span></a>
      <a className="choice" href="#/info"><span className="ico"><StarIcon /></span><b>General information</b><span>Performance schedule, spectator parking, handicap parking and entrances.</span></a>
    </div>
    {EVENT.sponsor && <Sponsor />}
    {children}
  </section>);
}
