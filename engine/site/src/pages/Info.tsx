import { Area, Route, SiteMap } from '../components/SiteMap';
import { EVENT } from '../lib/event';
import { BaseLayers, Monitor, NamedPath } from '../components/Layers';
import { BANDS, EXHIBITIONS, SITE, fmtT, type Pt } from '../lib/site';
import { PageHead, Sponsor } from '../components/Brand';
import { useLotNow } from '../lib/publicLot';

export default function Info() {
  const S = SITE.spectators;
  const spec = SITE.bays.filter(b => b.style === 'spec' && !/handicap/.test(b.name) && !b.t1);
  const hc = SITE.bays.filter(b => /handicap/.test(b.name) && !/reserve/.test(b.name));
  const byTime = [...BANDS].sort((a, b) => a.perform - b.perform);
  return (<section className="info">
    <PageHead back={{ href: '#/', label: 'Home' }} eyebrow={EVENT.date} title="General information" />
    <Sponsor />
    <div className="card">
      <h2>Performance schedule</h2>
      <p><b>One ticket gets you in all day</b>, from the first band through finals awards. Prelims: all 26 bands; finals: the top ten, under the lights.</p>
      <table className="sched"><tbody>{[...byTime.map(b => ({ t: b.perform, k: b.name, el: <>{b.name} <small>· Class {b.cls}{b.host ? ' (Exhibition)' : ''}</small></> })),
        ...EVENT.scheduleRows.map(r => ({ t: r.t, k: r.label, el: r.bold ? <b>{r.label}</b> : <span className="muted">{r.label}</span> })),
        ...EXHIBITIONS.map(x => ({ t: x.t, k: x.name, el: <>Exhibition: {x.name}</> }))]
        .sort((x, y) => x.t - y.t).map(r => <tr key={r.k}><th>{fmtT(r.t)}</th><td>{r.el}</td></tr>)}</tbody></table>
    </div>
    <ParkingNow />
    <div className="card">
      <h2>Spectator parking</h2>
      <ul>
        <li><b>Enter at Gate B</b> (the main entrance on Belvo Rd) and follow the drive into the spectator lot. Gate A is for band trucks and buses only.</li>
        <li><b>Handicap parking</b> is at the south end of the spectator lot, closest to the stadium (Lanes 8 and 10).</li>
        <li>When the lot is full, staff will direct you to overflow parking near the bus lot (weather permitting) or to street parking.</li>
        <li>Please drive slowly and stop for students: bands cross the main drive at the crossing monitor all day.</li>
      </ul>
      <SiteMap height={420} focus={[40, -260, 620, 400]}>
        <BaseLayers gates field />
        {spec.map((b, i) => <Area key={i} pts={b.pts as Pt[]} fill="#4a90ff33" stroke="#9cc2ff" dash />)}
        {hc.map((b, i) => <Area key={'h' + i} pts={b.pts as Pt[]} fill="#33d6ff55" stroke="#33d6ff" />)}
        <NamedPath name="All Day Entrance to Parking" color="#4cc9f0" label="Spectator entrance" />
        <Monitor />
      </SiteMap>
      <p className="muted">Blue = spectator parking, light blue = handicap.</p>
    </div>
    <Menu />
    <div className="card">
      <h2>Tickets and the stadium</h2>
      <ul>
        <li><b>Holland Field</b> at Miamisburg High School, <b>1860 Belvo Rd, Miamisburg, OH 45342</b>. Parking is free.</li>
        <li><b>Tickets</b>: one ticket gets you in all day. $15 general admission, $10 seniors, $5 children up to 12, free under 5. No refunds. Ticket sales are on the north side of the stadium, just outside the spectator entrance.</li>
        <li><b>Programs</b> are by QR code around the stadium.</li>
        <li><b>Concessions</b> are on the home side, run by the Miamisburg Band and Guard Boosters. <a href="#/info" onClick={e => { e.preventDefault(); document.getElementById('menu')?.scrollIntoView({ behavior: 'smooth' }); }}>See the menu</a>.</li>
        <li>Every seat at Holland Field is a seat-back chair. As a courtesy to the bands, ushers hold people at the entrances while a band is performing.</li>
        <li>Spectator schedule: <a href={EVENT.schedule} target="_blank" rel="noopener">CompetitionSuite</a>.</li>
      </ul>
    </div>
  </section>);
}

/** Live Lot B status from the parking crew. Hidden until someone has posted a status in the last few hours. */
function ParkingNow() {
  const v = useLotNow(); if (!v) return null;
  const lanes = v.lanes.filter(l => l.id !== 'HC'); const hc = v.lanes.find(l => l.id === 'HC');
  const by = (st: string) => lanes.filter(l => l.status === st).map(l => l.label.replace('Lane ', ''));
  const open = by('open'), filling = by('filling'), full = by('full');
  const mins = Math.max(0, Math.round((Date.now() - v.at) / 60000));
  const list = (xs: string[]) => `lane${xs.length > 1 ? 's' : ''} ${xs.join(', ').replace(/, ([^,]*)$/, ' and $1')}`;
  const HC = { open: 'has space', filling: 'is filling up', full: 'is full' } as const;
  return (<div className={'card lotnow ' + (v.full ? 'full' : '')} aria-live="polite">
    <h2>Parking right now</h2>
    {v.full ? <p className="big"><b>The spectator lot is full.</b> Please park on the street; staff at the entrance will point you to the nearest spots.</p>
      : <>{open.length > 0 && <p className="big"><span className="chip open">Space</span> {list(open)}</p>}
        {filling.length > 0 && <p><span className="chip filling">Filling up</span> {list(filling)}</p>}
        {full.length > 0 && <p><span className="chip fullc">Full</span> {list(full)}</p>}
        {!lanes.length && <p>The spectator lot has space. Follow the parking staff.</p>}</>}
    {hc && <p>Handicap parking (south end of the spectator lot, Lanes 8 and 10) {HC[hc.status]}.</p>}
    <p className="muted">Updated by the parking crew {mins < 1 ? 'just now' : `${mins} min ago`}. Follow staff directions at the gate.</p>
  </div>);
}

// Miamisburg Band concession menu (from the boosters' printed menu, Oct 2026). Updated Oct 22 (granola bars $1, fruit/veggie cup $2.50); Nov 4 for AA: no ice cream bars, Jet’s Pizza instead of Pappa’s (same price), no chives on the Deluxe.
const MENU: { title: string; items: [string, string, string?][] }[] = [
  { title: 'Hot food', items: [
    ['Hamburger / Cheeseburger', '$5', 'fresh off the grill'], ['All-beef hot dog', '$3', 'fresh off the grill'], ['Beyond veggie burger', '$5'],
    ['Marching Taco', '$5', 'taco meat or black beans (veg), Fritos, cheese, salsa and sour cream'],
    ['Baked potato', '$2', 'plain; load it up for $3 more (below)'], ['Jet’s Pizza, cheese or pepperoni', '$3'],
    ['Nachos & cheese', '$3'], ['Soft pretzel', '$2.50'], ['Soft pretzel with cheese', '$3']] },
  { title: 'Baked potato add-ons', items: [
    ['Deluxe', '$3', 'shredded cheese, sour cream, bacon bits'], ['Chili style', '$3', 'chili or black beans, shredded cheese']] },
  { title: 'Drinks', items: [['Pepsi products', '$3'], ['Gatorade', '$3'], ['Water', '$2'], ['Coffee', '$1.50'], ['Hot chocolate', '$2.50']] },
  { title: 'Snacks', items: [['Aaron’s Popcorn', '$7 small · $10 large'], ['Candy bars', '$2'], ['Chips', '$1.50'], ['Granola bars', '$1'],
    ['Whole pickle', '$1'], ['Fruit / veggie cup', '$2.50']] },
];

function Menu() {
  return (<div className="card menu" id="menu">
    <h2>Concessions</h2>
    <p className="menusplash"><b>Hot off the grill:</b> fresh hamburgers, cheeseburgers and all-beef hot dogs, plus hot baked potatoes
      loaded deluxe or chili style, the Marching Taco, pizza, warm pretzels and hot chocolate for when the sun goes down.</p>
    <p className="muted">On the home side, run by the Miamisburg Band and Guard Boosters. Every purchase supports our students.</p>
    <div className="menugrid">{MENU.map(g => <div key={g.title} className="menugroup"><h3>{g.title}</h3>
      <ul>{g.items.map(([n, p, d]) => <li key={n}><span className="mi"><b>{n}</b>{d && <small>{d}</small>}</span>{p && <span className="mp">{p}</span>}</li>)}</ul></div>)}</div>
    <p className="muted">Thank you for supporting our kids! <a href="./menu/concession-menu.jpg" target="_blank" rel="noopener">View the printed menu</a>.</p>
  </div>);
}
