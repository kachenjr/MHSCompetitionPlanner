// The crew pages open from a shared link: ?crew=CODE. The code is checked against its hash and remembered on this device.
import crew from '@event/app/crew.json';
import { sha256 } from './auth';
import { OPEN_CREW } from './open';
import { key } from '@site/lib/event';

const KEY = key('crew');
export function crewOk(): boolean { if (OPEN_CREW) return true; try { return localStorage.getItem(KEY) === crew.crewHash; } catch { return false; } }
export function tryCrewCode(code: string): boolean {
  const h = sha256(code.trim().toUpperCase().replace(/[^A-Z0-9]/g, ''));
  if (h !== crew.crewHash) return false;
  try { localStorage.setItem(KEY, h); } catch { /* private mode: still allow this page view */ }
  return true;
}
/** ?crew=CODE in the address -> remember it and drop it from the address bar */
export function consumeCrewCode() {
  const q = new URLSearchParams(location.search); const c = q.get('crew'); if (!c) return;
  tryCrewCode(c); q.delete('crew');
  history.replaceState(null, '', location.pathname + (q.toString() ? '?' + q : '') + (location.hash || '#/crew'));
}
