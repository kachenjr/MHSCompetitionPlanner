// The printable QR sign for the volunteer check-in table (one day code for everyone): scan -> name -> kind of job -> job -> your screen.
import { useEffect, useState } from 'react';
import QRCode from 'qrcode';
import { ASK_FOR } from '@event/app/places';

export const volLink = (word: string) => `${location.origin}${location.pathname}?t=${word.replace(/[^A-Za-z0-9]/g, '').toUpperCase()}`;
export function VolSign({ word, heading }: { word: string; heading?: string }) {
  const [qr, setQr] = useState('');
  useEffect(() => { QRCode.toDataURL(volLink(word), { margin: 1, width: 520 }).then(setQr); }, [word]);
  return (<div className="volsign">
    {heading && <h1 className="volsignhead">{heading}</h1>}
    <h2>Volunteers: welcome, and thank you!</h2>
    {qr && <img src={qr} alt="QR code for volunteer check-in" />}
    <ol>
      <li><b>Scan this code</b> with your phone camera.</li>
      <li>Type your <b>first name</b>, pick the <b>kind of job</b> (parking, band guides, check-in tables, ...) and then <b>your job</b>.</li>
      <li>Your screen opens: the parking app, the band guide screen, or your <b>job page</b> (where to be, what's happening now and next, who to call). Keep it handy all day.</li>
      <li>Moving to a different job later? Tap <b>change job</b> at the top. No new code needed.</li>
      <li>Grab a <b>coffee, a donut and your gear</b> here, then check in with your lead (parking or concessions) or head to your job.</li>
      <li>Heading home? Tap <b>Check out</b> at the top of your job page.</li>
    </ol>
    <p className="muted">No phone, or it won’t scan? Tell us at this table and we’ll get you set. Not sure what to do next? Ask for {ASK_FOR}.</p>
  </div>);
}
