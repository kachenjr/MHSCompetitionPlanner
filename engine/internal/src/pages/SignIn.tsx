import { useState } from 'react';
import { PREVIEW_WORD, getSession, leavePreview, previewOpen, signInWithCode, setSession, type Session } from '../lib/auth';
import { ASK_FOR } from '@event/app/places';

export default function SignIn({ onSignedIn }: { onSignedIn: (s: Session) => void }) {
  const preview = previewOpen(); const [t, setT] = useState(preview ? PREVIEW_WORD : '');   // before Friday 5:00 PM: the preview word, filled in
  const [err, setErr] = useState(''); const [busy, setBusy] = useState(false);
  const go = async (e: React.FormEvent) => {
    e.preventDefault(); if (busy) return; setBusy(true); setErr('');
    try { const s = await signInWithCode(t); if (!s) setErr('That code isn’t working. Volunteer codes only work at set times (the event code from setup through event night); check the sign, or ask ' + ASK_FOR + '.'); else { if (getSession()?.preview && !s.preview) leavePreview(); setSession(s); onSignedIn(s); } }
    catch { setErr('Can’t reach the server. Check your signal and try again.'); }
    setBusy(false);
  };
  return (<section className="card narrow">
    <h1>Sign in</h1>
    {preview ? <div className="previewnote"><p><b>Want a look before the event?</b> The code is filled in for you: tap <b>Sign in</b> and poke around. It’s safe: this is a preview,
        and nothing you tap is saved or seen by anyone else. Try checking in, pick a job, and see your screens.</p>
      <p>On the day, you’ll get the real code at volunteer check-in.</p></div>
      : <p>Scan the QR code on the volunteer sign, or type the code printed under it. Control: type the Control word.</p>}
    <form onSubmit={go} className="signin">
      <input value={t} onChange={e => { setT(e.target.value); setErr(''); }} placeholder="Code word" autoCapitalize="characters" autoComplete="off" spellCheck={false} aria-label="Code word" />
      <button className="btn primary" type="submit" disabled={busy}>{busy ? 'Checking…' : 'Sign in'}</button>
    </form>
    {err && <p className="err">{err}</p>}
    <p className="muted">Everyone else (volunteer job pages, schools, families) doesn’t need a code: <a href="#/">start here</a>.</p>
  </section>);
}
