// Miamisburg High School: what is true for every event we host here, whatever the show. Events import what they use from this
// file (events/<id>/app/places.ts) and override what differs. Facts here came from the Invitational (Oct 24, 2026) and the AA
// Championships (Nov 7, 2026); when a show teaches us something about the school, fix it here once and every event gets it.
// Site feet: the local frame of the Google Earth drawing (school/kml), origin lat 39.6276, lon -84.2608, x = east, y = north.
// © 2026 Short Guy Studios.
import type { Band, Pt, Post } from '@site/lib/site';

export const SCHOOL = {
  name: 'Miamisburg High School',
  address: '1860 Belvo Rd, Miamisburg, OH 45342',
  stadium: 'Holland Field',
  hostBand: 'Miamisburg',
  boosters: 'Miamisburg Band and Guard Boosters',
  tz: 'America/New_York',
  /** where volunteers check in (both fall shows) */
  volunteerCheckin: 'outside the band room',
};

/** The boosters' sponsor (both fall shows). An event shows it when event.json "sponsor" is true. Logo: school/public/brand. */
export const SPONSOR = {
  name: 'Kettering Health', line: 'Supported by Kettering Health Network',
  url: 'https://ketteringhealth.org/services-treatments/orthopedics/sports-medicine/',
  logo: 'brand/kettering-health-logo.svg', logoSize: [200, 58] as [number, number],
  tel: '+19373953920', telLabel: 'Kettering Sports Medicine', telShow: '(937) 395-3920',
};

export interface VolParkingSpot {
  name: string; address: string; across: string; minutes: number; maps: string;
  at: Pt; walk: Pt[];
  /** map label at the parking dot */ mapLabel: string;
  /** how to walk from the lot to volunteer check-in (one or two sentences) */ walkText: string;
}

/** Volunteer parking options. AA used the Greenhouse church (Jarrett, Nov 3); the Invitational used Calvary Baptist Church on
 *  Gebhart Church Rd (no walk line drawn for it here yet). */
export const VOL_PARKING_SPOTS: Record<string, VolParkingSpot> = {
  greenhouse: {
    name: 'the Greenhouse church', address: '1999 Belvo Rd, Miamisburg, OH 45342', across: 'directly across Belvo Rd from Gate C', minutes: 6,
    maps: 'https://www.google.com/maps/search/?api=1&query=1999+Belvo+Rd+Miamisburg+OH+45342',
    at: [1172, 396],   // on Belvo Rd at Gate C (the church lot is just past the top of the aerial)
    walk: [[1171, 412], [1170, 368], [1163, 290], [1214.8, 274], [1266.1, 247.5], [1312.8, 219.1], [1323.2, 202], [1329.1, 184.2], [1335.1, 161.5], [1325.5, 137],
      [1271.2, 39.9], [1330, -159.2], [1332.9, -176.4], [1326.6, -188.8], [1309.9, -191.9], [1158.6, -153.8], [1088.4, -134.7], [1051.3, -128.9], [993.6, -125], [930.7, -132], [808.1, -167.1], [795, -170]],
    mapLabel: '↑ Volunteer parking across Belvo Rd',
    walkText: 'Cross Belvo Rd at Gate C and walk down the drive and around the east side of the school to volunteer check-in outside the band room. Don’t want to walk? Ask the Gate C attendant for a ride.',
  },
};

/** Parking posts for a field show with trucks in Lots A, B and C (the AA layout). Gate ids match the gate names in site.json. */
export const FIELD_POSTS: Post[] = [
  { id: 'Gate A', detail: 'Belvo Rd · trucks and buses in for Lots A and B' },
  { id: 'Gate C', detail: 'Belvo Rd · Lot C trucks and buses in' },
  { id: 'Gate D', detail: 'Gebhart Rd · lane behind the school in, Lot C trucks out' },
  { id: 'Gate B', detail: 'Main entrance · spectators in, truck Lot B out', lanes: true },
  { id: 'Gate E', detail: 'Bus lot, Gebhart Rd', all: true },
  { id: 'Truck lots', detail: 'Lots A, B and C: trucks into their bays', all: true },
  { id: 'Student crossing', detail: 'Where Lots A/B meet the Gate B lane: stop cars for bands and props, let trucks out', all: true },
  { id: 'Check-in A/B', detail: 'Director check-in table, east end of the drive between Lots A and B (bus drop-off)', gates: ['Gate A'] },
  { id: 'Check-in C', detail: 'Director check-in table, east by Lot C (and the lane behind the school)', gates: ['Gate C', 'Gate D'] },
  { id: 'Spectator lot', detail: 'Lane status · LOT FULL', lanes: true, all: true },
  { id: 'Shuttle', detail: '6-seat cart: bus drivers to and from the bus lot, rides for anyone', all: true },
  { id: 'Roaming', detail: 'All gates and lots', all: true },
];

/** Plain-language truck and bus directions for the AA field-show lots (A/B off Gate A, C off Gate C, L behind the school at Gate D).
 *  gates: site.json layers.gates. */
export function fieldDirections(b: Band, gates: Record<string, Pt[]>) {
  const near = (p: Pt, q: Pt, d = 12) => Math.hypot(p[0] - q[0], p[1] - q[1]) < d;
  const via = (leg: Pt[], gate: string) => { const g = gates[gate]; if (!g) return false; const c: Pt = [(g[0][0] + g[g.length - 1][0]) / 2, (g[0][1] + g[g.length - 1][1]) / 2]; return leg.some(p => near(p, c, 30)); };
  const t0 = b.trucks[0];
  const truckGate = t0 ? (via(t0.routeIn, 'Gate A') ? 'Gate A' : via(t0.routeIn, 'Gate C') ? 'Gate C' : via(t0.routeIn, 'Gate D') ? 'Gate D' : 'the marked gate') : '';
  const fromRoad = t0 ? (t0.routeIn[0][0] < 0 ? 'Belvo Rd' : t0.routeIn[0][0] > 1500 ? 'Gebhart Church Rd' : 'Belvo Rd') : '';
  let truck = '', bus = '', drop = '';
  if (b.area === 'C') {
    truck = `Enter ${truckGate} off ${fromRoad} and drive into Lot C. Come down the east side and pull into ${b.bays?.length ? `${b.bays.length > 1 ? 'Bays' : 'Bay'} ${b.bays.join(' and ')} (counted from the top, north end)` : b.lotLabel} in one curve, cab facing the bus lane; your crew works out the back, toward the grass. To leave, pull straight out into the bus lane and follow it to the Lot C exit, Gate D and Gebhart.`;
    drop = 'the Lot C drop-off lane'; bus = 'Buses use the Lot C drop-off lane, then exit through Gate D onto Gebhart Church Rd and turn into Gate E for the bus lot.';
  } else if (b.area === 'L') {
    truck = 'Semis come in from Gebhart Church Rd at Gate D and park at the back (east end) of the line along the south curb of the lane behind the school.';
    drop = 'the lane behind the school'; bus = 'Buses also come in at Gate D and stay in the same line in front of the semis. Students board there after awards.';
  } else {
    const lot = b.lotLabel.startsWith('Lot A') ? 'Lot A' : 'Lot B';
    const ids = b.bays ?? []; const backOnly = ids.length === 1 && +ids[0].slice(1) % 2 === 0;   // even bays are the back (left) half of a lane
    const where = ids.length ? `${ids.length > 1 ? 'Bays' : 'Bay'} ${ids.join(' and ')} in ${lot}` : `${b.lotLabel.replace(/ \(after.*\)/, '')} in ${lot}`;
    truck = `Enter Gate A off Belvo Rd (trucks and buses only), go down the west lane and turn into ${where}. ${backOnly ? 'Pull forward to the middle of the lane, where your bay starts; the front half is another school\'s.' : 'Pull all the way to the east (front) end.'} When you leave, exit east and out Gate B to Belvo.`;
    drop = 'the bus pull-through on the north side of Lot B';
    bus = 'Buses also enter Gate A, drive down the west lane and east along the pull-through to drop students, then exit east and out Gate B. Go east on Belvo, right on Gebhart Church Rd, and into Gate E for the bus lot.';
  }
  return { truck, bus, drop, truckGate };
}
