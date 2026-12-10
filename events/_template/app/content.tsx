// This event's own cards on General information (parking, tickets, concessions, where to go). The engine's Info page draws the
// schedule and live parking, then <EventInfo />. AA's version: events/2026-11-07-aa-championships/app/content.tsx.
// © 2026 Short Guy Studios.
import { EVENT } from '@site/lib/event';
import { SCHOOL } from '@school/school';

/** first line of the Performance schedule card (null: none) */
export const SCHEDULE_INTRO = null;
/** where handicap parking is, for the live parking card */
export const HANDICAP_WHERE = '';

export function EventInfo() {
  return (<div className="card">
    <h2>Tickets and getting here</h2>
    <ul>
      <li><b>{SCHOOL.name}</b>, <b>{EVENT.address}</b>.</li>
      <li>Tickets, parking and concessions: details coming soon.</li>
      {EVENT.schedule && <li>Spectator schedule: <a href={EVENT.schedule} target="_blank" rel="noopener">CompetitionSuite</a>.</li>}
    </ul>
  </div>);
}
