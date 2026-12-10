import type { ReactNode } from 'react';
import { EVENT } from '../lib/event';
import { FlagIcon, ShowArt, Sponsor, StarIcon, Wave } from '../components/Brand';

// children: the internal site adds its "Signed in as" line here.
export default function Home({ children }: { children?: ReactNode }) {
  return (<section className="home">
    <div className="hero stage">
      <h1 className="sr-only">{EVENT.name} {EVENT.year}</h1>
      <ShowArt />
      <p className="when"><span>{EVENT.date}</span><span>{EVENT.venue}</span></p>
      <Wave className="herowave" />
    </div>
    <p className="lead center">Welcome! Are you with a visiting school, or looking for general information?</p>
    <div className="choices">
      <a className="choice" href="#/schools"><span className="ico"><FlagIcon /></span><b>I’m with a visiting school</b><span>{EVENT.home.schools}</span></a>
      <a className="choice" href="#/info"><span className="ico"><StarIcon /></span><b>General information</b><span>{EVENT.home.info}</span></a>
    </div>
    <Sponsor />
    {children}
  </section>);
}
