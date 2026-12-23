"""MEPA Preview volunteer jobs -> ../app/volunteers.json.   .venv/bin/python events/2027-01-23-mepa-preview/pipeline/build_mepa_volunteers.py

DRAFT (Dec 22, 2026). The engine's build_volunteers.py needs a parking plan, and this show doesn't have one yet, so this writes
volunteers.json directly. Sources:
  - Meg's "MEPA Preview 2027" notes: the job list (Bus and Trailer Parking, Equipment Loading and Unloading, Admissions, Group
    Check In, Warm Up Timers, Performance Entrance, Performance Exit, Judges Hospitality Lead, Concessions, Set up night before,
    Clean Up same day), the tables, the simple concessions menu and the vendors.
  - The 2026 MEPA Information / How To, "Host Personnel Required by MEPA": how many people, when they start and stop, minimum
    age, and what each job does. Also who gets a walkie-talkie, wristbands and badges.
  - The 2025 after-action review (McPike): more people outside and inside while the bands load, arrow signs at the bus and truck
    gates, keep the egress lane clear.
  - Jarrett's map (app/mepa_map.json): the bus and truck flow. Meg's notes put buses and trailers in Lot C and the baseball
    fields instead: to settle with Meg (DECISIONS.md, Dec 21).
The Preview has no start time yet, so shifts are empty and each job says when it starts relative to the first performance.
© 2026 Short Guy Studios.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
APP = os.path.join(HERE, '..', 'app')
MAP = json.load(open(os.path.join(APP, 'mepa_map.json')))
PT = {p['name']: p['at'] for p in MAP['points']}
AREA = {a['name']: a['pts'] for a in MAP['areas']}


def pin(name, key=None):
    """a map dot from mepa_map.json (key = the full point name; name = the short label shown on the job's map)"""
    k = key or name
    hit = [n for n in PT if n.startswith(k)]
    assert len(hit) == 1, (k, hit)
    return {'name': name, 'pts': [PT[hit[0]]]}


def spot(name, at):
    """a spot that isn't a mepa_map.json point (site feet)"""
    return {'name': name, 'pts': [at]}


BAND_HALL = spot('Band Hall (performers in and out)', [760, -70])   # between the Band Room and the Main Gym (Meg: Performance Entrance and Exit)
GEAR_OUT = 'Radio, reflective vest, hand warmers, a printed map. Flashlight after dark. Dress for the weather.'
TBD = 'The Preview’s start time isn’t set yet.'

CONTACTS = [['Everything else', 'Meg and Janelle, show hosts']]
MOST_NEEDED = ['bus-trailer-parking', 'loading', 'admissions', 'concessions']
GROUPS = [
    {'id': 'outside', 'title': 'Buses, trailers and loading',
     'blurb': 'Outside all morning. Buses come in at Gate C and leave by Gate D; trucks and trailers come in at Gate D to the loading doors. Dress for the weather.'},
    {'id': 'performers', 'title': 'Check-in and the performers',
     'blurb': 'Each group from the moment it walks in to the moment it leaves the floor.'},
    {'id': 'stands', 'title': 'Admissions and concessions', 'blurb': 'Where the day pays for itself. Concessions are in the Commons this time (the stand isn’t open).'},
    {'id': 'hospitality', 'title': 'Judges’ hospitality', 'blurb': 'The judges and MEPA staff, in the Viking Conference Room.'},
    {'id': 'setup', 'title': 'Setup and cleanup',
     'blurb': 'Tables, signs, cords and curtains out the night before; the same list runs in reverse after the last performance. Your page is a checklist: pick a task, it says what to grab and where it goes, tap Done.'},
]


def role(id, group, title, count, pitch, duties, gear='', where=(), recruit=True, dayof=True, full=False, shifts=()):
    return {'id': id, 'group': group, 'title': title, 'count': count, 'recruit': recruit, 'dayof': dayof, 'pitch': pitch,
            'duties': duties, 'gear': gear, 'app': None, 'full': full, 'watch': False, 'shifts': [list(s) for s in shifts],
            'where': list(where), 'events': []}


ROLES = [
    # ---------------- outside
    role('bus-trailer-parking', 'outside', 'Bus and trailer parking', '4 to 10 (MEPA), in shifts',
         'Keep the buses and trucks moving. Buses come in at Gate C, drop the performers at the Performer Entrance and leave by Gate D. '
         'Buses that stay go around to Gate A and park in Lot A. Trucks and trailers come in at Gate D.',
         [f'Starts 2 hours before the first performance and ends when the last group has checked in. {TBD}',
          'Gate C (Belvo Rd): buses only. Send spectators back to Gate B, politely. In 2025 a lot of spectators tried the bus and truck gates.',
          'Gate D (S. Gebhart Church Rd): trucks and trailers in, buses out. Keep it clear for both.',
          'Buses that are staying: out Gate D, around to Gate A, and park in Lot A.',
          'Point each driver to group check-in, just inside the Performer Entrance. Bus driver wristbands come from there.',
          'Listen to the radio for where traffic is going.'],
         GEAR_OUT, [pin('Gate C', 'Gate C'), pin('Gate D', 'Gate D'), pin('Gate A', 'Gate A'), pin('Bus parking: Lot A', 'Bus parking: Lot A')]),
    role('loading', 'outside', 'Equipment loading and unloading', '2 to 3 (MEPA); while the bands load, 2 inside and 2 outside',
         'Help groups get their floors, props and equipment off the trucks, into the building in performance order, and back on the trucks after. '
         'Half inside, half outside.',
         [f'Starts 1½ hours before the first performance and ends 30 minutes after the last. {TBD}',
          'You need to be 18 or older and able to lift up to 60 lb.',
          'Trucks unload at the Prop/Equipment Entrance (the truck unload lane) and re-load at the Prop/Equipment/Tarp Exit (the re-load lane). Keep the egress lane clear the whole time.',
          'The truck area post has a cone and the EQUIP. DROP OFF sign.',
          'Send groups inside in performance order, and only as many as the staging hallway can hold. In 2025 the early groups (gear for several units at once) and the bands caused the most trouble inside.',
          'Doors: center posts out and cardboard over the gap, so anything that rolls gets through (32 inches wide or more).'],
         GEAR_OUT + ' Work gloves.',
         [pin('Truck area post', 'Truck Area post'), pin('Unload door', 'Prop/Equipment Entrance'), pin('Re-load door', 'Prop/Equipment/Tarp Exit')]),
    # ---------------- check-in and the performers
    role('group-checkin', 'performers', 'Group check-in', '2',
         'Be the friendly face of MEPA: greet each group as it arrives, check it in, and hand out its wristbands.',
         [f'Starts 2 hours before the first performance and ends when the last group has checked in. {TBD}',
          '15 or older, with at least one adult at the table.',
          'Each group gets performer wristbands (backside passes; plain or skin-tone) for every performer, 10 spectator wristbands for its staff and prop crew, and MEPA’s bus driver wristbands (those don’t count toward the 10).',
          'Put wristbands on tight enough that they can’t be slipped off and handed to someone else.',
          'One radio stays at this table.'],
         'Radio, the group list, wristbands, pens.', [pin('Group check-in', 'Group check-in'), pin('Performer Entrance', 'Performer Entrance')]),
    role('gym-entry', 'performers', 'Gym entry (wristband checker)', '1 per spectator entrance',
         'Check wristbands and badges at the doors into the performance area.',
         [f'Starts 1 hour before the first performance and ends after the last. {TBD}', '18 or older.',
          'Let in: this show’s spectator wristbands, MEPA badges (staff and board), judges’ MEPA or WGI badges, and a director’s pass for the person named on it only.',
          'MEPA’s accepted-badges sign is posted at each entrance, with this show’s wristband colors added.'],
         'The accepted-badges sign.', [pin('Main Gym', 'Main Gym'), pin('Spectator Entrance', 'Spectator Entrance')]),
    role('warmup-timer', 'performers', 'Warm-up timer', '2',
         'Time each group in its warm-up room and move it out on time, so the show stays on schedule.',
         [f'Starts 15 minutes before the first warm-up and ends after the last one. {TBD}', '18 or older.',
          'Color guard warms up in the Aux Gym (divider down: body on one side, equipment on the other).',
          'Winds and percussion: Warm Up A is the Aux Gym, Warm Up B is the Band Room.',
          'Bring a timer, or use your phone.'],
         'Timer or phone, the warm-up schedule.', [pin('Aux Gym', 'Auxiliary Gym'), pin('Band Room', 'Band Room')]),
    role('perf-entrance', 'performers', 'Performance entrance', '1',
         'Meet each group as it lines up to go on the floor, and check badges and wristbands for everyone going in.',
         [f'Starts 15 minutes before the first performance and ends after the last. {TBD}', '18 or older.',
          'You stand OUTSIDE the performance area, in the Band Hall.', 'Everyone going in needs a performer wristband or an accepted badge.'],
         'The performance schedule.', [BAND_HALL]),
    role('perf-exit', 'performers', 'Performance exit', '1',
         'Help each group off the floor and out of the gym after it performs.',
         [f'Starts 15 minutes before the first performance and ends after the last. {TBD}', '15 or older.',
          'You stand INSIDE the performance area, at the exit.', 'Props and equipment go out through the Prop/Equipment/Tarp Exit to the re-load lane.'],
         '', [BAND_HALL, pin('Re-load door', 'Prop/Equipment/Tarp Exit')]),
    # ---------------- admissions and concessions
    role('admissions', 'stands', 'Admissions', '3 to 5',
         'Sell spectator admission and put on the wristbands (or the hand stamp).',
         [f'Starts 1½ hours before the first performance and ends after the last. {TBD}', '15 or older, with at least one adult at the table.',
          'MEPA sets the prices; the cash box and card readers come from the treasurer, set up with the spectator prices.',
          'Wristbands tight enough that they can’t be slipped off and passed on.'],
         'Cash box, card reader, wristbands or stamp.', [pin('Spectator Entrance', 'Spectator Entrance')]),
    role('concessions', 'stands', 'Concessions', 'To confirm, in shifts',
         'Run concessions in the Commons (the concession stand isn’t open for the Preview).',
         ['Simple menu (Meg): hot dogs, pretzels, candy, water, soda, fruit cups, chips, cookies. Parents may donate most of it.',
          'Pepsi products only: MHS is a Pepsi school, donations included.',
          'Check the Commons outlets before plugging in a warmer: in 2026 the concession stand’s other outlets kept tripping the breakers.',
          'Tablets are set up with the concession prices. One radio stays here.'],
         'Radio, tablet, cash box.', [pin('Commons', 'Commons')]),
    # ---------------- hospitality
    role('hospitality-lead', 'hospitality', 'Judges’ hospitality lead', '1 (Amanda)',
         'Look after the judges and MEPA staff: keep food and drinks stocked in the hospitality room.',
         ['The Viking Conference Room is private: judges and MEPA staff only.',
          'Coffee and tea in the morning; plenty of bottled water; soft drinks, especially Diet Coke; sparkling water.',
          'Lunch and dinner (2026 How-To): soups, salads, sandwiches, crock-pot dishes, desserts. One staff member is vegetarian and many avoid red meat.'],
         '', [pin('Hospitality (VCR)', 'Hospitality')], full=True),
    role('judge-driver', 'hospitality', 'Judge driver', '1 to 2, only if MEPA asks',
         'Drive judges between the hotel and the school on show day. MEPA sends the list of rides 2 to 3 weeks before the show.',
         ['18 or older, with a clean, reliable vehicle and a cell phone.',
          'MEPA’s hotels have airport shuttles, so this is only for show day. A judge can take a ride share instead and we pay them back at the show.'],
         '', recruit=True, dayof=False),
    # ---------------- setup and cleanup
    role('setup-crew', 'setup', 'Setup and cleanup crew', 'To confirm',
         'Tables, signs, cords, window paper and the hallway curtains the night before; walkie-talkies, wristbands and cash the morning of. '
         'After the last performance, the same list in reverse.',
         [], 'Work gloves.', shifts=[(-960, -780, 'the night before (to confirm)')]),
]

out = {'sug': None, 'contacts': CONTACTS, 'mostNeeded': MOST_NEEDED, 'groups': GROUPS, 'roles': ROLES}
assert {r['group'] for r in ROLES} <= {g['id'] for g in GROUPS}
with open(os.path.join(APP, 'volunteers.json'), 'w') as f:
    json.dump(out, f, ensure_ascii=False)
print(f'{len(ROLES)} jobs in {len(GROUPS)} groups -> app/volunteers.json')
