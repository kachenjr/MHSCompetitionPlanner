// Code sign-in (Oct 29, simplified): two words in AWS Parameter Store (/aa-championships/codes): the Control word, and ONE day code
// for every volunteer that the server only accepts during its window (Nov 3: several words, each with its own window). The code arrives as ?t=WORD (the QR sign) or is
// typed in; the server checks it (token "control:WORD" or "crew:WORD"). Which screens a volunteer gets comes from the JOB they pick
// (parking and director check-in = the parking app, band guide = the guide screen, everyone else = their job page), not from the code,
// so switching jobs never needs another code. Each phone gets its own identity per screen ("Parking 7F3") plus the name they type.
import { checkToken } from './backend';
import { nowT } from '@site/lib/clock';
import { PRACTICE_UNTIL } from '../data/setupTasks';

export type Role = 'control' | 'staff' | 'guide' | 'crew';   // staff / guide / crew all sign in with the day code; the job picks which
/** token = "control:CODE" or "crew:CODE" (the day code, for staff, guide and crew); name = this phone's identity for the role (Parking 7F3); display = the person's own name */
export interface Session { token: string; role: Role; name: string; display?: string; preview?: boolean }
const KEY = 'invitational.session';
export const ROLES: Role[] = ['staff', 'guide', 'control', 'crew'];
const CARD: Record<Role, string> = { staff: 'Parking', guide: 'Guide', control: 'Control', crew: 'Volunteer' };

export const normCode = (t: string) => t.replace(/[^A-Z0-9]/gi, '').toUpperCase();

/** sha256 hex (pure JS so it also works on plain-http rehearsal servers where crypto.subtle is missing) */
export function sha256(msg: string): string {
  const K = [0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,
    0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
    0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,
    0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
  const bytes = new TextEncoder().encode(msg); const l = bytes.length; const n = ((l + 9 + 63) >> 6) << 6; const m = new Uint8Array(n); m.set(bytes); m[l] = 0x80;
  const dv = new DataView(m.buffer); dv.setUint32(n - 4, l * 8); dv.setUint32(n - 8, Math.floor((l * 8) / 2 ** 32));
  let h = [0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19]; const w = new Uint32Array(64);
  const rr = (x: number, k: number) => (x >>> k) | (x << (32 - k));
  for (let o = 0; o < n; o += 64) {
    for (let i = 0; i < 16; i++) w[i] = dv.getUint32(o + i * 4);
    for (let i = 16; i < 64; i++) { const s0 = rr(w[i-15],7)^rr(w[i-15],18)^(w[i-15]>>>3), s1 = rr(w[i-2],17)^rr(w[i-2],19)^(w[i-2]>>>10); w[i] = (w[i-16]+s0+w[i-7]+s1)|0; }
    let [a,b,c,d,e,f,g,hh] = h;
    for (let i = 0; i < 64; i++) { const S1 = rr(e,6)^rr(e,11)^rr(e,25), ch = (e&f)^(~e&g), t1 = (hh+S1+ch+K[i]+w[i])|0, S0 = rr(a,2)^rr(a,13)^rr(a,22), mj = (a&b)^(a&c)^(b&c), t2 = (S0+mj)|0;
      hh = g; g = f; f = e; e = (d+t1)|0; d = c; c = b; b = a; a = (t1+t2)|0; }
    h = [(h[0]+a)|0,(h[1]+b)|0,(h[2]+c)|0,(h[3]+d)|0,(h[4]+e)|0,(h[5]+f)|0,(h[6]+g)|0,(h[7]+hh)|0];
  }
  return h.map(x => (x >>> 0).toString(16).padStart(8, '0')).join('');
}

/** This phone's identity for a role, e.g. "Parking 7F3" (kept, so signing in again keeps your post / band). */
function cardFor(role: Role): string {
  const k = 'invitational.tag';   // one tag per phone on every role ("Parking 7F3", "Guide 7F3"): a job change keeps the volunteer's row
  try { const t = localStorage.getItem(k); if (t) return `${CARD[role]} ${t}`; } catch { /* private mode */ }
  const t = Array.from({ length: 3 }, () => 'ABCDEFGHJKMNPQRSTUVWXYZ23456789'[Math.floor(Math.random() * 31)]).join('');
  try { localStorage.setItem(k, t); } catch { /* private mode */ }
  return `${CARD[role]} ${t}`;
}
// Rehearsal (no backend): CONTROL or VALHALLA signs in as Control; DAY, CREW (and the old PARKING, GUIDE, THANKYOU) as the day code.
const LOCAL: Record<string, 'control' | 'crew'> = { CONTROL: 'control', VALHALLA: 'control', DAY: 'crew', CREW: 'crew', DOWNBEAT: 'crew', PARKING: 'crew', GUIDE: 'crew', THANKYOU: 'crew' };
const tokenRole = (r: Role) => (r === 'control' ? 'control' : 'crew');

// Preview (Jarrett, Nov 4): before Friday 5:00 PM the sign-in page offers the word PREVIEW, so anyone can look around the whole
// volunteer app. A preview session never talks to the server: it runs on the rehearsal backend (this phone only), so nothing anyone
// taps reaches the real data. At Friday 5:00 PM the word stops working and every preview phone is signed out and forgets what it
// tapped (its pretend check-in included), so Saturday starts clean with the real code from volunteer check-in.
export const PREVIEW_WORD = 'PREVIEW';
export const previewOpen = () => nowT() < PRACTICE_UNTIL;
const PREVIEW_KEYS = ['invitational.vol', 'invitational.log', 'invitational.pos', 'invitational.lot'];
/** forget a preview session and everything it wrote on this phone */
export function leavePreview() {
  try { for (const k of PREVIEW_KEYS) localStorage.removeItem(k); localStorage.removeItem(KEY); sessionStorage.removeItem(KEY); } catch { /* private mode */ }
  try { dispatchEvent(new Event('invitational-vol')); } catch { /* not in a browser */ }
}

/** Find the role for a code word. null = not a current code (or the day code outside its days). Throws when the server can't be reached. */
export async function signInWithCode(code: string): Promise<Session | null> {
  const c = normCode(code); if (c.length < 3) return null;
  if (c === PREVIEW_WORD) return previewOpen() ? { token: `crew:${c}`, role: 'crew', name: cardFor('crew'), preview: true } : null;   // never sent to the server
  for (const role of ['control', 'crew'] as const) {
    const ok = await checkToken(`${role}:${c}`);
    if (ok === 'local') { const r = LOCAL[c]; return r ? { token: `${r}:${c}`, role: r, name: cardFor(r) } : null; }
    if (ok) return { token: `${role}:${c}`, role, name: cardFor(role) };
  }
  return null;
}
/** Switch this phone to the screens for a job (day-code sessions only): new role and its phone identity, same code and name. */
export function setRole(role: Role) {
  const s = getSession(); if (!s || s.role === 'control' || role === 'control' || s.role === role) return;
  setSession({ ...s, role, name: cardFor(role) });
}
// The phone remembers its sign-in (localStorage). A tab signed in by its own ?t= link keeps that identity for the tab
// (sessionStorage), so one computer can run a parking, a guide and a control tab side by side for a rehearsal.
// Typed names are remembered per identity on this device, so signing in again doesn't ask twice.
const NAMES = 'invitational.names';
function names(): Record<string, string> { try { return JSON.parse(localStorage.getItem(NAMES) || '{}'); } catch { return {}; } }
export function getSession(): Session | null {
  try { const s = sessionStorage.getItem(KEY) || localStorage.getItem(KEY); if (!s) return null; const j = JSON.parse(s) as Session;
    if (!j || !ROLES.includes(j.role) || !j.token?.startsWith(tokenRole(j.role) + ':') || !j.name) return null;
    if (j.preview && !previewOpen()) { leavePreview(); return null; }   // preview is over (Friday 5:00 PM)
    const display = (j.display || names()[j.name] || '').trim(); return display ? { ...j, display } : { token: j.token, role: j.role, name: j.name, ...(j.preview ? { preview: true } : {}) }; } catch { return null; }
}
export function setSession(s: Session | null) {
  try { for (const st of [localStorage, sessionStorage]) s ? st.setItem(KEY, JSON.stringify(s)) : st.removeItem(KEY);
    if (s?.display) localStorage.setItem(NAMES, JSON.stringify({ ...names(), [s.name]: s.display })); } catch { /* private mode */ }
  try { dispatchEvent(new Event('invitational-session')); } catch { /* not in a browser */ }
}
/** "Sue Miller (Parking 7F3)" — or just the identity when no name was typed */
export const personLabel = (card: string, display?: string | null) => !display || card.toLowerCase().startsWith(display.toLowerCase()) ? card : `${display} (${card})`;
export const sessionLabel = (s: Session) => personLabel(s.name, s.display);

/** ?t=CODE in the address -> sign in and remove it from the address bar. Resolves to the session (null if the code is wrong). */
export async function consumeUrlCode(): Promise<Session | null> {
  const q = new URLSearchParams(location.search); const t = q.get('t'); if (!t) return null;
  q.delete('s'); q.delete('t'); history.replaceState(null, '', location.pathname + (q.toString() ? '?' + q : '') + location.hash);
  try { const s = await signInWithCode(t); if (!s) return null;
    let cur = getSession(); if (cur?.preview && !s.preview) { leavePreview(); cur = null; }   // the real code replaces a preview completely
    if (s.role === 'crew' && cur && (cur.role === 'control' || cur.token === s.token)) return cur;   // scanned the sign again: keep this phone's job and identity
    if (s.role === 'crew' && cur && cur.role !== 'control') { setSession({ ...cur, token: s.token }); return getSession(); }   // a new day code: keep the job
    setSession(s); return getSession(); } catch { return null; }
}
export const ROLE_HOME: Record<Role, string> = { control: '#/control', staff: '#/staff', guide: '#/guide', crew: '#/hello' };
export const ROLE_LABEL: Record<Role, string> = { control: 'Control', staff: 'Parking staff', guide: 'Band guide', crew: 'Volunteer' };
