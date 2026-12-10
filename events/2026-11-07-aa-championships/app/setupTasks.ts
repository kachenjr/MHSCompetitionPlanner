// Setup crew checklist (Oct 23, with Jarrett; AA Championships Nov 2): one person per task (bring a friend), and the same list runs in
// reverse for teardown after finals awards. AA: setup is Friday 6:00-9:00 PM, during band practice (the stadium is free Friday, unlike the Invitational; Jarrett, Nov 3);
// water, volunteer check-in gear, donuts, printouts and wristbands go out Saturday morning. Times are minutes after 10:00 AM on the event
// day (Saturday 8:00 AM = -120, Friday 6:00 PM = -960). `at` = map dot in site feet. © 2026 Short Guy Studios.
// Edit this file to add, drop or move a task; the page, the Control card and the activity feed all read it.
import type { Pt } from '@site/lib/site';
import type { Live } from '../lib/live';

export type TaskKind = 'table' | 'sign' | 'cone' | 'other';
export interface SetupTask {
  id: string; kind: TaskKind; title: string; qty: string; from: string; where: string; by?: number; note?: string; at?: Pt;
  back: string;   // teardown: where it goes back to
  photo?: string;   // a sign's photo ('signs/<name>.jpg' in site/public/, which the crew app shares); without one the page draws the sign
  only?: Phase;     // a task for just one list (Nov 6: the barricades come down at teardown only)
}
/** Friday-night setup starts (6:00 PM) and is due by FRI (9:00 PM); Saturday-morning tasks have their own times */
export const FRI_START = -960, FRI = -780;
/** Before this (Friday 5:00 PM) the checklist is a practice run (Jarrett, Nov 4): everything works, but taps stay on the phone and
 *  never reach the shared list, so people can see how it works ahead of time. */
export const PRACTICE_UNTIL = FRI_START - 60;
/** a task's day: Friday night or Saturday morning */
export const dayOf = (t: SetupTask) => (t.by ?? 0) < -600 ? 'fri' : 'sat';
export const DAYS: { id: 'fri' | 'sat'; title: string; sub: string }[] = [
  { id: 'fri', title: 'Friday night, 6:00 to 9:00 PM', sub: 'During band practice. Signs, cones, barricades and tables. Rainy or windy? Don’t put the tables or canopy up: stage them, folded, where they go.' },
  { id: 'sat', title: 'Saturday morning', sub: 'What stays inside overnight: volunteer check-in gear, donuts, printouts, wristbands, water. Plus any tables staged Friday.' }];

const TABLES = 'Athletics Hallway, west side of the school, just south of the restroom door (15 tables). Tables already up at the concession stand go first for spots near the stands.';
const TABLE_NOTE = 'If the tables aren’t set outside the door, call Jarrett to let you in. Grab a Gator or someone with a pickup to move them. Rainy or windy Friday: don’t set it up; stage it (folded) where it goes, and it goes up Saturday morning.';
const TABLES_BACK = 'Athletics Hallway, by the west-side restroom door. Every white table with MAINT on its side goes back here, wherever it was used (15 were here before the show; there should be 15 after). Other concession-stand tables stay at the concession stand.';   // MAINT tables: Jarrett, Nov 7
const FRAMES = 'Sign frames: the visitor admissions booth. Inserts: in the band room, on top of the first cage (if they haven’t been brought out and set in front of the band room).';   // Jarrett, Nov 2
const SIGNS_BACK = 'Insert back on top of the first cage in the band room; frame back to the visitor admissions booth';
const CONES = 'Cones: the visitor admissions booth.';
const CONES_BACK = 'Cones back to the visitor admissions booth';
const VCI = 'Staged just inside the band room (volunteer check-in gear)';

export const TASK_KINDS: { id: TaskKind; title: string }[] = [
  { id: 'table', title: 'Tables and canopy' }, { id: 'sign', title: 'A-frame signs' }, { id: 'cone', title: 'Cones and barricades' }, { id: 'other', title: 'Everything else' }];

export const TASKS: SetupTask[] = [
  // ---------------- tables (Friday night; staged instead if it's rainy or windy, then up Saturday morning: T9)
  { id: 'T1', kind: 'table', title: 'Volunteer check-in: table and canopy', qty: '1 table, the canopy and its weights', from: `${TABLES} Canopy and weights: visitor concession stand.`,
    where: 'Outside the band room, against the brick wall (in the sun if it’s cold)', by: FRI, note: TABLE_NOTE, at: [784, -160],
    back: 'Table to the Athletics Hallway; canopy and weights to the visitor concession stand' },
  { id: 'T2', kind: 'table', title: 'Director check-in, Lots A/B: table', qty: '1 table (no canopy)', from: TABLES, where: 'The right (east) end of the drive between Lots A and B, where the buses drop off (moved Nov 7; the pink dot)', by: FRI, note: TABLE_NOTE, at: [352, 178], back: TABLES_BACK },
  { id: 'T3', kind: 'table', title: 'Director check-in, Lot C: table', qty: '1 table (no canopy)', from: TABLES, where: 'East side, by Lot C', by: FRI, note: TABLE_NOTE, at: [1185, 25], back: TABLES_BACK },
  { id: 'T4', kind: 'table', title: 'Water tables', qty: '2 tables', from: TABLES, where: 'One at the top of the band entrance ramp (water station), one at the field exit', by: FRI, note: `${TABLE_NOTE} The water coolers go out Saturday morning (task O1).`, at: [814, -218], back: TABLES_BACK },
  { id: 'T5', kind: 'table', title: 'Fan Favorite and Bake Sale tables', qty: '2 tables', from: TABLES, where: 'By the home concession stand', by: FRI, note: `${TABLE_NOTE} Use the concession-stand tables first.`, at: [448, -388], back: TABLES_BACK },
  { id: 'T6', kind: 'table', title: 'Split the Pot table', qty: '1 table', from: TABLES, where: 'Near the popcorn (under the home stand, outside the concession stand), in shade if you can', by: FRI, note: `${TABLE_NOTE} Use the concession-stand tables first.`, at: [509, -398], back: TABLES_BACK },
  { id: 'T7', kind: 'table', title: 'Trophy table', qty: '1 table', from: TABLES, where: 'On the field, home side at the 50', by: FRI, note: TABLE_NOTE, at: [600, -543], back: TABLES_BACK },
  { id: 'T8', kind: 'table', title: 'T-shirt vendor (NWD Ink): tables', qty: '2 tables', from: TABLES, where: 'By the admissions booth, near power', by: FRI, note: TABLE_NOTE, at: [452, -318], back: TABLES_BACK },
  { id: 'T9', kind: 'table', title: 'Saturday: put up any tables staged Friday', qty: 'Every table (and the canopy) left folded Friday night', from: 'Already staged where they go', where: 'Where each one was staged. Skip this if they all went up Friday.', by: -240, at: [784, -160],
    back: 'Nothing extra: each table’s own task brings it back' },
  // ---------------- A-frame signs: one task per frame (20 frames, 31 inserts), all Friday night. Photos of the real inserts (Nov 6, from Jarrett's
  // "A-Frame Sign Inserts" deck) in site/public/signs/
  { id: 'S1', kind: 'sign', photo: 'signs/trucks-buses-ab.jpg', title: 'TRUCKS & BUSES A & B', qty: '1 A-frame, both sides', from: FRAMES, where: 'Gate A on Belvo Rd (the west-most entrance), readable from both directions', by: FRI, at: [70, 352], back: SIGNS_BACK },
  { id: 'S2', kind: 'sign', photo: 'signs/trucks-buses-c.jpg', title: 'TRUCKS & BUSES C', qty: '1 A-frame, both sides', from: FRAMES, where: 'Gate C on Belvo Rd (the east entrance), readable from both directions', by: FRI, at: [1172, 368], back: SIGNS_BACK },
  { id: 'S3', kind: 'sign', photo: 'signs/spectator-parking.jpg', title: 'SPECTATOR PARKING', qty: '1 A-frame, both sides', from: FRAMES, where: 'Gate B, the main entrance on Belvo Rd', by: FRI, at: [412, 356], back: SIGNS_BACK },
  { id: 'S4', kind: 'sign', photo: 'signs/bus-parking.jpg', title: 'BUS PARKING', qty: '1 A-frame, both sides', from: FRAMES, where: 'Gate E, the bus lot entrance on Gebhart Church Rd', by: FRI, at: [1420, -1262], back: SIGNS_BACK },
  { id: 'S5', kind: 'sign', photo: 'signs/no-entry-exit-only.jpg', title: 'NO ENTRY / EXIT ONLY', qty: '1 A-frame, both sides', from: FRAMES, where: 'Gate D on Gebhart Church Rd', by: FRI, at: [1488, -236],
    note: 'Gate D still lets Hart County in (trucks about 11:40 AM, its buses right after; they park in the lane behind the school): the Gate D attendant handles that.', back: SIGNS_BACK },
  { id: 'S6', kind: 'sign', photo: 'signs/do-not-enter.jpg', title: 'DO NOT ENTER (1 of 3)', qty: '1 A-frame, one side', from: FRAMES, where: 'Band Alley’s west end, where it meets the Gate B drive (face the drive)', by: FRI, at: [600, -215], back: SIGNS_BACK },
  { id: 'S7', kind: 'sign', photo: 'signs/do-not-enter.jpg', title: 'DO NOT ENTER (2 of 3)', qty: '1 A-frame, one side', from: FRAMES, where: 'The Lot B truck exit where it meets the Gate B drive (face the drive)', by: FRI, at: [390, 158], back: SIGNS_BACK },
  { id: 'S8', kind: 'sign', photo: 'signs/do-not-enter.jpg', title: 'DO NOT ENTER (3 of 3)', qty: '1 A-frame, one side', from: FRAMES, where: 'The Belvo Rd entrance between Gates B and C (the old bus drop-off), facing Belvo', by: FRI, at: [806, 352],
    note: 'Saturday about 3:00 PM a Gate B gatekeeper moves it out of the way: from then the front drop-off lane (basketball, then our band’s parents) leaves through here.', back: SIGNS_BACK },
  { id: 'S9', kind: 'sign', photo: 'signs/warm-up-a.jpg', title: 'WARM UP A', qty: '1 A-frame, both sides', from: FRAMES, where: 'At Warm-up A', by: FRI, at: [545, 250], back: SIGNS_BACK },
  { id: 'S10', kind: 'sign', photo: 'signs/warm-up-b.jpg', title: 'WARM UP B', qty: '1 A-frame, both sides', from: FRAMES, where: 'At Warm-up B', by: FRI, at: [660, 290], back: SIGNS_BACK },
  { id: 'S11', kind: 'sign', photo: 'signs/warm-up-c.jpg', title: 'WARM UP C', qty: '1 A-frame, both sides', from: FRAMES, where: 'At Warm-up C', by: FRI, at: [1047, 289], back: SIGNS_BACK },
  { id: 'S12', kind: 'sign', photo: 'signs/volunteer-check-in.jpg', title: 'VOLUNTEER CHECK IN', qty: '1 A-frame, one side (back empty)', from: FRAMES, where: 'At the volunteer check-in table outside the band room', by: FRI, at: [784, -160], back: SIGNS_BACK },
  { id: 'S13', kind: 'sign', photo: 'signs/director-check-in.jpg', title: 'DIRECTOR CHECK IN (Lots A/B)', qty: '1 A-frame, one side (back empty)', from: FRAMES, where: 'At the Lot A/B director check-in table', by: FRI, at: [352, 178], back: SIGNS_BACK },
  { id: 'S14', kind: 'sign', photo: 'signs/director-check-in.jpg', title: 'DIRECTOR CHECK IN (Lot C)', qty: '1 A-frame, one side (back empty)', from: FRAMES, where: 'At the Lot C director check-in table', by: FRI, at: [1185, 25], back: SIGNS_BACK },
  { id: 'S15', kind: 'sign', photo: 'signs/director-hospitality.jpg', title: 'DIRECTOR HOSPITALITY (arrows)', qty: '1 A-frame, both sides pointing the same way', from: FRAMES, where: 'On the way to Hospitality: the school Commons, south-side entrance by the band room', by: FRI, at: [836, -54], back: SIGNS_BACK },
  { id: 'S16', kind: 'sign', photo: 'signs/admissions.jpg', title: 'ADMISSIONS', qty: '1 A-frame, one side', from: FRAMES, where: 'At the visitor ticket booth', by: FRI, at: [444, -296], back: SIGNS_BACK },
  { id: 'S17', kind: 'sign', photo: 'signs/bake-sale-fan-favorite.jpg', title: 'BAKE SALE & FAN FAVORITE (arrows)', qty: '1 A-frame, both sides pointing the same way', from: FRAMES, where: 'Pointing toward the home concession area', by: FRI, at: [452, -350], back: SIGNS_BACK },
  { id: 'S18', kind: 'sign', photo: 'signs/lot-full.jpg', title: 'LOT FULL / STREET PARKING ONLY', qty: '1 A-frame, both sides', from: FRAMES, where: 'Staged at Gate B, folded and out of sight. The Gate B gatekeepers put it out only when the spectator lot fills.', by: FRI, at: [442, 338], back: SIGNS_BACK },
  { id: 'S19', kind: 'sign', photo: 'signs/overflow-parking.jpg', title: 'OVERFLOW PARKING (1 of 2)', qty: '1 A-frame, both sides (arrows)', from: FRAMES, where: 'Staged by Gate E, toward the overflow grass. Out only if the spectator lot fills.', by: FRI, at: [1400, -1230], back: SIGNS_BACK },
  { id: 'S20', kind: 'sign', photo: 'signs/overflow-parking.jpg', title: 'OVERFLOW PARKING (2 of 2)', qty: '1 A-frame, both sides (arrows)', from: FRAMES, where: 'Staged at the overflow grass entrance (north of the bus lot entrance). Out only if needed.', by: FRI, at: [1300, -1215], back: SIGNS_BACK },
  // ---------------- cones and barricades (Friday night). Invitational-only tasks dropped for AA: the late-show entrance (C5) and the Lot A lane 4 strip (C9).
  { id: 'C1', kind: 'cone', only: 'setup', title: 'Barricades at the gates: check they’re in place', qty: 'The barricades already at the gates', from: 'Already in place at the gates', where: 'Each gate, as they’re normally set (ask Jarrett if one looks off)', by: FRI, at: [412, 340], back: 'Teardown: “Gate barricades: take them down”' },
  { id: 'C11', kind: 'cone', only: 'setup', title: 'Move one more barricade from Gate E to Gate D', qty: '1 barricade', from: 'Gate E (take one of the barricades there)', where: 'Gate D on Gebhart Church Rd, with the one already there, so the route in is better blocked. The Gate D attendant moves it for Hart County.', by: FRI, at: [1478, -232],
    note: 'At teardown it goes to the cage under the home stands with the other gate barricades.', back: 'Teardown: “Gate barricades: take them down”' },
  { id: 'C2', kind: 'cone', title: 'Block off Lot A (trucks only)', qty: 'Barricade or cones', from: CONES, where: 'Lot A’s entrances. Spectators never park here; the Gate A truck attendant lets trucks in.', by: FRI, at: [88, 280], back: CONES_BACK },
  { id: 'C3', kind: 'cone', title: 'Block off Lot C (trucks only)', qty: 'Barricade or cones', from: CONES, where: 'The Lot C drive in from Gate C. The parking crew opens it for each truck.', by: FRI, at: [1176, 300], back: CONES_BACK },
  { id: 'C4', kind: 'cone', title: 'Band Alley barricade', qty: '1 barricade', from: 'At the road', where: 'Band Alley at the Gate D end (the lane behind the school). The Gate D attendant moves it for Hart County (trucks about 11:40 AM).', by: FRI, at: [1450, -228], back: 'Leave it for the school' },
  { id: 'C6', kind: 'cone', title: 'Cone line between the trucks and the spectators (Lot B)', qty: 'A cone every ~20 ft, about 15 cones', from: CONES, where: 'Along the south edge of the Lot B truck bays (B11/B12, the long line on the map)', by: FRI, at: [236, 61], back: CONES_BACK },
  { id: 'C7', kind: 'cone', title: 'EXIT ONLY wedge (Lot B east end)', qty: 'Cones along the wedge', from: CONES, where: 'Lot B’s east end where trucks and buses leave: no cars in', by: FRI, at: [377, 127], back: CONES_BACK },
  { id: 'C8', kind: 'cone', title: 'Student crossing cones', qty: 'A few cones to mark the crossing', from: CONES, where: 'Where Lots A/B meet the Gate B lane (the student crossing; the traffic cop works here)', by: FRI, at: [404, 174], back: CONES_BACK },
  { id: 'C10', kind: 'cone', title: 'Stadium entrance ropes', qty: '4–6 ropes', from: 'The blue canvas bag in the cages (band room)', where: 'The home stand entrances (the spectator monitors hold people there while a band performs)', by: FRI, at: [550, -463], back: 'Back in the blue canvas bag, in the cages' },
  // ---------------- everything else
  { id: 'O2', kind: 'other', title: 'Field extension cord and yard markers', qty: 'Cord on the field; yard markers on both sides', from: 'Yard markers: the visitor admissions booth. Extension cord: ask Janelle (field manager).', where: 'The field', by: FRI, at: [670, -540], back: 'Yard markers to the visitor admissions booth; the cord back where it came from (ask Janelle)' },
  // Saturday morning (Jarrett, Nov 2): volunteer check-in gear and donuts, printouts, wristbands, then the water before the first band performs
  { id: 'O9', kind: 'other', title: 'Volunteer check-in gear out', qty: 'Everything staged for volunteer check-in', from: VCI, where: 'The volunteer check-in table outside the band room', by: -240, at: [784, -160], back: 'Back inside the band room' },
  { id: 'O10', kind: 'other', title: 'Donuts and coffee at volunteer check-in', qty: 'Donuts (and coffee)', from: 'Ask Jarrett', where: 'The volunteer check-in table', by: -240, at: [784, -160], note: 'Saturday morning only: no donuts Friday night.', back: 'Leftovers to Hospitality; boxes in the trash' },
  { id: 'O3', kind: 'other', title: 'Volunteer QR sign', qty: '1 printed sign (the same one for everyone)', from: `${VCI}; Jarrett has the printout`, where: 'At the volunteer check-in table, where people can scan it', by: -240, at: [784, -160], back: 'Back to Jarrett' },
  { id: 'O8', kind: 'other', title: 'Parking: printed lot map and gate list for each attendant', qty: 'One per parking volunteer: the page for the gate they work (Gate A: Lots A & B · Gate C: Lot C · Gate D: lane behind the school · Gate E: bus lot), with the schools due there and when',
    from: 'Jarrett has the printouts (printouts/lot_maps_print.pdf)', where: 'The volunteer check-in table (hand one out with each parking job)', by: -240, at: [784, -160], back: 'Back to Jarrett' },
  { id: 'O4', kind: 'other', title: 'Director check-in A/B: wristbands, schedules, band maps', qty: 'For each of the 18 schools checking in here: its wristbands (one per director and staff member), a printed logistics schedule and a band movement map',
    from: 'Jarrett (wristbands; printouts/director_checkin_schedule.pdf and printouts/band_map.pdf)', where: 'The Lot A/B director check-in table', by: -210, at: [352, 178], back: 'Leftover wristbands and printouts back to Jarrett' },
  { id: 'O5', kind: 'other', title: 'Director check-in C: wristbands, schedules, band maps', qty: 'For each of the 8 schools checking in here (Lot C and Hart County): its wristbands (one per director and staff member), a printed logistics schedule and a band movement map',
    from: 'Jarrett (wristbands; printouts/director_checkin_schedule.pdf and printouts/band_map.pdf)', where: 'The Lot C director check-in table', by: -210, at: [1185, 25], back: 'Leftover wristbands and printouts back to Jarrett' },
  { id: 'O6', kind: 'other', title: 'Shuttle: wristbands for the bus drivers', qty: 'A stack of wristbands (one per bus driver)', from: 'Ask Jarrett', where: 'In the shuttle golf cart, with the shuttle driver', by: -210, at: [1380, -1180], back: 'Leftover wristbands back to Jarrett' },
  { id: 'O1', kind: 'other', title: 'Water coolers for the bands', qty: '2 coolers per water table, filled; cups, 1 trash can; a hand stamp and ink pad (the water table stamps the students and field crew)', from: 'Coolers, cups and the trash can: band room (use the metal cart). Ice and water: the training room. Stamp: with the admissions booth stamps.', where: 'The water tables (top of the band entrance ramp, and the field exit)', by: -60, at: [814, -218],
    note: 'Filled and out by the time the first band comes to the stadium to perform (Monrovia’s water stop, about 9:00 AM).', back: 'Coolers to concessions; cups and the trash can back to the band room; the stamp back with the admissions booth stamps' },
  { id: 'O7', kind: 'other', title: 'Admission gate: hand stamp', qty: '1 hand stamp and ink pad (re-entry)', from: 'With the admissions booth stamps', where: 'The spectator entrance gate', by: -60, at: [452, -318], back: 'Back with the admissions booth stamps' },
  // Saturday morning additions (Jarrett, Nov 7): a chair at each director check-in and the water table; the door mullions out (master key)
  { id: 'O11', kind: 'other', title: 'Chair: director check-in A/B', qty: '1 chair', from: 'Ask Jarrett', where: 'The Lot A/B director check-in table (east end of the drive between Lots A and B)', by: -210, at: [352, 178], back: 'Back where it came from (ask Jarrett)' },
  { id: 'O12', kind: 'other', title: 'Chair: director check-in C', qty: '1 chair', from: 'Ask Jarrett', where: 'The Lot C director check-in table', by: -210, at: [1185, 25], back: 'Back where it came from (ask Jarrett)' },
  { id: 'O13', kind: 'other', title: 'Chair: water table', qty: '1 chair', from: 'Ask Jarrett', where: 'The water table at the top of the band entrance ramp', by: -60, at: [814, -218], back: 'Back where it came from (ask Jarrett)' },
  ...([['M1', 'Restroom & Hospitality entrance (toward Lot B)', 'The Restroom and Hospitality doors on the west side of the school, facing Lot B', [566, -26]],
       ['M2', 'Director Hospitality entrance', 'The Director Hospitality doors: the Commons, south-side entrance by the band room', [836, -54]],
       ['M3', 'Entrance by the Lot C director check-in', 'The school doors by the Lot C director check-in table', [1185, 25]]] as [string, string, string, Pt][]).map(([id, name, where, at]): SetupTask =>
    ({ id, kind: 'other', title: `Door mullion: ${name}`, qty: 'Take the center mullion out so the doors open wide (needs the master key)', from: 'The master key: ask Jarrett',
       where, by: -180, at, note: 'Keep the mullion just inside, out of the way, so it’s there for teardown.',
       back: 'Put the mullion back in the doorway and lock it with the master key' })),
  // teardown only (Jarrett, Nov 7): every white MAINT table back in the Athletics Hallway; there were 15 there before the show
  { id: 'T10', kind: 'table', only: 'teardown', title: 'MAINT tables: all back in the Athletics Hallway (15)', qty: 'Every white table with MAINT on its side', from: 'Wherever they were used (check the concession stand and the field too)',
    where: 'Anywhere on site', note: 'There were 15 in the Athletics Hallway before the show; count them and make it 15 again if we can. Tables without MAINT aren’t part of this.',
    back: 'Athletics Hallway, by the west-side restroom door', at: [560, -26] },
  // teardown only (Jarrett, Nov 6): the barricades at every lettered gate come down and go in the first cage under the home stands. It replaces
  // C1 and C11 on the teardown list (both setup only now; C11's extra barricade no longer goes back to Gate E)
  { id: 'C12', kind: 'cone', only: 'teardown', title: 'Gate barricades: take them down', qty: 'Every barricade at Gates A, B, C, D and E (including the extra one moved to Gate D)', from: 'Already at the gates',
    where: 'Gates A, B, C, D and E', note: 'Grab a Gator or someone with a pickup: there are several gates and they’re spread out. The Band Alley barricade stays for the school.',
    back: 'The first cage under the home stands, right by the popcorn vendor', at: [505, -402] },
];
/** the tasks on one list: everything, except a task meant only for the other one */
export const tasksFor = (phase: Phase) => TASKS.filter(t => !t.only || t.only === phase);
export const taskById = (id: string) => TASKS.find(t => t.id === id);
export type Phase = 'setup' | 'teardown';
export const TEARDOWN_FROM = 705;   // 9:45 PM, finals awards (AA): teardown list opens by default after this
export const taskState = (L: Live, phase: Phase, id: string) => L.tasks[`${phase}:${id}`];
export function progress(L: Live, phase: Phase) {
  const ts = tasksFor(phase); const st = ts.map(t => taskState(L, phase, t.id)); return { done: st.filter(x => x?.state === 'done').length, on: st.filter(x => x?.state === 'on').length, total: ts.length };
}
