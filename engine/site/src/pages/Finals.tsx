// "Made finals?" (Jarrett, Nov 3; Nov 5: the finals number is drawn at director check-in, not on the field): one page for every school, linked from the bottom of each school page. It never says who we
// think will make finals: a school opens it after prelims awards if it is in the top ten. © 2026 Short Guy Studios.
import { EVENT } from '../lib/event';
import { fmtT } from '../lib/site';
import { PageHead, Sponsor } from '../components/Brand';
import { FINALS } from '../lib/finals';

export default function Finals() {
  const T = (label: string) => EVENT.scheduleRows.find(r => r.label.startsWith(label))?.t;
  const meeting = T('Finals directors'), first = EVENT.finalsStart, awards = EVENT.finalsAwards, prelims = EVENT.prelimsAwards ?? 0;
  return (<section className="finals">
    <PageHead back={{ href: '#/schools', label: 'All schools' }} eyebrow={`${EVENT.name} · ${EVENT.dateShort}`} title="Made finals?">
      <p className="lead"><b>Congratulations!</b> The top ten are announced at prelims awards ({fmtT(prelims)}). If your band is one of them, here is what happens next.</p>
    </PageHead>

    <div className="card first">
      <h2>1. Your finals number</h2>
      <p><b>Be sure to draw your finals number at director check-in.</b> If your band makes finals, that number decides your finals performance order.</p>
      {/* Nov 7 (Jarrett): this page had the order backwards; the band directors' rule is higher number = later */}
      <div className="jobnotice apology"><b>Our apologies:</b> this page had the draw order backwards. Per the band directors, <b>the higher your number, the later you perform</b>: number 1 performs first and the highest number performs last. The finals order below is the official schedule.</div>
      <ul>
        <li><b>The higher your number, the later you perform.</b> Number 1 performs first; the highest number performs last.</li>
      </ul>
    </div>

    <div className="card">
      <h2>2. Finals</h2>
      <table className="sched"><tbody>
        {meeting != null && <tr><th>{fmtT(meeting)}</th><td>Finals directors meetings</td></tr>}
        {FINALS.map((b, i) => <tr key={b.name}><th>{fmtT(b.perform)}</th><td><b>{i + 1}. {b.name.replace(' (finals)', '')}</b> · check in {fmtT(b.checkin)}, Warm-up {b.wu} at {fmtT(b.wustart)}</td></tr>)}
        {!FINALS.length && first != null && <tr><th>{fmtT(first)}</th><td><b>Finals: first performance</b>, then in the order from the draw</td></tr>}
        <tr><th>After the last band</th><td><b>Full retreat:</b> every finalist reports to the <b>main field entrance</b></td></tr>
        {awards != null && <tr><th>{fmtT(awards)}</th><td><b>Finals awards</b></td></tr>}
      </tbody></table>
      <p className="muted">A band guide meets your band for finals, just like prelims. More details on the retreat are coming from the band directors.</p>
    </div>

    <Sponsor />
  </section>);
}
