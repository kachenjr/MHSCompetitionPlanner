// Lot B status for the public pages: read with the public (read-only) API key, no sign-in.
// Rehearsal mode (no amplify_outputs.json) reads what the parking tabs in this browser wrote.
import { useEffect, useState } from 'react';
// Same shape as LotRow in the internal site's backend.ts
export interface LotRow { id: string; status: string; by?: string | null; at: string }
import { LANES, type LaneStatus } from './site';
import { key } from './event';

let reader: Promise<(() => Promise<LotRow[]>) | null> | null = null;
function getReader() {
  if (reader) return reader;
  reader = (async () => {
    try {
      const r = await fetch('./amplify_outputs.json', { cache: 'no-store' });
      if (r.ok) {
        const j = await r.json();
        if (j?.data) {
          if (!j.data.api_key) return null;   // backend not redeployed with the public key yet
          const { Amplify } = await import('aws-amplify'); const { generateClient } = await import('aws-amplify/data');
          Amplify.configure(j);
          // eslint-disable-next-line @typescript-eslint/no-explicit-any
          const client: any = generateClient({ authMode: 'apiKey' });
          if (!client.models.LotStatus) return null;
          return async () => { const x = await client.models.LotStatus.list({ limit: 100 }); if (x.errors) throw new Error('lot status'); return (x.data || []) as LotRow[]; };
        }
      }
    } catch { /* fall through to local */ }
    return async () => { try { return JSON.parse(localStorage.getItem(key('lot')) || '[]') as LotRow[]; } catch { return []; } };
  })();
  return reader;
}

export interface LotNow { full: boolean; lanes: { id: string; label: string; status: LaneStatus }[]; at: number }
const FRESH = 4 * 3600e3;   // ignore anything older than 4 hours (yesterday's rehearsal, last year)

/** Current Lot B status, refreshed every minute; null until there is something recent to show. */
export function useLotNow(): LotNow | null {
  const [v, setV] = useState<LotNow | null>(null);
  useEffect(() => {
    let alive = true;
    const load = async () => {
      try {
        const f = await getReader(); if (!f) return; const rows = (await f()).filter(r => Date.now() - Date.parse(r.at) < FRESH);
        if (!alive) return; if (!rows.length) { setV(null); return; }
        const lot = rows.find(r => r.id === 'lot');
        // a lane nobody has tapped is Open, except Lane 2 (truck Lot B until the trucks leave): same defaults as the parking app
        const lanes = LANES.map(l => ({ ...l, status: (rows.find(r => r.id === l.id)?.status ?? (l.opens === undefined ? 'open' : undefined)) as LaneStatus | undefined }))
          .filter((l): l is typeof l & { status: LaneStatus } => !!l.status && ['open', 'filling', 'full'].includes(l.status));
        setV({ full: lot?.status === 'full', lanes, at: Math.max(...rows.map(r => Date.parse(r.at))) });
      } catch { /* keep the last good value */ }
    };
    load(); const t = setInterval(load, 60000); const vis = () => { if (document.visibilityState === 'visible') load(); };
    document.addEventListener('visibilitychange', vis);
    return () => { alive = false; clearInterval(t); document.removeEventListener('visibilitychange', vis); };
  }, []);
  return v;
}
