// General information: the performance schedule (from the plan and event.json), live spectator parking, then the event's own cards
// (events/<id>/app/content.tsx: parking, tickets, concessions). © 2026 Short Guy Studios.
import { EVENT } from '../lib/event';
import { BANDS, EXHIBITIONS, fmtT } from '../lib/site';
import { PageHead, Sponsor } from '../components/Brand';
import { useLotNow } from '../lib/publicLot';
import { EventInfo, HANDICAP_WHERE, SCHEDULE_INTRO } from '@event/app/content';

export default function Info() {
  const byTime = [...BANDS].sort((a, b) => a.perform - b.perform);
  return (<section className="info">
    <PageHead back={{ href: '#/', label: 'Home' }} eyebrow={EVENT.date} title="General information" />
    <Sponsor />
    <div className="card">
      <h2>Performance schedule</h2>
      {SCHEDULE_INTRO && <p>{SCHEDULE_INTRO}</p>}
      <table className="sched"><tbody>{[...byTime.map(b => ({ t: b.perform, k: b.name, el: <>{b.name} <small>· Class {b.cls}{b.host ? ' (Exhibition)' : ''}</small></> })),
        ...EVENT.scheduleRows.map(r => ({ t: r.t, k: r.label, el: r.bold ? <b>{r.label}</b> : <span className="muted">{r.label}</span> })),
        ...EXHIBITIONS.map(x => ({ t: x.t, k: x.name, el: <>Exhibition: {x.name}</> }))]
        .sort((x, y) => x.t - y.t).map(r => <tr key={r.k}><th>{fmtT(r.t)}</th><td>{r.el}</td></tr>)}</tbody></table>
    </div>
    <ParkingNow />
    <EventInfo />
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
    {hc && <p>Handicap parking{HANDICAP_WHERE ? ` (${HANDICAP_WHERE})` : ''} {HC[hc.status]}.</p>}
    <p className="muted">Updated by the parking crew {mins < 1 ? 'just now' : `${mins} min ago`}. Follow staff directions at the gate.</p>
  </div>);
}

