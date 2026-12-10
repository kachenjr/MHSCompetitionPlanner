// In-app toasts + system notifications (when the browser allows) + a short buzz/beep.
// Note: iPhones only show system notifications for sites added to the Home Screen (iOS 16.4+); the in-app banner always shows.
import { useEffect, useState } from 'react';

export interface Toast { id: number; title: string; body?: string; tone?: 'info' | 'warn' | 'alert' }
let seq = 1; const subs = new Set<(t: Toast[]) => void>(); let toasts: Toast[] = [];
const emit = () => subs.forEach(f => f(toasts));
export function toast(title: string, body?: string, tone: Toast['tone'] = 'info', ms = 7000) {
  const t = { id: seq++, title, body, tone }; toasts = [...toasts, t].slice(-4); emit();
  setTimeout(() => { toasts = toasts.filter(x => x.id !== t.id); emit(); }, ms);
}
export function dismiss(id: number) { toasts = toasts.filter(x => x.id !== id); emit(); }
export function useToasts() { const [t, setT] = useState(toasts); useEffect(() => { subs.add(setT); return () => { subs.delete(setT); }; }, []); return t; }

let ac: AudioContext | null = null;
function beep(tone: Toast['tone']) {
  try {
    ac = ac || new AudioContext(); const o = ac.createOscillator(); const g = ac.createGain();
    o.frequency.value = tone === 'alert' ? 880 : tone === 'warn' ? 660 : 520; g.gain.value = 0.08; o.connect(g); g.connect(ac.destination);
    o.start(); o.stop(ac.currentTime + (tone === 'alert' ? 0.35 : 0.15));
  } catch { /* no audio */ }
}
export const canNotify = () => typeof Notification !== 'undefined';
export const notifyPermission = () => (canNotify() ? Notification.permission : 'unsupported');
export async function askNotify() { if (canNotify() && Notification.permission === 'default') await Notification.requestPermission(); return notifyPermission(); }

/** Tell the user something happened: banner + sound + vibration + system notification if allowed. */
export function alertUser(title: string, body = '', tone: Toast['tone'] = 'info') {
  toast(title, body, tone);
  beep(tone);
  try { navigator.vibrate?.(tone === 'alert' ? [200, 100, 200] : 120); } catch { /* ignore */ }
  try { if (canNotify() && Notification.permission === 'granted' && document.visibilityState !== 'visible') new Notification(title, { body, tag: title, icon: './brand/aa-192.png' }); } catch { /* ignore */ }
}
