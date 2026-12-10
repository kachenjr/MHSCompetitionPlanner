// Two sites per event, one Amplify app each (monorepo, split by folder), both built from this engine for one event:
//   site/      the public site: schools, packets, info, volunteer recruiting, simulation. Owns the event's backend.
//   internal/  the crew site: the public pages plus staff screens, Control and the volunteer job pages.
// The domains are in events/<id>/event.json.
import { EVENT } from './event';
export const INTERNAL_URL = EVENT.domains.internal;
export const PUBLIC_URL = EVENT.domains.public;
