// Volunteer parking: the spot the event picked (events/<id>/app/places.ts) from the school's options (school/school.ts). © 2026 Short Guy Studios.
import { Dot, Label, Route, SiteMap } from './SiteMap';
import { VOL_PARKING as V, bbox, centerOf, SITE } from '../lib/site';

export function VolParkingMap({ height = 340 }: { height?: number }) {
  const ck = SITE.layers.poi?.volunteer;
  return (<SiteMap focus={bbox([V.walk], 110)} height={height}>
    <Dot at={V.at} color="#ff4fd8" r={8} />
    <Label at={[V.at[0] - 14, V.at[1] - 26]} text={V.mapLabel} color="#ff9be8" anchor="end" />
    <Route pts={V.walk} color="#ffe08a" width={3} dash />
    {ck && <Dot at={centerOf(ck)} color="#2dc653" r={7} label="Volunteer check-in" />}
  </SiteMap>);
}

export function VolParking({ map = true }: { map?: boolean }) {
  return (<div className="card volparking"><h2>Volunteer parking</h2>
    <p>Park at <b>{V.name}</b>, {V.address}: <a href={V.maps} target="_blank" rel="noopener">open in Maps</a>.
      It is {V.across}. Please leave the school lots for the bands and spectators.</p>
    <p>{V.walkText} About {V.minutes} minutes on foot.</p>
    {map && <details><summary>Show the walk on the map</summary><VolParkingMap /></details>}
  </div>);
}
