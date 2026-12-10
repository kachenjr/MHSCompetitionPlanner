import { AfterAwardsMap, BusMap, DrumMajorMap, ExitMap, FieldMap, GoodToKnowMap, StandsMap, TruckMap, WarmupMap } from '../components/BandViews';
import { arrivalOf, bandBySlug, fmtT, step } from '../lib/site';
import PACKETS from '@event/app/packets.json';
import { PageHead, Sponsor } from '../components/Brand';
import { EVENT } from '../lib/event';

type Packet = { name: string; host?: boolean; lead: string; schedule: [string, string, string][]; vehicles: string[]; band: string[]; steps: Record<string, string>; info?: string[]; pdf: string; mapVehicles: string | null; mapBand: string };
const P = PACKETS as unknown as Record<string, Packet>;

/** **bold** -> <b>bold</b> (the only markup the packet text uses) */
function Rich({ text }: { text?: string }) {
  if (!text) return null;
  return <>{text.split(/(\*\*[^*]+\*\*|https?:\/\/\S+)/g).map((s, i) => s.startsWith('**') && s.endsWith('**') ? <b key={i}>{s.slice(2, -2)}</b>
    : /^https?:\/\//.test(s) ? <a key={i} href={s} target="_blank" rel="noopener">{s.replace(/^https?:\/\//, '')}</a> : <span key={i}>{s}</span>)}</>;
}
/** one stop of the day: number, time, title, the packet's words for it, and its own zoomable map */
function Stop({ n, t, title, children, map }: { n: number; t?: number; title: string; children: React.ReactNode; map?: React.ReactNode }) {
  return (<div className="card stop">
    <h2><span className="stopn">{n}</span>{title}{t !== undefined && <small className="stopt">{fmtT(t)}</small>}</h2>
    <div className="stoptext">{children}</div>
    {map}
  </div>);
}

export default function School({ slugName }: { slugName: string }) {
  const b = bandBySlug(slugName); const p = b ? Object.values(P).find(x => x.name === b.name) : undefined;   // packet files use underscores, URLs use hyphens
  if (!b || !p) return <section><a href="#/schools" className="back">← Schools</a><h1>School not found</h1></section>;
  const S = p.steps; const t = (k: string) => step(b, k)?.t;
  const host = !!b.host; const arr = host ? (t('checkin') ?? b.checkin) : arrivalOf(b); const cx = b.lotpt[0], cy = b.lotpt[1];
  const sim = `sim/index.html?t=${Math.round(arr - 3)}&cx=${Math.round(cx)}&cy=${Math.round(cy)}&z=2&cars=0`;
  let n = 0;
  return (<section className="school">
    <PageHead back={{ href: '#/schools', label: 'All schools' }} eyebrow={b.host ? `Class ${b.cls} (Exhibition) · host band` : `Director packet · Class ${b.cls}`} title={b.name}>
      <p className="lead"><Rich text={p.lead} /></p>
    </PageHead>
    <div className="packetbar">
      <a className="btn primary" href={p.pdf} target="_blank" rel="noopener" download={`${b.name} - ${EVENT.name}.pdf`}>{b.host ? 'Download map (PDF)' : 'Download director packet (PDF)'}</a>
      <button className="btn" onClick={() => window.print()}>Print this page</button>
      <a className="btn" href={sim} target="_blank" rel="noopener">Watch the simulation ↗</a>
    </div>
    <Sponsor />
    <p className="printonly">{EVENT.name} · {EVENT.date} · {EVENT.venue} · director packet</p>

    <div className="card first"><h2>Schedule</h2>
      <table className="sched packet"><tbody>{p.schedule.map(([tt, what, where], i) =>
        <tr key={i} className={what === 'Perform' ? 'hi' : ''}><th>{tt}</th><td>{what}<small>{where}</small></td></tr>)}</tbody></table>
      <p className="muted">Times are planned from the event schedule; follow {host ? 'your directors' : 'parking staff'} and your band guide on the day.</p>
    </div>

    {p.info && p.info.length > 0 && <div className="card gtk"><h2>Good to know</h2><ul>{p.info.map((x, i) => <li key={i}><Rich text={x} /></li>)}</ul>
      <details><summary>Map: hospitality, restrooms, flag pole, picnic area, dumpsters</summary><GoodToKnowMap b={b} /></details></div>}

    <h2 className="dayhead">Your day, step by step</h2>
    {host ? <Stop n={++n} t={t('checkin')} title="Check in at the band room"><p><Rich text={S.checkin} /></p></Stop> : <>
    <Stop n={++n} t={t('trucks_arrive')} title="Trucks: enter and park" map={<TruckMap b={b} />}><p><Rich text={S.trucks} /></p>{S.director && <p><Rich text={S.director} /></p>}</Stop>
    <Stop n={++n} t={t('buses_drop')} title="Buses: drop off, then park" map={<BusMap b={b} />}>
      <p><Rich text={S.buses} /></p>{S.buslot && <p><Rich text={S.buslot} /></p>}<p><Rich text={S.drop} /></p>
    </Stop></>}
    {S.exhibition && <Stop n={++n} t={t('exhibition')} title="Exhibition"><p><Rich text={S.exhibition} /></p></Stop>}
    <Stop n={++n} t={t('leave_for_wu')} title={`Band to Warm-up ${b.wu}`} map={<WarmupMap b={b} />}><p><Rich text={S.wu} /></p></Stop>
    <Stop n={++n} t={t('leave_for_field')} title={host ? 'To the field: exhibition show' : 'To the field and perform'} map={<FieldMap b={b} />}><p><Rich text={S.field} /></p></Stop>
    <Stop n={++n} t={t('back_to_trucks')} title={host ? 'Off the field, back to the band room' : 'Off the field, back to the trucks'} map={<ExitMap b={b} />}><p><Rich text={S.leave} /></p></Stop>
    <Stop n={++n} t={t('to_stands')} title="Free time until awards" map={<StandsMap b={b} />}><p><Rich text={S.stands} /></p></Stop>
    {S.dmReport && <Stop n={++n} t={t('dm_report')} title="Drum majors to the flag pole" map={<DrumMajorMap b={b} />}><p><Rich text={S.dmReport} /></p></Stop>}
    {!host && <Stop n={++n} t={t('to_buses')} title="After awards: to the buses" map={<AfterAwardsMap b={b} />}>
      <p><Rich text={S.awards} /></p><p><Rich text={S.trucksLeave} /></p>
    </Stop>}

    <div className="card cta">
      <h2>See it happen</h2>
      <p>Watch the day’s simulation starting just before {host ? 'check-in' : 'your trucks and buses arrive'} ({fmtT(arr - 3)}).</p>
      <a className="btn primary" href={sim} target="_blank" rel="noopener">Open the simulation ↗</a>
    </div>
    {!host && EVENT.finals && <div className="card cta madefinals">
      <h2>Made finals?</h2>
      <p>The top ten are announced at prelims awards ({fmtT(EVENT.prelimsAwards ?? 0)}). Be sure to draw your finals number at director check-in: it sets your finals order.</p>
      <a className="btn primary big" href="#/finals">Made finals? Start here →</a>
    </div>}
  </section>);
}
