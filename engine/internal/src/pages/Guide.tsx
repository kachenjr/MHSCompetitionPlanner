// Band guides: pick the band; meet it at its trucks ("I'm with my band"), a countdown to leaving for warm-up, then to the field;
// done once the band leaves the field. 5-minute reminders for each. Taps (and optional GPS) show Control where the band is.
import { useEffect, useRef, useState } from 'react';
import { ConnBar, Inbox } from '../components/Common';
import { VolBar } from '../components/VolBar';
import { ScheduleTable, WarmupMap } from '@site/components/BandViews';
import { Dot, Route } from '@site/components/SiteMap';
import { STOPS, stopLabel, useLive, labelOf } from '../lib/live';
import { fmtCountdown, useNow } from '@site/lib/clock';
import { alertUser, askNotify, toast } from '../lib/notify';
import { BANDS, bandByName, fmtT, geoToLocal, step, type Band } from '@site/lib/site';
import { FINALS, FINALS_FROM } from '@site/lib/finals';

export default function Guide() {
  const { live: L, add, s, backend } = useLive(); const now = useNow(1000);
  const band = bandByName(L.guides[s.name] ?? '');
  const [picking, setPicking] = useState(false);
  const assign = async (n: string | null) => { try { await add({ kind: 'GUIDE_ASSIGN', band: n }); setPicking(false); await askNotify(); } catch (e) { toast('Not saved', String((e as Error).message), 'alert'); } };
  if (!band || picking) return (<section className="guide"><ConnBar /><VolBar /><h1>Which band are you guiding?</h1>
    {now >= FINALS_FROM && <p className="muted">Finals: the top ten, in performance order (check-in, warm-up and performance times from the finals schedule).</p>}
    <ul className="schools">{(now >= FINALS_FROM ? FINALS : [...BANDS].sort((a, b) => a.perform - b.perform)).map(b => { const other = Object.entries(L.guides).find(([g, n]) => n === b.name && g !== s.name);
      return <li key={b.name}><button onClick={() => assign(b.name)}><b>{b.name}</b><span>performs {fmtT(b.perform)}{other ? ` · ${labelOf(L, other[0])} is guiding` : ''}</span></button></li>; })}</ul>
    {band && <button className="link" onClick={() => setPicking(false)}>Cancel</button>}</section>);
  return <GuideBand b={band} now={now} onChange={() => setPicking(true)} />;
}

function GuideBand({ b, now, onChange }: { b: Band; now: number; onChange: () => void }) {
    const { live: L, add, backend } = useLive();
    // ---------- reminders: meet the band (shift start), 5 minutes before leaving for warm-up, and before warm-up ends
    const meetT = b.wustart - 20;
    useEffect(() => {
      const warns = [{ t: meetT, msg: `meet ${b.name} at its trucks (${b.lotLabel.replace(/ \(after.*\)/, '')})` }, { t: step(b, 'leave_for_wu')?.t, msg: `leave the trucks for Warm-up ${b.wu}` }, { t: step(b, 'leave_for_field')?.t, msg: `warm-up ends: head to the field` }];
      for (const w of warns) { const t = w.t; if (t === undefined) continue;
        for (const [lead, tone] of [[5, 'warn'], [0, 'alert']] as const) { const id = `warn:${b.name}:${t}:${lead}`;
          if (now >= t - lead && now < t + 2 && !sessionStorage.getItem(id)) { sessionStorage.setItem(id, '1'); alertUser(lead ? `5 minutes: ${w.msg}` : `Now: ${w.msg}`, `${b.name} · ${fmtT(t)}`, tone); } } }
    }, [Math.floor(now * 4)]);
    // ---------- GPS
    const [gps, setGps] = useState<{ lat: number; lon: number; acc: number } | null>(null); const [share, setShare] = useState(() => sessionStorage.getItem('gps') === '1');
    const last = useRef(0); const watch = useRef<number | null>(null);
    useEffect(() => {
      if (!share || !('geolocation' in navigator)) return;
      watch.current = navigator.geolocation.watchPosition(p => {
        const g = { lat: p.coords.latitude, lon: p.coords.longitude, acc: p.coords.accuracy }; setGps(g);
        if (Date.now() - last.current > 15000) { last.current = Date.now(); backend?.setPosition({ band: b.name, ...g }).catch(() => {}); }
      }, e => { toast('Location unavailable', e.message, 'warn'); setShare(false); }, { enableHighAccuracy: true, maximumAge: 10000, timeout: 30000 });
      return () => { if (watch.current !== null) navigator.geolocation.clearWatch(watch.current); };
    }, [share, b.name, backend]);
    useEffect(() => { sessionStorage.setItem('gps', share ? '1' : '0'); }, [share]);
    // ---------- the guide's day with this band: meet it at its trucks -> warm-up -> the field -> done once it leaves the field
    const loc = L.bandLoc[b.name];
    const stage = !loc ? 'meet' : loc.to === 'lot' ? 'trucks' : loc.to === 'wu' ? 'warmup' : ['staging', 'perform'].includes(loc.to) ? 'field' : loc.to === 'done' ? 'done' : 'trucks';
    const move = async (key: string, msg: string) => { try { await add({ kind: 'BAND_MOVE', band: b.name, data: { to: key, label: stopLabel(key, b) } }); toast(msg); } catch (e) { toast('Not saved', String((e as Error).message), 'alert'); } };
    const lot = b.lotLabel.replace(/ \(after.*\)/, '');
    const S = {
      meet: { what: `Meet ${b.name} at its trucks`, where: lot, t: meetT, cd: 'Meet the band in', btn: 'I’m with my band', go: () => move('lot', `With ${b.name}`) },
      trucks: { what: `Get the band moving to Warm-up ${b.wu}`, where: `${lot} → Warm-up ${b.wu}`, t: step(b, 'leave_for_wu')?.t ?? b.wustart, cd: 'Leave for warm-up in', btn: `We’re heading to Warm-up ${b.wu}`, go: () => move('wu', `${b.name} → Warm-up ${b.wu}`) },
      warmup: { what: 'Warm-up: then take the band to the field', where: `Warm-up ${b.wu} → band entrance (north end of the stadium)`, t: step(b, 'leave_for_field')?.t ?? b.perform - 20, cd: 'Warm-up ends in', btn: 'We’re heading to the field', go: () => move('staging', `${b.name} → the field`) },
      field: { what: `${b.name} performs at ${fmtT(b.perform)}`, where: 'Water, the gate, then onto the field', t: b.perform, cd: 'Performance in', btn: 'Band has left the field: I’m done', go: () => move('done', `Done with ${b.name}. Thank you!`) },
      done: null,
    }[stage];
    const lastMove = L.feed.find(a => a.kind === 'BAND_MOVE' && a.band === b.name);
    const back = stage === 'meet' || !lastMove ? null : async () => { try { await add({ kind: 'UNDO', data: { target: lastMove.id } }); toast('Undone'); } catch (e) { toast('Not saved', String((e as Error).message), 'alert'); } };
    const here = gps ? geoToLocal(gps.lat, gps.lon) : null;
    const nextLeg = stage === 'warmup' || stage === 'field' ? b.walkToField : b.walkToWU;
    return (<section className="guide">
      <ConnBar />
      <VolBar />
      <div className="guidehead"><h1>{b.name}</h1><button className="link" onClick={onChange}>change band</button></div>
      <Inbox limit={3} />
      {S ? <div className="card next">
        <div className="soon"><span className="cd">{now < S.t ? fmtCountdown(S.t - now) : 'now'}</span><b>{S.what}</b><small>{S.cd.replace(/ in$/, '')} {fmtT(S.t)} · {S.where}</small></div>
        <button className="btn primary big" onClick={S.go}>{S.btn}</button>
        {stage !== 'meet' && back && <button className="link" onClick={back}>Tapped too soon? Undo</button>}
      </div> : <div className="card next"><p><b>You’re done with {b.name}. Thank you!</b> The band heads back to its trucks on its own from here.</p>
        <div className="row"><button className="btn primary" onClick={onChange}>Guide another band</button><button className="link" onClick={() => back?.()}>Not done yet? Undo</button></div></div>}
      {S && <div className="card"><label className="toggle"><input type="checkbox" checked={share} onChange={e => setShare(e.target.checked)} /> Share my location with control {gps && <small>(±{Math.round(gps.acc * 3.28)} ft)</small>}</label>
        <p className="muted">Control sees where {b.name} is from your taps{share ? ' and your location' : ''}.</p></div>}
      <div className="card"><h3>Route</h3>
        <WarmupMap b={b} height={340} extra={<>{(stage === 'warmup' || stage === 'field') && nextLeg && <Route pts={nextLeg} color="#4cc9f0" width={4} dash label="To the field" />}{here && <Dot at={here} color="#4361ee" r={8} label="You" pulse />}</>} />
      </div>
      <div className="card"><h3>{b.name} schedule</h3><ScheduleTable b={b} now={now} /></div>
    </section>);
}
