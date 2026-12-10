// The event this build is for: events/<id>/event.json (picked with `npm run event <id>`). Names, date, venue, links, domains,
// backend parameter, storage prefix, features. Times of day come from site.json (pkg/build_site_data.py); this is the words around
// them. © 2026 Short Guy Studios.
import raw from '@event/event.json';

export interface ScheduleRow { t: number; label: string; bold?: boolean }
export interface EventConfig {
  status?: 'active' | 'reference' | 'archived';
  /** field: outdoor marching band show (stadium, truck lots, warm-up areas); indoor: guard / percussion / winds in the gyms */
  kind: 'field' | 'indoor';
  name: string; short: string; brandTop: string; brandSub: string;
  /** ISO day (2027-01-23) and how it is written */
  day: string; date: string; dateLong: string; dateShort: string;
  venue: string; address: string;
  /** one line about the show for the volunteer page ("Twenty-six bands in prelims, ...") */
  bands: string;
  /** spectator schedule link (CompetitionSuite), or null */
  schedule: string | null;
  /** SignUpGenius link; null hides the sign-up buttons and open-spot counts until it exists */
  signup: string | null;
  sponsor: boolean;
  /** prelims + finals (the AA format): the finals page, guide switch-over and "Made finals?" cards */
  finals: boolean;
  prelimsAwards?: number; finalsStart?: number; finalsAwards?: number;
  scheduleRows: ScheduleRow[];
  domains: { public: string; internal: string };
  backend: { codesParam: string };
  /** browser storage prefix (localStorage keys, BroadcastChannel) so two events rehearsed on one computer don't mix */
  storage: string;
  brand: { art?: string; artSmall?: string; artSize?: [number, number]; mark?: string; credit?: string };
  home?: { schools?: string; info?: string };
}

const E = raw as unknown as EventConfig;
const wd = (iso: string, back = 0) => new Date(Date.parse(iso + 'T12:00:00Z') - back * 864e5).toLocaleDateString('en-US', { weekday: 'long', timeZone: 'UTC' });
export const EVENT = {
  ...E,
  /** "Saturday" */
  weekday: wd(E.day),
  /** "Friday": the day before (setup night) */
  dayBefore: wd(E.day, 1),
  year: E.day.slice(0, 4),
  home: { schools: 'Your director packet: schedule, where your trucks and buses go, warm-up, and the route to the field.',
    info: 'Performance schedule, spectator parking, handicap parking and entrances.', ...(E.home ?? {}) },
};

/** a browser storage key for this event: key('session') -> "<storage>.session" */
export const key = (k: string) => `${EVENT.storage}.${k}`;
