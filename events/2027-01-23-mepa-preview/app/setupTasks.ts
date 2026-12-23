// MEPA Preview setup / teardown checklist: one person per task, and the same list runs in reverse for teardown. DRAFT (Dec 21), from
// Meg's "MEPA Preview 2027" notes (tables, chairs, signs, outlets, salt; "Set up night before", "Clean up same day") and the 2026 MEPA
// Information / How To (tabulation and sound tables, 10-gauge cords, window paper, door posts, hallway curtains). Meg's notes don't
// say where things are stored or exactly where each goes: those spots are marked "to confirm". Times are minutes after 10:00 AM on
// the event day (8:00 AM = -120; 6:00 PM the night before = -960). `at` = map dot in site feet (app/mepa_map.json points).
// © 2026 Short Guy Studios.
import type { Day, SetupTask, TaskKind } from '@internal/lib/setup';
import type { Pt } from '@site/lib/site';

/** setup the night before starts here (6:00 PM, to confirm: in 2026 the Aux Gym was free from 7:00 PM, after Hall of Fame night) and is due by FRI (9:00 PM) */
export const FRI_START = -960, FRI = -780;
/** Saturday-morning tasks are due by 9:00 AM (to confirm against the Preview's doors-open time) */
const SAT = -60;
/** before this the checklist is a practice run: taps stay on the phone */
export const PRACTICE_UNTIL = FRI_START - 60;
export const DAYS: Day[] = [
  { id: 'fri', title: 'The night before', sub: 'Tables, chairs, signs, cords, window paper and the hallway curtains.' },
  { id: 'sat', title: 'The morning of', sub: 'Walkie-talkies, wristbands, cash boxes and tablets, salt if it snowed, then a last walk-through.' }];
export const SETUP_WHEN = 'The night before, then the morning of', TEARDOWN_WHEN = 'Same day, after the last performance';
export const NIGHT_BEFORE_STEPS: string[] = ['Come in the door by the band room.',
  'Open the setup checklist and pick a task that isn’t taken. Each task says where to get it and where it goes.'];
export const SETUP_PREVIEW = 'The whole list, so you can see it ahead of time. Most of it goes out the night before; walkie-talkies, wristbands, cash and anything that can’t sit out overnight go out the morning of. On the day, pick one in the checklist and tap “I’m on it” so nobody doubles up.';
export const TASK_KINDS: { id: TaskKind; title: string }[] = [
  { id: 'table', title: 'Tables and chairs' }, { id: 'sign', title: 'Signs' }, { id: 'cone', title: 'Cones and barricades' }, { id: 'other', title: 'Everything else' }];

// where things are (map dots, site feet: app/mepa_map.json)
const P: Record<string, Pt> = { spectator: [571, -19], checkin: [1152, 32], performer: [1176, 20], vcr: [693, 15], gym: [709, -54], aux: [606, 74],
  band: [806, -88], commons: [911, 77], staging: [831, 7], equipIn: [996, -47], equipOut: [795, -148], truckPost: [1001, -152],
  gateA: [70, 356], gateB: [412, 363], gateC: [1172, 374], gateD: [1491, -236], lotC: [1365, 0] };
const TABLES = 'The 20 tables the athletic department sets out for MEPA (2026: Jason Shade). Where they’re staged: to confirm.';
const TABLES_BACK = 'Back where the athletic department staged them (to confirm)';
const SIGNS = 'MEPA signs and A-frames: to confirm where they’re kept (2026: new laminated signs, A-frames and cones from the school).';
const SIGNS_BACK = 'Back with the MEPA signs (to confirm where)';
/** every sign's spot is a proposal (Dec 22) from Meg's sign list, the 2026 Running Record and the 2025 after-action review */
const SPOT = 'Proposed spot: to confirm with Meg.';

export const TASKS: SetupTask[] = [
  // ---------------- tables and chairs (Meg's counts)
  { id: 'T1', kind: 'table', title: 'Spectator admission', qty: '2-3 tables, 4 chairs', from: TABLES, where: 'At the Spectator Entrance', by: FRI, at: P.spectator, back: TABLES_BACK },
  { id: 'T2', kind: 'table', title: 'Group check-in', qty: '1 table, 2 chairs', from: TABLES, where: 'Group check-in, by the Performer Entrance', by: FRI, at: P.checkin, back: TABLES_BACK },
  { id: 'T3', kind: 'table', title: 'Judges’ hospitality (VCR)', qty: '3-4 tables, 6 chairs', from: TABLES, where: 'The Viking Conference Room. Private: judges and MEPA staff only.', by: FRI, at: P.vcr, back: TABLES_BACK },
  { id: 'T4', kind: 'table', title: 'MEPA tabulation', qty: '3 tables, 6 chairs', from: TABLES, where: 'Main Gym, at the top of the seating on the track (2026 How-To)', by: FRI, at: P.gym,
    note: 'Needs power close by: use a 10-gauge cord, not a power strip.', back: TABLES_BACK },
  { id: 'T5', kind: 'table', title: 'Sound table', qty: '2 tables, 2 chairs', from: TABLES, where: 'Main Gym floor, near the main gym entrance (2026 How-To)', by: FRI, at: [690, -40], back: TABLES_BACK },
  { id: 'T6', kind: 'table', title: 'Concessions in the Commons', qty: 'Tables: to confirm (the concession stand used 8)', from: TABLES, where: 'The Commons (the concession stand isn’t available for the Preview)', by: FRI, at: P.commons,
    note: 'Pepsi products only (MHS is a Pepsi school). Cords: in 2026 the concession stand’s cord had to run to the nurse’s office because other outlets trip the breakers; check the Commons outlets.', back: TABLES_BACK },
  { id: 'T7', kind: 'table', title: 'Vendor tables (GuardMom Life)', qty: '2 tables', from: TABLES, where: 'To confirm (the Show used the hallway from Student Services to the Commons)', by: FRI, at: [1000, 60], back: TABLES_BACK },
  // ---------------- signs (Meg's list, plus the 2026 performer and equipment signs)
  { id: 'S1', kind: 'sign', title: 'SPECTATOR PARKING', qty: '1 A-frame', from: SIGNS, where: 'Gate B on Belvo Rd', by: FRI, at: P.gateB, note: SPOT, back: SIGNS_BACK },
  { id: 'S2', kind: 'sign', title: 'BUS ENTRANCE', qty: '1 A-frame', from: SIGNS, where: 'Gate C on Belvo Rd', by: FRI, at: P.gateC, note: SPOT, back: SIGNS_BACK },
  { id: 'S3', kind: 'sign', title: 'EQUIPMENT ENTRANCE / EQUIPMENT ONLY, NO BUSES', qty: '1 A-frame, both sides', from: SIGNS, where: 'Gate D on S. Gebhart Church Rd', by: FRI, at: P.gateD, note: SPOT, back: SIGNS_BACK },
  { id: 'S4', kind: 'sign', title: 'BUS / TRAILER PARKING', qty: '1 A-frame', from: SIGNS, where: 'Gate A on Belvo Rd (buses that stay) and Lot C (trailers): to confirm', by: FRI, at: P.gateA, note: SPOT, back: SIGNS_BACK },
  { id: 'S5', kind: 'sign', title: 'EQUIP. DROP OFF', qty: '1 A-frame and a cone', from: SIGNS, where: 'The truck area post, at the equipment drop-off', by: FRI, at: P.truckPost, note: SPOT, back: SIGNS_BACK },
  { id: 'S6', kind: 'sign', title: 'WARM UP A / WARM UP B', qty: '2 signs', from: SIGNS, where: 'Aux Gym (A) and the Band Room (B)', by: FRI, at: P.aux, note: SPOT, back: SIGNS_BACK },
  { id: 'S7', kind: 'sign', title: 'JUDGES HOSPITALITY', qty: '1 sign', from: SIGNS, where: 'Outside the Viking Conference Room', by: FRI, at: P.vcr, note: SPOT, back: SIGNS_BACK },
  { id: 'S8', kind: 'sign', title: 'CONCESSIONS', qty: '1-2 signs', from: SIGNS, where: 'Pointing to the Commons from the Spectator Entrance', by: FRI, at: P.commons, note: SPOT, back: SIGNS_BACK },
  { id: 'S9', kind: 'sign', title: 'PERFORMERS ONLY / PERFORMERS ENTRANCE ONLY', qty: 'The 2026 signs with arrows', from: SIGNS, where: 'The Performer Entrance and the performer hallways', by: FRI, at: P.performer, note: SPOT, back: SIGNS_BACK },
  { id: 'S10', kind: 'sign', title: 'PROPS & EQUIPMENT ONLY', qty: 'The 2026 signs', from: SIGNS, where: 'The equipment entrance and exit doors', by: FRI, at: P.equipIn, note: SPOT, back: SIGNS_BACK },
  { id: 'S11', kind: 'sign', title: 'Accepted badges and wristbands', qty: 'MEPA’s printed sign, one per entrance', from: 'MEPA sends it before the show; add this show’s wristband colors', where: 'Every entrance to the performance area', by: SAT, at: P.gym, note: SPOT, back: 'Recycle' },
  // proposed (Dec 22): the gate signs the 2025 review asked for, the hallway redirect, restrooms, the Band Hall
  { id: 'S12', kind: 'sign', title: 'BUSES ONLY / SPECTATORS ← GATE B', qty: '1 A-frame, both sides', from: SIGNS, where: 'Gate C on Belvo Rd. In 2025 many spectators tried to pull into the bus and truck gates.', by: FRI, at: [1150, 382], note: SPOT, back: SIGNS_BACK },
  { id: 'S13', kind: 'sign', title: 'TRUCKS ONLY / SPECTATORS: GATE B', qty: '1 A-frame, both sides', from: SIGNS, where: 'Gate D on S. Gebhart Church Rd, next to S3', by: FRI, at: [1503, -250], note: SPOT, back: SIGNS_BACK },
  { id: 'S14', kind: 'sign', title: 'SPECTATORS: GATE B · BUSES: GATE C · EQUIPMENT: GATE D', qty: '1 A-frame', from: SIGNS, where: 'The corner of Belvo Rd and S. Gebhart Church Rd (the 2025 review asked for direction signs on the corner). Gates B and C are left along Belvo Rd; Gate D is up S. Gebhart Church Rd.', by: FRI, at: [1500, 372], note: SPOT, back: SIGNS_BACK },
  { id: 'S15', kind: 'sign', title: 'SPECTATORS THIS WAY →', qty: '2 signs, on band stands', from: SIGNS, where: 'At the curtained hallway (O3), turning spectators toward the Commons and the gym', by: FRI, at: [870, 30], note: SPOT, back: SIGNS_BACK },
  { id: 'S16', kind: 'sign', title: 'RESTROOMS →', qty: '2 signs', from: SIGNS, where: 'Inside the Spectator Entrance and in the Commons, pointing to the Student Services and Commons restrooms', by: FRI, at: [600, 0], note: SPOT, back: SIGNS_BACK },
  { id: 'S17', kind: 'sign', title: 'PERFORMERS ONLY (performance entrance and exit)', qty: '1-2 signs', from: SIGNS, where: 'The Band Hall doors into the Main Gym', by: FRI, at: [760, -70], note: SPOT, back: SIGNS_BACK },
  // ---------------- cones and barricades
  { id: 'C1', kind: 'cone', title: 'Gate D: barricades', qty: 'Barricades', from: 'To confirm', where: 'Gate D on S. Gebhart Church Rd: trucks in, buses out. Staffed all morning.', by: FRI, at: P.gateD, back: 'To confirm' },
  { id: 'C2', kind: 'cone', title: 'Gate C: barricade', qty: '1 barricade', from: 'To confirm', where: 'Gate C on Belvo Rd (buses in)', by: FRI, at: P.gateC, back: 'To confirm' },
  { id: 'C3', kind: 'cone', title: 'Parking lot cones and A-frames', qty: 'Cones (school’s; 2026: confirmed with Jason)', from: 'To confirm', where: 'Truck unload and re-load lanes; keep the egress lane clear', by: FRI, at: [960, -150], back: 'To confirm' },
  // ---------------- everything else (2026 How-To and Meg's notes)
  { id: 'O1', kind: 'other', title: 'Main Gym windows: cover them', qty: 'Paper and tape', from: 'To confirm', where: 'Main Gym. Tape the paper on the INSIDE of the gym, so people can’t peel it back.', by: FRI, at: P.gym, back: 'Take it down and recycle it' },
  { id: 'O2', kind: 'other', title: 'Double doors: center posts out, cardboard down', qty: 'Cardboard', from: 'To confirm', where: 'The band-room-side Main Gym doors, the Aux Gym doors, and the prop/equipment doors. Cardboard over the gap the post leaves, for anything that rolls.', by: FRI, at: P.equipIn,
    note: 'Every path for percussion equipment must be at least 32 inches wide (MEPA).', back: 'Posts back in; recycle the cardboard' },
  { id: 'O3', kind: 'other', title: 'Hallway curtains', qty: 'The borrowed curtains, band stands, signs', from: 'Borrowed (2026: from Laura)', where: 'Block the hallway so spectators go around; band stands and signs to redirect people', by: FRI, at: P.staging, back: 'Return the curtains' },
  { id: 'O4', kind: 'other', title: 'Aux Gym: divider down', qty: 'The gym divider', from: 'Already there', where: 'Aux Gym split in half for guard body and equipment warm-up', by: FRI, at: P.aux, back: 'Divider up' },
  { id: 'O5', kind: 'other', title: 'Floor power: front and back', qty: '2 x 50 ft 10-gauge, 20 amp cords (bought 2025)', from: 'To confirm', where: 'One at the front edge and one at the back edge of the performance floor, on separate circuits if you can. No power strips. Check the outlets work.', by: FRI, at: P.gym, back: 'To confirm' },
  { id: 'O6', kind: 'other', title: 'Extension cords on hand', qty: 'Spare cords', from: 'To confirm', where: 'Main Gym and Aux Gym, for vendors and tables that need power', by: FRI, at: P.aux, back: 'To confirm' },
  { id: 'O7', kind: 'other', title: 'MEPA tarp and sound box', qty: 'Tarp and sound box', from: 'Comes on a trailer (2026: the A Guard trailer driver brought them)', where: 'Main Gym', by: FRI, at: P.gym, back: 'Back on the trailer' },
  { id: 'O8', kind: 'other', only: 'setup', title: 'Walkie-talkies', qty: 'About 20 (2026)', from: 'The athletic department, the morning of', where: 'MEPA (3-5), parking (3-5), group check-in, show hosts (2), treasurer, concessions', by: SAT, at: P.checkin, back: 'Teardown: back to the athletic department' },
  { id: 'O9', kind: 'other', title: 'Wristbands', qty: 'Spectator and performer wristbands, bus driver wristbands (from MEPA)', from: 'To confirm', where: 'Group check-in and spectator admission', by: SAT, at: P.checkin, back: 'Leftovers back in the box' },
  { id: 'O10', kind: 'other', title: 'Cash and tablets', qty: 'Cash boxes; card readers set up with spectator and concession prices', from: 'Treasurer', where: 'Spectator admission and concessions', by: SAT, at: P.spectator, back: 'Back to the treasurer' },
  { id: 'O11', kind: 'other', title: 'Guest Wi-Fi password', qty: 'The password, on a card', from: 'The school', where: 'Admissions, concessions and MEPA tabulation (MEPA brings its own hotspot)', by: SAT, at: P.spectator, back: 'Nothing' },
  { id: 'O12', kind: 'other', title: 'Snow shovels, salt and hand warmers', qty: 'Shovels, salt, hand warmers', from: 'To confirm', where: 'Entrances and the truck and bus lanes, if it snowed. Hand warmers for the outside crews.', by: SAT, at: P.performer, back: 'To confirm' },
  { id: 'O13', kind: 'other', only: 'setup', title: 'Outside lights in the loading area', qty: 'Ask maintenance', from: 'Maintenance (asked in 2026 after injuries and broken equipment in the dark)', where: 'The truck unload and re-load area', by: SAT, at: P.truckPost, back: 'Nothing' },
];
/** after this the teardown list opens by default (minutes after 10:00: 600 = 8:00 PM; to confirm against the schedule) */
export const TEARDOWN_FROM = 600;
