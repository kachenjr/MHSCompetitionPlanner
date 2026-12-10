# Miamisburg Invitational site flow — decisions and current state (as of Oct 17, 2026)

Read this first in any new session. It is the plan the model in gen.py currently encodes.

## Schedule facts
- 21 visiting bands + Lakota West (one group: 2 semis, 6 buses; arrives ~3:00 PM for a 4:15 exhibition, competes at 8:10).
- Check-ins every 15 min; 45-min warm-ups rotating A/B/C; awards 4:30 (A/AA) and 8:45 (AAA/AAAA/AAAAA), each ~20 min.
- Brookville and John Hardin swapped schedule slots (Brookville 3:40 / Warm Up C, John Hardin 3:55 / Warm Up A). Vehicles stay with the band.
- Vehicles per band: data/transportation.csv.

## Lots and who goes where
- Lot A (Belvo side, 4 lanes on the striping): the 8 Class A/AA bands (box trucks, trailers; Franklin's semi) in bays A1-A8, first band into a row takes the EAST bay.
  After ~5:20 Lot A is empty; Lebanon (5:25) and Olentangy (5:40) take its east bays (LA1/LA2).
- Lot B: bus pull-through on the old edge stall row (y 162-180), kids' aisle below it, Line 1 module holds four bands:
  Piqua (B2, east) / Fairborn (B1, west) on the north row, John Hardin (B4) / Waynesville (B3) on the south row; staging = the 25-ft aisle south of Line 1.
  Bays are 105 ft so x 300-395 stays open as the EGRESS WEDGE to the gap between the handicap stalls and Lot A; every Lot B truck exits through the gap to Gate B.
  Line 2 north row coned (faces the staging aisle); spectators from Line 2 south row down (~480 + 60 handicap).
- Lot C: four angled 2-line bays on the bus striping (C2 Colerain, C3 Madison, C4 Brookville, C5 Carroll, south to north) with a 1-line egress strip between.
  Truck noses 28 ft off the SW curb (the painted bus-line start); the 28-ft strip along the SW sidewalk is the BUS LANE (buses curve in front of the trucks, never behind).
  Trucks enter from the NE aisle, back into their egress strip to turn, exit south to Gate D. Lot C traffic may exit east to Gebhart.
- No Traffic lane (one-way west past the building, 10 MPH): Lakota West's 2 semis (south side, x 1150-1330) + their 6 buses behind (x 900-1125);
  Kings' semi north side at x 1300 (buses drop west of it); West Carrollton's box truck south side at x 1448 (east of the Lot C exit mouth, clear of Gate D).
- Bus lot (gravel, Gate E): single row of 38 reverse-angle bays, fill from the east; peak 30. Nobody backs up anywhere else except Lot C trucks into their strip.
- Exit Only row (one-way NE to Belvo, beside Warm Up A/B): slots E1-E9 along the south curb. Early Lot A bands' 9 buses (National Trail, Grant County, Alter,
  Grove City, Franklin) park there after dropping; after they leave (~5:05) Lebanon's and Olentangy's buses park there (arriving via Gate B).

## Bus rules
- Trucks go in before buses, everywhere. Convoys: lead bus pulls to the far end, the rest queue behind.
- Drop-off is always at the trucks: Lot A buses use Lot A's own painted aisles; Lot B buses use the pull-through; Lot C buses use the SW bus lane; lane bands drop beside their truck.
- After awards: bands whose buses are in the bus lot WALK there (director's call). Bands whose buses are on the E row or in the lane board there.
- Buses leave campus from the bus lot via Gate E; from the E row onto Belvo; from the lane west -> diagonal -> Gate B.

## Band movement
- Lot -> warm-up -> Band Entrance (north end) -> field; after the show the band EXITS THE WAY IT CAME and retraces to its trucks; 15 min unloading; then to the visitor stands (east side) until awards.
- Props: parents move them from the trucks to Prop Staging Area 1 (Lot A/B bands) or Area 2 (Lot C/lane bands) ~15 min before performance, onto the field, and back the way they came.
- The last three bands (Lebanon, Olentangy, Lakota West) still have instruments at awards and go to trucks first.

## Crossing guards / sensitive spots
- Gate B drive at the gap (bands to/from Warm Up A/B, trucks exiting, spectators).
- Band Entrance threshold on the lane (bands in and out + pit crews, all day).
- Lot C entrance drive (bands walking out vs trucks coming in).
- Lot A handoff ~5:20 (Mason County's truck leaves 5:19, Lebanon's arrives 5:20).

## Open items
- Sidewalk and crossing paths in the KML (name paths `Sidewalk - ...`, placemarks `Crossing - ...`); band routes will snap to them.
- Redrawn band paths to follow terrain.
- Spectator car traffic is not modeled yet (Spectator Entrance Path exists in the KML).
- Volunteer one-pager per lot; band-facing site with per-band pages (bandmaps.py is the first cut).
- Parking-staff check-in app (bay status from three events per vehicle).

## Concept under evaluation (Oct 18) — NOT in gen.py yet
Sketches and working files: `../concepts/` (two_row_*.png are current; concept_trucks_on_full_rows.png and one_row_* are superseded).
- Goal: separate spectators from students/props. Lot A becomes spectator parking (119); main-lot north rows (edge row, Lines 1-3) become spectators.
- Trucks move to the two full-length rows (Spectator Line 1 = "Row 1", Spectator Line 2 = "Row 2"). Stripes are paint only, so bays ignore them.
  Bays are 20 ft wide, laid lengthwise, nose east; trucks pull forward out the east end, turn left up the drive to Gate B. East end = first to leave.
- Row 1 = early-show bands (A/AA), vehicles + 50 ft of work space each: N side National Trail, Grant County, Alter, Franklin; S side Grove City Christian, Butler, Taylor, Mason County.
  Early trucks leave ~5:15 (Jarrett's estimate), modeled 5:15-5:26 at 90 s. DECIDED: only Row 1's NORTH side (KML 'Lot B - Lane 5' north, 47 stalls) opens to evening spectators from ~5:28;
  the south side stays coned as work space for the Row 2 north bands across the middle aisle.
- Row 2 = late-show bands, vehicles + 65 ft: N side John Hardin, Waynesville, Piqua; S side Fairborn, Lebanon, Olentangy. Coned until 4:30.
- Late bands arrive ~40 min before their warm-up start (JH 4:30, Waynesville 4:45, Piqua 5:30, Fairborn 5:45, Lebanon 6:15, Olentangy 6:30; Brookville 4:15, Carroll 5:00, Kings 6:00).
- Movable sign at the top of the Gate B drive (south of the gap, before the lane into Warm Up A/B): handicap, trucks, buses, bands through; no spectator cars below it.
- Band director: ALL bus parking in the bus lot.
- DECIDED bus drop: buses enter Gate B, turn LEFT into the Exit Only row, drop at the curb in front of Warm Up A/B, continue out the Exit Only row to Belvo,
  then Belvo east -> Gebhart south -> Gate E (bus lot). Kids follow 'Main Sidewalk Around School' south, past the movable sign, then cross to their trucks.
  (Rejected: dropping at the bottom of the drive — buses would have to leave via the back lot or the handicap aisle to Gate A.)
- Bus lot check (transport-sheet counts, all buses in the lot): peak 38 of 38 around 6:40 PM — zero spare; Grass Overflow is the fallback.
- Known data fix for when this goes into gen.py: transport sheet has Brookville 3, Waynesville 3, Olentangy 5 buses (gen.py has 2/2/4).
- New KML (Oct 18): data/Detailed_Competition_Parking_Planner.kml — lane centerlines with Jarrett's stall counts, redrawn Warm Up A/B/C, separate Lot A/B -> Warm Up A/B paths,
  Main Sidewalk Around School, field entry/exit options, Next Band Staging, prop staging paths. It does NOT contain the bus lot, lane, Lot C bays, stands, roads etc.,
  so the model should merge it with data/kml.json (old KML) rather than replace it. KML 'Lot B - Lane 5' = Row 1 (Spectator Line 1), 'Lane 6' = Row 2 (Spectator Line 2).
- KML v2 (Oct 18): data/Detailed_Competition_Parking_Planner_2.kml supersedes v1 (same geometry, plus 'South Lot Plan' features = this concept):
  'Path from warm up A, B, and C to performance', 'Path back to Lot B' (field -> middle aisle of Lanes 5/6 from the east), 'Do Not Enter, Moveable' (sign at ~(458,89),
  just south of the Exit Only branch, so dropping buses never pass it), 'Spectator Path from Parking to Spectator Stand' (spectators may join anywhere in the lot).
  The old-plan paths are now suffixed '- North Lot Plan'. Lane 6 = 51 stalls EACH side. Lot A lanes sum to 110 (Jarrett earlier said 119 — unresolved).
- Lot C concept (sliced from 'Lot C - Usable Space'): five 20-ft lanes along the lot axis, L1 west .. L5 east (usable ~205/209/212/216/156 ft), trucks nose south,
  fill from the south end, pull forward out the SE edge to the Lot C exit -> Gate D. Same bay rule (vehicles + 50 ft early / + 65 ft late).
  L1 Madison then West Carrollton*, L2 Colerain, L3 Brookville, L4 Carroll, L5 Kings*  (* = moved out of the lane behind the school; optional).
  Late bands go in the east lanes nearest the entrance so they never drive past early bands' work space. Lakota West's 2 semis stay in the lane.
- Prior parking crew's deck: ../reference/Truck_Lots_with_Capacity.pptx. It is the basis of the NORTH LOT PLAN (current gen.py + KML '- North Lot Plan' features).
  One band per full-length lane, stripes ignored: Lot A 120 x 210 ft split into 4-7 lanes (optimal 5 x 24 ft), Lot B 95-114 x 210 ft with bus pull-through on top and
  egress wedge east (optimal 5 x 19 ft), Lot C angled 28 x 84 ft bays + bus pull-through + optional 20 x 300 ft lane C1 on the entrance road.
  Capacity scale: 15 groups optimal (5/5/5), 17 comfortable, 19 tight (lose 32 spots, Lot B config 2), 21 absolute max. Spectators: config 1 = 354 + 50 handicap, config 2 = 322.
  Footprint check vs the South Lot Plan: deck optimal ~24 x 210 = ~5,000 sq ft per band; South plan bays are 20 ft x 76-168 ft (1,500-3,400 sq ft) plus the 24-ft aisle beside them.
- Jarrett prefers the straight-lane Lot C slicing (trucks in from the north, pull forward out) over the angled bays the crew normally used.
- The simulation should carry TWO scenarios: North Lot Plan (current) and South Lot Plan (this concept), compared at the same times.
- Vehicle sizes (confirmed by Jarrett, Oct 18): semi = 72 ft total including the cab (what gen.py/template already use), box truck 26 ft, pickup + trailer ~44 ft.
  South plan bays therefore stay as first drawn: Row 1 vehicles + 50 ft (N: National Trail, Grant County, Alter, Franklin; S: Grove City Christian, Butler, Taylor, Mason County),
  Row 2 vehicles + 65 ft (N: John Hardin, Waynesville, Piqua; S: Fairborn, Lebanon, Olentangy). Kings -> Lot C L5.
- Schedule is deliberately small-bands-early: A/AA bands are done and out before the AAA+ bands arrive.
- Lakota West (show band + football band, the biggest crew) all arrive together ~1 hour before the 4:30 awards (~3:30, gen.py has 3:00). Football band plays an
  exhibition before awards; many of those kids are also in the show band (8:10). Their 2 semis park on the SOUTH side of the lane behind the school, from Gate D
  heading west toward the field (as gen.py already does); 6 buses.

## South Lot Plan simulation (built Oct 18)
- gen_south.py -> out/anim_south.json (South Lot Plan; gen.py/out/anim.json stay the North Lot Plan, unchanged).
  build_compare.py runs both generators + audit2.py and writes out/miamisburg_site_flow_compare.html (plan selector in the controls). Published as a claude.ai artifact ("Site Flow Comparison"); republish after each rebuild.
- NOTE for sessions: device_commit_files can silently write a stale copy when re-using the same staged filename — verify with md5sum on the device after committing.
- audit2.py = stricter audit (real footprints every 2 s, ignores public-road passing, reports moving-vehicle-within-12-ft-of-a-walking-band by place). Use it for both plans.
  First run: South 0 vehicle overlaps, 4 student/vehicle close passes (all Lakota West's buses leaving up the Gate B drive ~3:30 while Mason County walks to the field);
  North 23 overlaps (Exit Only row bus spacing, lane jam 5:13-5:17, Lot C exit vs W. Carrollton box). Bus lot: South peaks 38/38 at ~6:43 (zero spare), North 30.
- Model choices in gen_south.py (change here if the plan changes): Row 1 bays = vehicles + 48 ft (north-side fronts held ~15 ft off the drive, so 48 not 50), Row 2 + 65 ft,
  Lot C + 50/65; early trucks 90 s apart from 5:15 per exit gate (Gate B queue for Row 1, Gate D queue for Lot C); late trucks arrive warm-up - 40 min; buses 3 min after trucks.
  Bus lot model now has 38 bays (gen.py's has 37).
- KML v3 (Oct 18, data/Detailed_Competition_Parking_Planner_3.kml -> data/kml_v3.json; gen_south.py prefers it) adds Jarrett's bus routes, now modeled:
  * 'Lot A or B Bus Drop Off': Gate B -> down the drive past the movable sign -> left into the Exit Only row -> drop on 'Lot A or B Drop off point' (~275 ft curb,
    lead bus to the NE end, up to 6 buses) -> out to Belvo -> Gebhart -> Gate E. Kids follow 'Main Sidewalk Around School' down the east side of the drive and cross at their aisle.
  * 'Lot C Bus Drop Off Path': Gate C -> Lot C tip -> down Lot C's WEST side (outside the five truck lanes) -> drop on 'Lot C Drop Off Spot' -> Lot C exit -> Gate D -> Gebhart -> Gate E.
  * 'Lakota West parking': south side of the lane, x 1015-1340; the two semis park at its west part, crew space to the east.
  * ASSUMPTION: Lakota West's 6 buses use the Lot C drop path too (they queue back onto the Lot C tip diagonal), kids walk out the Lot C exit to the lane.
    This removed the 3:30 conflict with Mason County. Confirm with Jarrett.
- Re-run after KML v3: South 0 vehicle overlaps, 0 student/vehicle close passes (own buses excluded); North 23 overlaps, 1 close pass. Bus lot still 38/38 at ~6:43.
- Field exit = option 2 (same as entrance). Spectators are not simulated as people; their KML path is drawn.
- Oct 18 (later): Jarrett confirmed Lakota West's buses drop in Lot C (Lot C drop path) — DECIDED, no longer an assumption.
- The Gate B turn-in / Do Not Enter sign is a staffed post all day: a person on a golf cart blocks or waves buses, trucks and handicap through. Treat it as the traffic
  controller for every Gate B conflict below.
- Lakota West semis now sit square on the straight stretch of the KML 'Lakota West parking' line ((1071,-170)->(1247,-216)), nose west; crew space east of them.
- Page: band-status panel shows status (at trucks / -> warm-up X / staging / performing / -> stands / -> buses) plus the band's truck location and warm-up area.
  Plan selector now has a third option "South, trucks out 5:30" (gen_south.py with EARLY_DELAY=15 -> out/anim_south_delay15.json).
- What-if, early trucks late (EARLY_DELAY env var, minutes after 5:15):
  * 5:30: Gate B throat — early trucks leaving meet Piqua's buses arriving (5:35); Piqua's kids walk the middle aisle while Row 1 south-side trucks pull out (5:39).
  * 5:45: same Gate B clash with Fairborn's buses (5:50).
  * 6:00: clean (gap between Fairborn 5:45 and Lebanon 6:15).
  * 6:15: Gate B clash with Lebanon's buses (6:20); John Hardin and Waynesville walking back from the field through the aisles as Row 1 trucks leave (6:24).
  * Every slip also delays opening Row 1 north to evening spectators (5:28 -> 5:43 / 5:58 / 6:13 / 6:28). Spectator CARS at Gate B are not modeled and would add to the 5:15-6:00 crunch.
  * Lot C early trucks (Gate D) and the bus lot are not affected by a slip.
- Goal (Jarrett): run the page during the day as a live app and update it in real time with what is actually happening. Not built yet — see README 'Next: the parking-staff app'.
- Oct 18: Jarrett's priority = every arriving truck has a place to park (clashes and student/traffic timing are manageable on the ground).
  South plan: every late-show bay (Row 2, Lot C L3-L5, Lakota lane) is reserved and empty all day, so late arrival/early-departure slips never leave a truck without a bay.
  Real risk = OUT-OF-ORDER arrival within a single-file side (e.g. Lebanon before Fairborn on Row 2 S) or a band bringing more vehicles than the transport sheet.
  Spare length per side: R1N 2 ft, R1S 29, R2N 31, R2S 5, Lot C L1 53, L2 87, L3 72, L4 125, L5 19 (Lot C L4/L2 = best overflow).
  Lot B Lane 9 south half = "park here and wait" holding spot only (kids there would block handicap access), not a parking assignment.
- RESOLVED (Oct 18): trucks AND band arrive in the ~30 min before check-in (all bands). gen_south.py arrival = check-in - 30 (Lakota West stays ~3:25 for the exhibition).
- Spectator counts (Jarrett's KML stall counts, handicap excluded; South counts only 12 of Lane 9's 26):
  North Lot Plan 377 (Lot B Lane 3 S 33, Lane 4 72, Lane 5 95, Lane 6 102, Lane 7 26, Lane 8 N 23, Lane 9 26). Prior crew's deck said 354 (+50 HC).
  South Lot Plan, no buffers: day 396 (Lot A 110, Lot B Lanes 1-4 225, Lane 7 26, Lane 8 N 23, Lane 9 12); evening +47 (Lane 5 N) = 443.
  South with cones on the rows facing band work aisles (Lane 4 S 37, Lane 7 26, Lane 8 N 23): day 310; evening reopen Lane 5 N + Lane 4 S -> 394.
- Effects of the check-in - 30 arrivals (South plan): late bands now sit in their Row 2 / Lot C bays from 3:15-5:30 until warm-up, i.e. Row 2 north-side kids are in the
  middle aisle when Row 1 south-side trucks pull out at 5:15-5:26. Truck bays are unaffected (all reserved).
  BUS LOT OVERFLOWS: early bands' 22 buses stay until ~5:10-5:25, late buses now arrive from ~3:15 -> lot full from ~4:07, 12 buses in the GRASS OVERFLOW
  (KML 'Grass Overflow', via Gate E) by ~5:10 (Piqua, Fairborn, Kings and a few others); after ~5:20 the lot has room again (19-26 used). Modeled as a 14-slot column at x 1310
  entered from a side lane at x 1355; buses assigned to the bus lot/overflow in true arrival order (fixed an ordering bug that ignored future reservations).
  The same overflow would hit the North plan's bus lot once its arrivals are corrected (not rerun).
- Page: truck bays drawn as light yellow outlines with the band name inside, cone candidates (Lane 4 S, Lane 7, Lane 8 N) orange, spectator areas blue, bus drops yellow.
- Oct 18 (KML v4, data/Detailed_Competition_Parking_Planner_4.kml -> kml_v4.json, preferred by gen_south.py): Lot B Lane 8 north side (23) is ALL handicap;
  Lane 7 (26) is blocked at first and used as extra handicap if needed. Spectator totals, handicap excluded:
  North Lot Plan 354 (= the prior crew's deck number exactly). South Lot Plan 347 daytime / 394 evening (Lane 5 N opens ~5:28);
  with Lane 4 S also coned: 310 daytime / 394 evening. Only remaining cone decision = Lane 4 south side (37).
- Truck bays widened: outer edge = end of the painted stall (18 ft from the row centre line) for Row 1 N and Row 2 S; Row 1 S and Row 2 N each extend to the
  middle of the shared middle aisle (~30 ft wide bays). Trucks sit centred in the stall (9 ft off the centre line).
- Bus lot from KML v4 'Bus Lot' outline: modeled as 45-degree bays, two rows facing a centre lane where the lot is >= 92 ft deep (east part), one row where narrower
  -> 46 bays. Peak demand ~50 (4:50-5:10) -> 4 buses to grass overflow. Jarrett says the real lot is bigger than it draws (can double-stack or face buses
  across a centre lane) and will draw the layout; replace the generated bays with his drawing when it arrives.
- DECIDED (Oct 18): Lane 4 south side (37) stays OPEN for spectators. A cone line runs along the north edge of the truck area (north stall end of Lane 5).
  Spectator totals: South 347 daytime / 394 evening; North 354.
- Truck bays: the whole truck area (north stall end of Lane 5 to south stall end of Lane 6, middle aisle included, ~97-99 ft) is split into FOUR EQUAL strips
  (~24.5 ft each), Row 1 N / Row 1 S / Row 2 N / Row 2 S from north to south; trucks centred in their strip. Students walk the strip boundary between the two
  strips of a row to/from the drive (boundary 1|2 for Row 1, 3|4 for Row 2).
- Lakota West: 2 semis AND 6 buses park in one line along the lane's south curb, west to east: semi, semi (40 ft crew space behind each), then the buses,
  using the KML 'Lakota West parking' line extended west to x ~850. Band boards right there after awards; buses leave west -> up the Gate B drive.
  Takes 6 buses out of the bus lot: bus lot peak now 42 of 46 modeled bays, no grass overflow needed.
- CHANGED (Oct 18): Lakota West line order is now BUSES IN FRONT (west), SEMIS IN BACK (east), favoring the east end because their equipment goes east to
  Warm Up C. Line = KML 'Lakota West parking' extended west to x ~850 and east to x ~1398, a little into the wide Lot C exit (OK per Jarrett).
  West -> east: 6 buses, 10 ft gap, semi 1, 40 ft crew space, semi 2, 40 ft crew space. Semis arrive first and take the back; buses pass them on the lane's
  north half. Buses leave first (west, up the Gate B drive), semis after (also west — they can't turn around to use Gate D).
  Lot C bands' buses now swing wide through the Lot C exit ((1350,-178)->(1392,-198)->(1432,-228)->Gate D) to clear the semis and crew space.

## Oct 19 overnight run — all plans with spectator cars (gen_plans.py, score.py, build_plans.py)
Source of truth for the comparison is now `gen_plans.py` (one generator, PLAN env var). gen.py / gen_south.py are kept for history; the old
compare page (build_compare.py) is superseded by `build_plans.py` -> `out/miamisburg_plans_compare.html` (published artifact, version 8).
Run: `python build_plans.py` (~6 min: 6 gens in parallel, then audit2 on each, then score.py). `--skip-gen` rebuilds the page from existing outputs.
Outputs: `out/plan_<PLAN>_expected.json` (same entity format + kind 'car'), `out/scorecard.json`. Quick stills: `python snap.py <json> 18:40 out.png`.

### Plans modeled (PLAN=...)
- `north_a` North Lot Plan, prior crew's deck: early Lot A/B-area bands in Lot A (5 lanes between the Lane 1 and Lane 3 lines, east = front), late bands in
  the deck's Lot B block (5 lanes between the Lane 3 line and the block top; Oct 19: in north_a the unused bus pull-through, y 163-187, is folded in,
  so the lanes run up to its north edge, ~24.6 ft each instead of ~20 — cosmetic, scores unchanged). Lebanon takes the spare Lot B lane 1; Olentangy takes the first Lot A lane the
  early bands clear (no wait). Buses drop on the Exit Only row (in Gate B, down the drive, out east), then park in the bus lot.
  Spectators: Lot B Lane 3 S through Lane 7 + Lane 9 = 354, handicap Lane 8 = 40. ALL cars use Gate B and the drive to the aisle mouths.
  NO spectator parking in Lot A (Jarrett: not unless all bands are out — they never are before the evening rush).
- `north_b` same, but Lot A/B-area buses drop on the Lot B bus pull-through (Gate A, west lane, east along the pull-through, out the egress wedge -> Gate B).
  Lot B lane 1 stays empty as a buffer to the pull-through, so Lebanon AND Olentangy wait for Lot A lanes (Lebanon trucks wait ~14 min, 5:10 -> 5:24).
- `south` South Lot Plan as of Oct 18 (4 equal ~24.5 ft strips, Lane 4 S open behind a cone line, Lane 5 N opens when Row 1 clears).
- `south_v2` (Jarrett's "shrink Row 2 and overlap the lanes"): Row 1 = Lane 5 stalls + the middle aisle (~30 ft per strip); Row 2 = Lane 6 stalls overlapping
  6 ft into the Lane 7 aisle (~21 ft per strip; Lane 7 aisle drops to ~18 ft). When Row 1 clears, BOTH sides of Lane 5 open (+95). Lane 5 S is filled last
  because its aisle runs beside the Row 2 N trucks.
- `south_hc`, `south_v2hc` = the above plus two crew tweaks: (1) once Row 1 clears, evening handicap moves to the 22 east-most Lane 5 N stalls (signs/cones
  swap at ~5:40) so handicap cars stay out of the Lane 7 aisle beside Row 2 S; (2) Lane 4 S is filled LAST while Row 1 is loaded (its aisle runs right beside
  the Row 1 N trucks behind the cone line). Morning demand never reaches Lane 4 S, so (2) costs nothing.

### Common rules (all plans, so the comparison isolates Lots A/B)
- Lot C 5 straight lanes, Lakota West line in the lane (buses front, semis back), arrivals 30 min before check-in, early trucks out from 5:15 in a 90-s queue.
- Bus lot (KML v4): 45-degree bays at 15 ft along the row (was 17), SOUTH ROW FILLED FIRST east->west, then the facing north row. South row holds 39,
  north row 13 (52 total). Peak 43 buses in the lot at 5:07; only 5 buses ever need the north row (arrivals 4:51-5:08). No grass overflow for buses.
  At 15 ft the bodies are ~2 ft apart (45 deg) — tight for boarding; at 16 ft 37 fit the south row (2.8 ft), at 17 ft 34 (3.5 ft). Any of these works.
- Gate B has separate in (west) and out (east) lanes in the model. Early-band buses wave on Gebhart ~5:05-5:22: the Gate D flagger holds Lot C early
  trucks 10 min (they leave 5:25-5:28).
- Staffer holds (generator loop): an early truck is held 30 s whenever a late band's bus or a walking band would be within reach of it. South 12 holds
  (6 min; last early truck 5:37, Row 1 / Lane 5 open ~5:40); North A 10; North B 7. North trucks that wait for a lane are held at the gate (not modeled).
- South handicap and Gate-B cars: Gate A if caught early (west arrivals), otherwise Gate B -> sign -> Lane 1 aisle west -> west lane -> down. The drive south of
  the sign is coned: NO cars there all day (Jarrett). South Lot A cars use Gate A; Lot B cars use Gate A from the west, Gate B from the east (50/50).
- Cars keep right (4 ft) in two-way aisles; reverse out of stalls; 550 ft/min in lots. Pedestrian spectators are NOT modeled (cars only).

### Spectator demand (expected crowd; the heavy run was dropped because the expected crowd already fills the North plan)
- One fan car per student (scaled), arriving 12-75 min before their band; early-band fans: 62% leave after their own band, 38% stay to awards;
  late-band fans: 25% leave after their band, the rest after the evening awards; +150 host/general cars around 7 pm.
- Calibrated: morning PEAK ~190 cars (~half the lot, "about half capacity most of the morning"); evening demand peak 420 cars incl. ~6% handicap
  (roughly 'North fills and spills', matching "one year we needed the grass; otherwise street parking"). Cars that find no stall go to grass (150) then street.
- Stall choice = closest to the stadium entrance + noise; Lot A is a 60-ft penalty (fills after Lot B).
- Sensitivity (same model, peak demand 300-500) is stored in each output (static.sensitivity) and in the scorecard.

### Results (out/scorecard.json; whole day, expected crowd)
| | North A (Exit Only drop) | North B (pull-through) | South | South + tweaks | South v2 | South v2 + tweaks |
|---|---|---|---|---|---|---|
| Student <-> moving car encounters (15 ft) | 37 (all while walking) | 41 | 28 (21 HC, 0 walking) | 7 | 34 (34 HC) | 9 |
| Car passes beside a working truck bay (10 ft) | 5 | 5 | 146 (82 Lane 4 S, 64 HC) | 18 | 142 | 29 |
| Car passes on the drive south of the sign | 1501 | 1501 | 0 | 0 | 0 | 0 |
| Car <-> truck/bus close calls (25 ft, both moving) | 27 | 20 | 16 | 15 | 19 | 17 |
| Gate B car passes / peak per 15 min / mixed windows | 1504 / 166 / 10 | 1504 / 166 / 12 | 668 / 62 / 7 | 644 / 60 / 6 | 662 / 62 / 7 | 658 / 59 / 6 |
| Gate A car passes / peak per 15 min | 0 | 0 (buses use it) | 825 / 99 | 814 / 101 | 838 / 103 | 831 / 106 |
| Exit queue after awards (500 cars/hr/lane) | Gate B 7, clear 9:35 | same | A 4 (9:32), B 0 | similar | similar | similar |
| Regular stalls day / evening (+ handicap) | 354 / 354 (+40) | 354 / 354 (+40) | 347 / 394 (+40) | 347 / 372 (+62) | 347 / 442 (+40) | 347 / 420 (+62) |
| Lot full / overflow cars (expected crowd) | 7:37 pm / 28 | 7:37 / 28 | never / 0 | 7:46 / 11 | never / 0 | never / 0 |
| Overflow at peak demand 460 / 500 | 64 / 100 | 64 / 100 | 14 / 62 | 44 / 89 | 0 / 13 | 0 / 30 |
| Truck waits | none (Lebanon in Lot B 1) | Lebanon 14 min | none | none | none | none |
- North's student exposure is the march: every band walks to the field along the drive that carries all spectator cars, and Lot A/B bands cross the inbound
  car stream at the gap to reach Warm Up A/B; Lot A bands also walk back up the west lane while late trucks come in (1 truck close pass, Taylor 3:41).
- South's exposure is concentrated and fixable: handicap cars in the Lane 7 aisle beside the Row 2 S trucks (mostly 9:05-9:35 pm, while those bands load)
  and morning cars in the Lane 4 aisle beside the Row 1 N trucks. The two crew tweaks remove ~80% of it.
- v2 answer: YES on parking (+48 evening stalls, no overflow until ~490 peak demand) but on its own it slightly RAISES handicap exposure (narrower Lane 7
  aisle, Row 2 S trucks closer to the HC cars) and gives the biggest late bands 21-ft strips instead of 24.5. With the crew tweaks it is the best
  overall: 9 encounters, 0 overflow at the expected crowd and at 460.
- Recommendation for the director: South v2 + crew tweaks; fall-back South + tweaks if Row 2 at ~21 ft feels too tight for the AAAA semis.

### Open items
- Confirm Row 2 at ~21 ft per strip with the AAAA bands (semi + box + 150 kids); if not, run South + tweaks (24.5 ft strips, 372 evening).
- Evening handicap swap to Lane 5 N east end needs signs/cones moved at ~5:40 and a handicap sign at the Gate A / Gate B entrances.
- Bus spacing: decide 15 vs 16-17 ft with the drivers (all fit).
- Pedestrian spectators (Lot A -> stands walk, crossing the drive by the truck rows) not modeled.

### Oct 19: North flipped (PLAN=north_flip) — Jarrett's what-if
- Exit Only drop, but trucks swapped: early bands in the Lot B block (5 lanes incl. the old pull-through, same pairs/order as the deck's Lot A),
  late bands in Lot A north -> south: John Hardin, Piqua, Fairborn, Lebanon, Waynesville. Waynesville (box + trailer, no semi) takes the south lane,
  which has the hard right turn out of Lot A. Olentangy takes Lot B's north bay after National Trail/Alter leave (clear 5:24, arrives 5:25, no wait).
- When the early trucks are out (~5:38) the Lot B block opens to spectators except the north bay (Olentangy) and Lane 2 N (buffer): Lane 2 S (33)
  + Lane 3 N (32) via the Lane 2 aisle off the drive = +65. Still no spectators in Lot A.
- Results (expected crowd): stalls 354 day / 419 evening (South 347/394, South v2 + tweaks 347/420); never full, 0 overflow; overflow 0 at 460, 31 at 500.
  Safety/traffic unchanged from North: 39 student-car encounters (all while bands walk), 1,560 car trips through Gate B (peak 175 per 15 min),
  1,464 on the march drive, 30 car-truck/bus close calls. 0 vehicle overlaps; no student close passes with trucks (the west-lane conflict is gone).
- Verdict: the flip closes North's parking gap completely (it matches the best South option), but not the student-exposure or single-gate gap.
- Oct 19: North flipped is now the standard to beat (Jarrett). Head to head with South v2 + crew tweaks: parking ties (419 vs 420 evening; 354 vs 347 day;
  31 vs 30 turned away at a 500 peak; South has 62 handicap + 26 reserve vs 40). South wins traffic (two gates, Gate B peak 59 vs 175 cars/15 min,
  17 vs 30 car-truck/bus close calls, 0 vs 1,464 cars on the march drive) and student exposure (9 vs 39 encounters; North's are all bands walking
  beside cars — 15 on the march sidewalk, 8 at the gap). North flipped wins truck room (~24-25 ft lanes vs v2's ~21 ft Row 2) and keeps cars away
  from parked trucks (0 vs 29 passes). South + tweaks (24.5 ft strips) gives up 47 evening stalls to North flipped.
- Page (build_plans.py): truck bays now vanish when their last truck pulls out (evening bays appear when their lane clears); evening spectator rows
  show orange "closed until h:mm" then blue; cone lines move (South: Lane 5 north edge -> Row 2 north edge at ~5:40; North flipped: Lot B block
  bottom -> Lane 2 line at 5:38, with Lane 2 N drawn closed); the stats line shows "stalls open now". Bays carry optional t0/t1 in static.bays.

## Oct 19 DECISION — North flipped direction; South options archived (not deleted)
- Jarrett: what sold it is that spectator cars never go near the parked trucks. Traffic can be stopped while kids move (crossing guards at the gap /
  march route), but nobody can police handicap cars beside the trucks all day. South plans and North pull-through (original trucks) are archived
  for later thought.
- Archive (pkg/): archive/gen_south.py, archive/build_compare.py; out/archive/ = plan_south*_expected.json, plan_north_b_expected.json,
  scorecard_all7.json, miamisburg_plans_compare_all7.html (7-plan page), anim_south*.json, miamisburg_site_flow_compare.html.
  gen_plans.py still builds every plan; `python build_plans.py --all` rebuilds the full set into out/archive/miamisburg_plans_compare_all.html.
- Active page (build_plans.py default): North flipped (default), North flipped + pull-through drop, North (Exit Only drop, original trucks).

### North flipped + pull-through drop (PLAN=north_flip_b)
- Same truck flip, but every Lot A/B band's buses drop on the Lot B bus pull-through (Gate A, west lane, east along the pull-through, out the egress
  wedge -> Gate B -> bus lot). The pull-through is no longer folded into the Lot B truck block, so the early bands' 5 lanes are ~20 ft (deck: 19)
  instead of ~24.6. Early bands walk straight from the bus into their lane; Lot A (late) bands walk east along the pull-through and up the x~330
  lane into Lot A. Olentangy still takes the north bay (next to the pull-through) after National Trail/Alter leave (5:24); its buses drop beside it.
- Results vs North flipped (expected crowd): parking identical (354 day / 419 evening, 0 overflow; 1 vs 0 cars at a 460 peak, 30 vs 31 at 500);
  Lot B opens 5:32 vs 5:38 (last early truck 5:30 vs 5:36, 8 staffer holds vs 10); car-truck/bus close calls 20 vs 30 (buses stay off the drive);
  Gate A now carries 38 bus trips + 19 truck trips (no cars); Gate B mixed car/truck/bus windows 12 vs 10; still 0 cars past parked trucks.
  Student-car encounters 47 vs 39 — within run-to-run noise: re-rolling the spectator cars (CARSEED 8/9/10) gives 44 avg for flipped vs 45.5 for
  flipped + pull-through, and close calls avg ~29 vs ~22. Use CARSEED=<n> to re-roll (writes to out/_scratch/).

## V1 BASELINE (Oct 19) — git tag `v1`
- Local-only git repo at the folder root (Band Competition Planning/, no remote). `git log`, `git diff v1` to see changes since the decision.
  V1 = North flipped + pull-through drop (PLAN=north_flip_b). The page now defaults to it.
- Illustration: the bus pull-through is drawn ONE WAY west -> east (yellow arrows, "buses only, no cars") — buses enter from the west lane
  (Gate A) and leave out the east end/egress wedge to Gate B.

### Tweak test: late-day car entry via the pull-through (PLAN=north_flip_b2, NOT adopted yet — Jarrett's "not sure if it helps or hurts")
- From 5:35 (last pull-through bus gone + Lot B open) the pull-through turns into a one-way car entry: Gate A -> west lane -> pull-through east ->
  through a cut made by coning the 2 east-most stalls on each side of Lane 2 (4 total; Lane 2 N is closed anyway, so -2 real stalls: 417 evening)
  -> Lane 2 aisle -> Lane 2 S / Lane 3 N. Exit is east along the Lane 2 aisle to the drive -> Gate B. Gate A crew sends west arrivals (50%) there.
- First try with Olentangy in the north bay: every pull-through car drives right beside Olentangy's bay (78 car passes beside a working truck,
  91 student-car encounters, 49 of them at Olentangy's truck rear) -> breaks the rule that sold V1. Fixed by moving Olentangy one lane in
  (Lot B lane 2, clear 5:26, no wait; it sits on Lane 2 N, which was the closed buffer anyway). Lane 1 next to the pull-through stays empty.
- Result with that fix vs V1: 78 cars use it (Gate A peak 17 per 15 min, no trucks/buses then); Gate B car trips 1,481 vs 1,560 (-5%);
  drive south of the sign 1,404 vs 1,462; exit peak unchanged (exits still all Gate B: 175/15 min); 0 cars beside working trucks;
  student-car encounters 44 vs 47 (noise ~±5). New contact points: Lot A bands crossing the pull-through's east end on the way to warm-up
  (Fairborn 6:19), a Lot A band walking back up the west lane while Gate A cars come down (Waynesville 6:43), and Lane 2 S cars parking nose-to-nose
  with Olentangy's lane (2 encounters at its rear). Needs a Gate A attendant 5:35-~8:30.
- Verdict: small help (only ~80 cars, and none of the exit rush), small cost, more staffing. Worth it only if Gate B inbound backs up onto Belvo.
- Oct 19: late-day car entry via the pull-through REJECTED (Jarrett): he wants Gate A BLOCKED so the west lane is quiet while bands bring
  equipment back to their trucks. north_flip_b2 output moved to out/archive/ (gen_plans.py can still build it). Gate A blocking + a new coned
  area/path are coming in an updated KML (not received yet — the attachment didn't come through).
- Oct 19: Lot A bay outlines now run all the way to the west side of the lot (x 90) for the west-most band in each lane, to show the linear
  room behind the trucks. Drawing only; trucks/vehicles unchanged.

## V1.1 (Oct 19) — from data/North_Lot_Detailed_Competition_Parking_Planner_1.kml (-> data/kml_n1.json, merged over kml_v4 by gen_plans.py)
Applied to V1 only (PLAN=north_flip_b, flag V1X). Vehicles/schedule otherwise unchanged.
- Gate A: trucks & buses ONLY (KML 'Bus and Truck ONLY entrance path', Gate A down the west lane to Lot B). BLOCKED from 5:32, when the last
  truck/bus through it has parked. Nothing uses the north part of the west lane after that, so it is clear for bands bringing equipment back.
  Remaining evening traffic on the west lane's south end: ~13 Lane 9 cars + 2 Lane 7 cars, all after 5:32 (Lane 9 is reached from the Lane 4 aisle).
- All-day spectator entrance (KML): Gate B, down the drive past the gap. Drawn; spectator aisles still entered off the drive as before.
- Late-show entrance (KML, from 5:32 when Lot B opens): Gate B, turn off at the gap, down a coned lane through the wedge (x~350-368, cones on the
  west side per 'Coned Path for Late Entry'), across Lane 2's east end into the Lane 2 aisle -> Lane 2 S / Lane 3 N. 2 Lane 2 S stalls under the lane
  are coned (+2 already-closed Lane 2 N = the 2+2) -> 417 evening stalls. Those cars leave east along the Lane 2 aisle -> drive -> Gate B.
  ~51 cars use it at the expected crowd (those rows fill last).
- Student traffic monitor (golf cart) at the gap crossing drawn as a post; judge parking (first in, last out) and the water station drawn.
- KML's Lakota West line now runs x 908-1340 (441 ft); the model keeps its longer x 850-1398 line (6 buses + 2 semis + crew space need ~500 ft).
- Scores (expected crowd): 41 student-car encounters (V1 47; noise ~±5), 0 cars past working trucks, 20 car-truck/bus close calls,
  354 day / 417 evening, 0 overflow; 0 vehicle overlaps.
- Oct 19 (Jarrett): Lane 9 stays open for now — call made live during the event (closing it after 5:30 would cost 26 stalls).
  The all-day entrance is just the route to the parking area; cars continue down the drive to each aisle as modeled. No change needed.

## V1.2 (Oct 19)
- Flipped plans: the "Lane 2 S / Lane 3 N closed until 5:32" shading is gone (the truck bays already show it). Instead an orange EXIT ONLY cone
  line closes Lot B's east end (wedge mouth (366,187)-(366,144) -> end of Lane 3's line (385,66)): buses & trucks out, no cars in, until 5:32.
  The morning cone line along Lane 3's line now runs to its east end (x 385). After 5:32 Lane 2 N's closure is just a cone line along Lane 2's
  line (no shaded area; V1.1 stops it at x 348 where the late-show lane crosses).
- Field exits (North plans, Lot A/B bands): the BAND leaves by the south gate (KML 'Band Exit Option 1, narrow 65" gate': around the west side of
  the stadium to (415,-206)), then joins the stadium-side exit path at x~412 and walks up the west lane to its trucks. PROPS leave by the north side,
  the way they came in (prop staging). Both routes are drawn; bands will be told they can choose. Lot C bands and Lakota West keep the east exit.
- V1.1 results unchanged in substance: 0 overlaps, 0 student close passes with trucks/buses, 39 student-car encounters, 0 cars past working trucks.
- Oct 19 (V1.2, cont.): Lot C bands (and Lakota West) keep leaving the field the way they came in (east side, 'Band Exit Option 2').
  Their PROPS no longer go back through prop staging: they push east to the field's north-east corner, then north up the east side
  ((712,-470) -> (765,-470) -> (768,-405) -> (772,-225)) and on to Lot C. Jarrett may draw this exit in the KML; replace the points then.

## V1.3 (Oct 19) — North_Lot_Detailed_Competition_Parking_Planner_2.kml (-> data/kml_n2.json, loaded after kml_n1)
- New handicap at the south end: Lot B Lane 10a (4, north side, x 418-466) and Lane 10b (8, north side, x 498-596), y ~-235, facing the Lane 8 S
  aisle (reached from the drive at the south end). North plans: 52 handicap stalls (was 40). They are the closest stalls to the stadium, so
  handicap cars use them first (peak ~25 handicap cars; Lane 8 S 14 / 10a 12 / 10b 11 / Lane 8 N 6 over the day).
- V1.1 scores: 45 student-car encounters (noise band ~39-47), 0 cars past working trucks, 19 close calls, 417 evening + 52 handicap, 0 overflow.

## Event website (Oct 19) — ../site (AWS Amplify Gen 2, React + Vite)
- Public: school picker -> schedule, truck entry + bay, bus drop + bus lot, warm-up map, link to the simulation (cars hidden) at
  just before that band's first arrival. General info: spectator parking, handicap (Lanes 8 & 10), entrances, full schedule.
- Signed in by token (QR ?t=… or typed): parking staff (check-in -> alerts, bay left / issue, truck gone), band guides (band pick,
  5-min warnings before leave-for-warm-up and before warm-up ends, GPS share, "moving to" -> alerts), control (live map, issues,
  overdue, activity + undo, messages to all / role / person, sign-in card sheet). 34 tokens in site/tokens/tokens-private.csv (private).
- Data comes from this plan via `python build_site_data.py ../site` (site.json, aerial, sim page). gen_plans.py now writes a per-band
  `timeline` (trucks arrive, buses drop, leave for warm-up, warm-up, warm-up ends, perform, back to trucks, stands, awards, buses, trucks leave).
- Backend: one Activity event log + GuidePosition table on AppSync with a Lambda token authorizer (hashes only). Without
  amplify_outputs.json the site runs in a one-browser rehearsal mode (localStorage + BroadcastChannel). `?clock=HH:MM&speed=N` = rehearsal clock.
- Not deployed yet: needs a private GitHub repo + Amplify "Create new app". Steps in site/README.md.

## Oct 19 (later) — name prompt, school packets, director doc, GitHub
- Website: first sign-in asks "What's your name?" (stored per card on the device; tap the name in the top bar to change). Every activity
  carries actorName; a quiet HELLO activity puts the person in Control's new "People signed in" table. Control shows "Name (Parking 3)".
- School packets: `python school_maps.py` -> out/school_maps/<school>_vehicles.jpg (truck route + bay, bus drop, bus route to the lot,
  approximate bus parking) and <school>_band.jpg (drop -> trucks -> warm-up -> band entrance -> field -> exit -> trucks -> stands -> buses;
  props dashed). Entry/exit gates are read off the routes: Lot A/B in Gate A / out Gate B; Lot C in Gate C / out Gate D; Lakota West in Gate D /
  out Gate B; buses to the bus lot via Gate E. `python school_packets.py <docids> <blobs> <outdir>` writes the per-school markdown.
  They live in the Claude doc "School Packets — Miamisburg Invitational" (overview + one tab per school; export a tab to PDF).
  Lakota West's exhibition legs (4:13) are left off its map and described in text.
- Director doc ("Parking Plan Recommendation") rewritten for V1.3: decision, how the day works, scorecard (V1.3 vs North variants vs archived
  South), why, costs, director checklist. South rows there are from the Oct 18-19 runs (not rerun with Lane 10).
- GitHub: remote origin = git@github.com:kachenjr/CompetitionParkingPlanner.git (private). amplify.yml moved to the repo root as a monorepo
  build (appRoot: site); in Amplify tick "My app is a monorepo", root directory `site`. out/school_maps/ is gitignored (regenerate).

## V1.4 (Oct 19) — props, stands and after-awards walking routes (Jarrett)
- Props: Prop Staging 1 ONLY (Staging 2 is an on-site overflow call, not drawn). Props come in the band entrance gate (Lot C / Lakota via the
  'Prop Staging Path for Next Band' from the NE) and wait in Staging 1 while the band warms up; when the band arrives (perform-4) band + props move
  into the north end zone (ENDZONE (662,-405)), freeing Staging 1 for the next band; on together at perform. Model check: each band's props reach
  Staging 1 ~2.3 min after the previous band's props moved to the end zone — never two bands in Staging 1.
- Props exit: Band Exit Option 2 (east sideline, out the band entrance gate) then the band's usual route to the trucks. Optional for front line /
  smaller props: KML 'Less Steep Entrance for Frontline or Smaller Props' (east loop to the NE sidewalk; drawn, not routed). Any exit is an option.
- Students to the stands: via the MAIN (stamp) entrance at the NW corner of the stadium (by concessions; KML 'Spectator Entrance'), then across the
  north end (between Staging 1 and the field) to the visitor stands. Lot C / Lakota bands walk west along the stadium-side sidewalk to get there.
- After awards: bus-lot bands leave by the band entrance gate (NE) and walk the 'Path From Bus Lot' south (main gate also allowed). Lebanon and
  Olentangy go out the main gate to their trucks first, then band entrance gate -> bus lot path. Lakota West: band entrance gate -> lane.
- Packet wording: "Band to Warm-up X"; props legend no longer mentions trucks; props drawn lime-green dashed (was orange like the truck route).
- Scores (expected crowd): 43 student-car encounters (31 of them 6-10 pm), 0 cars past working trucks, 19 car-truck/bus close calls, 0 vehicle
  overlaps, 0 student close passes with vehicles; 354 day / 417 evening + 52 HC, 0 overflow; 460 peak -> 1 car to grass, 500 -> 25 (full ~7:35).
- Updated: School Packets doc (all 21 tabs + legend), director doc (V1.4 numbers + props/stands text), Parking Plans Compared page, site data.

## Oct 19 (later) — director packets on the website
- Each school's page on the event site IS its director packet (schedule, trucks & buses map + steps, band movement map + steps, zoomable maps,
  simulation link) with a "Download director packet (PDF)" button. PDFs (3 pages, Letter) are rendered by `school_packets.py --site ../site`
  with Playwright from the same text as the Claude doc; maps copied to site/public/packets/ (web size). `npm run data` rebuilds everything.
- The Claude doc "School Packets" stays as an editable copy; edits made there do NOT flow to the site/PDFs (the generator is the source).
- Oct 19 (later): school pages are step-by-step again (Jarrett liked the first deploy's format): schedule, then numbered stops each with the
  packet text and its own zoomable map — trucks, buses, (exhibition), warm-up, to the field (props staging/end zone), off the field (band + props
  exits), to the stands (main entrance), after awards (to the buses). Print this page = white, schedule on page 1, stops after. The PDF packet
  (map images) is unchanged. site.json now carries onField / walkBack / walkToStands / walkAfterAwards / props legs; packets.json carries `steps`.

## Oct 19 (later) — students' free time; Lot C bands stay west (Jarrett)
- After unloading at the trucks, students are on their own time until awards: re-enter the stadium at the SPECTATOR GATE (main entrance, NW
  corner, stamps checked, by concessions) whenever they want to watch or eat; be in the visitor stands for awards. No group walk to the stands is
  drawn on maps or in the packet any more (the simulation still walks the band there as a group; that only affects the animation).
- Lot C (Warm-up C) bands keep the NORMAL competition route to the field: west along the front of the school past Warm-ups A and B, down the west
  side of the school, then east along the stadium sidewalk and down the band entrance ramp. Do NOT cut back through Lot C: the next band is
  coming up to Warm-up C there. (Measured for reference: west 1,378 ft / 6.3 min vs east through Lot C 1,616 ft / 7.3 min; encounters 43 vs 37.
  The east experiment is env-gated `LOTC_EAST` in gen_plans.py and is off.) Packet text, PDFs and the step-by-step pages spell this out.

## Oct 19 (later) — site branding (Jarrett)
- Host mark = the Miamisburg "M" (header, favicon, app icons, footer). Event art = the 2026 shirt design (Northwest Designs Ink proof);
  the gray proof background is treated as transparent: artwork extracted from the PDF vectors (background + printer footer removed) to
  site/public/brand/invitational-{600,1200}.webp. Theme from the shirt: black star stage, teal #009ba7 + purple #7a2e88, Bebas Neue
  (headings, like "INVITATIONAL") + Permanent Marker (page titles, like "MIAMISBURG"), self-hosted via @fontsource. Map/route colors unchanged
  (they match the PDF legends). Print stays white. PDF packets not rebranded (yet).

## Oct 20 — parking posts, check-out, Lot B lanes (Jarrett: "work first, then cool")
- One Parking role, not a role per gate: each card picks a POST after its name (Gate A, C, D, B, E, Lot B, Roaming) and can change it.
  Schools are matched to a gate from their truck routes (site.json gateIn / gateOut, same rule as the packet maps): Gate A 14 in;
  Gate C 6 in; Gate D Lakota in + 6 Lot C out; Gate B 15 out + lanes; Gate E / Lot B / Roaming see every school. Control sees who is where.
- Check-out: "Left site" (CHECKOUT) on the Leaving tab, undo-able; shows as left on Control and the lot map. No per-car counting.
- Lot B lanes: Open / Filling / Full per lane (2, 3, 4, 5, 6, 7, 9, Handicap = 8 + 10) and a two-tap "Lot B is full" switch that alerts all
  parking staff and Control. Public General information page shows "Parking right now" from a new LotStatus table (public read-only
  API key); hidden unless updated in the last 4 hours. Requires the backend redeploy that comes with this push.

## Oct 20 — warm-up walk cleanup (Jarrett spotted it on Carroll, step 3)
- Lot C bands walked north past the start of the KML 'Lot C path to Warmup C' and then back to it (a ~70 ft U-turn, drawn as a second
  path with an arrow pointing back at the trucks); Warm-up B and C walks also overshot the warm-up centre by 10-30 ft and turned back.
  gen_plans.py now drops U-turn vertices from every warm-up walk (no_uturns). Only the drawn walk changed: timeline and every score are
  identical (scorecard diff = 0). Maps, PDFs and site data regenerated; 0 U-turns left in any band walk.

## Oct 20 — schedule corrected to the official CompetitionSuite logistical page (adversarial check)
- An independent check against https://schedules.competitionsuite.com/2fb21f57-ffa5-43cd-9d05-6bee515d7feb_logistical.htm found the site
  built from an older schedule: every perform time 5 min early, every warm-up 15 min late (36 min long instead of 45), 3A-5A awards 8:45
  (that is the Tabulation Break; awards & critique are 9:00), Lakota West exhibition 4:13 (official 4:15). Check-in times, classes,
  warm-up areas and running order were already right.
- Fixed in gen_plans.py: official warm-up and perform times; leave for warm-up = official Walk to Warm Up (warm-up -5) and leave for the
  field = official Walk to Stadium (perform -20), unless a walk needs longer; new Water (perform -15) and At the gate (perform -10) rows;
  AWARDS2 = 9:00; exhibition 4:15. Re-check of the regenerated output (JSON + all 21 PDFs): every official field matches, 0 discrepancies.
- Not on the site by design: Miamisburg HS (host, 8:30) and the Miamisburg elementary/MS color guards (4:00 exhibition).
  Open: confirm the "Lakota West Football Band" 4:15 exhibition is the same students/trucks as the Lakota West marching band.
- Model on the official times (V1.4 plan unchanged): 41 student-car encounters (was 43), 18 close calls (was 19), 0 cars past working trucks,
  0 overlaps; peak 410 cars; Gate B clear by 9:50 (was 9:35, awards later); crowd 460 -> 9 cars to grass, 500 -> 41. Lot B lane 1 opens 5:31.

## Oct 20 — Miamisburg, check-in, host letter, new KML (North 5), arrivals from the east
- KML North 5 (data/kml_n3.json): Volunteer Check In (outside the band room), Lot A/B and Lot C Director Check In, Hospitality Entrance
  (south side, by the band room: bus drivers use this one), Restrooms and Hospitality (west door, A/B side), indoor paths to the Commons /
  restrooms / critique room, Flag Pole, Picnic area. Dumpsters = the fenced box south of the Lakota West bus line (traced from the aerial).
- Miamisburg (host) runs the whole cycle: check in by 6:25 at the band room, west around the school to Warm-up A (7:20/7:25), perform 8:30,
  back to the band room, awards 9:00. Props come out of the barn at the field's SW corner (not drawn). Own school page + 2-page PDF.
- Check-in time = "must check in by". Packets show "Check in by <official>" plus the suggested arrival (30 min earlier).
  Arrival timing (model): only Olentangy can't come early (shares Lot B lane 1 with National Trail and Alter, clear ~5:20): packets say
  "no earlier than 5:25". 15 min early = ~14 min wait at Gate A, 30 early = ~28. Arriving at the check-in deadline is fine for everyone
  (all 21 at the deadline: close calls 18 -> 24, no overlaps). Jarrett may swap Olentangy into A on the day.
- Lakota West: football band (4:15 exhibition) and competition band overlap; the whole crew arrives ~3:25; competition check-in by 6:10.
- Staging/exit: OUR north-end staging and exits are correct (the host letter's "southwest corner" is wrong; fixes sent to Ryan).
- Model: trucks and buses now arrive from the EAST (I-75 -> SR 725 -> Gebhart -> right on Belvo), as the letter directs: Lot A/B pass Gate C
  and Gate B and turn left at Gate A; Lot C first left. Gate hold check ignores the exiting truck once it is out on Belvo, and now includes
  late trucks passing the gate mouth. V1.4 on official times + east arrivals + Miamisburg: 41 student-car encounters, 16 close calls, 0 overlaps
  (all 3 active plans), 4 early-truck holds; 460 crowd -> 0 to grass.
- Packets: gate directions per school, director check-in step, "Good to know" (admission, hospitality incl. bus drivers, critiques in the
  Viking Conference Room + sign-up link, field commanders at the flag pole, picnic area/dumpsters/no grills, visitor-side seating,
  Hauer Music repair, athletic trainer, field power). General information: address, tickets, programs, concessions, exhibitions in the schedule.
  Ryan's cell left off (a directors-only URL next year). Simulation: gate name tags.
- Second independent check: all 22 schools match the official schedule (JSON + all PDFs); letter facts consistent; nits fixed.

## Oct 20 — drum majors step; info page trimmed; sim 30x
- New step per school (and a 'dm_report' timeline row): drum majors report to the flag pole area at the north end of the stadium once all
  bands in their awards session are done: Class A/AA at 4:00 PM (during the 4:00 / 4:15 exhibitions), AAA-AAAAA at 8:45 PM (after the last
  band, tabulation break; there is no evening exhibition). They march on in show order, line up on the east sideline centered on the 50.
  Replaces the old "field commanders meet at the flag pole" sentence. PDFs tightened to stay 3 pages (host 2).
- General information: main spectator route only (no evening entrance, no space counts). Simulation default speed 30x.
- Correction (Jarrett): Miamisburg is the EVENING EXHIBITION (our show; not competing, judges' critique only). So AAA-AAAAA drum majors
  report at 8:30 PM, while Miamisburg's exhibition is on (not 8:45). Miamisburg has no drum-major step; its packet/page say "evening
  exhibition (not competing)", critique in the Viking Conference Room after the 9:00 awards; Info schedule lists it as an exhibition.
- Final (Jarrett): AAA-AAAAA drum majors report to the flag pole BY 8:45 PM (A/AA by 4:00); how they get there is up to them.
  Miamisburg shows "Class AAAAA (Exhibition)" everywhere (not in the running for awards/placement); its PDF is the band map only (1 page).
- Changed (Jarrett): A/AA drum majors by 4:15 PM (15 min before awards, like 8:45 for AAA+); also announced over the PA.

## Oct 20 — volunteer pages (recruiting + day of)
- Recruiting page #/volunteer (public, unlisted): jobs grouped, pitch, shifts (SignUpGenius times), Sign up -> SUG; "Most needed" list
  (parking, crossing, band guides, evening food, 50/50, spectator monitors). Parking is one "Parking crew" card plus the traffic cop;
  the individual posts are in a fold-out. No volunteer names anywhere.
- Day-of pages #/crew (shared link ?crew=CODE, code in site/tokens/crew-code.txt): choose your job -> right now / next from the plan
  (gate-by-gate vehicles in/out, crossing times, check-in arrivals, bus lot, water/field/spectator per performance, spectator car flow,
  who arrives when at volunteer check-in), shifts, duties, map pins (KML North 6), gear, app card, contacts (Jarrett parking,
  Janelle field, Jason Hartley everything else). Jobs without SUG times show "All day".
- Our definitions over the old doc/sizzle sheet: Gate C main Lot C entrance; Gate A trucks/buses only; Gate B two
  attendants (LOT FULL sign at Gate B, Oct 20); dedicated crossing traffic cop; Gate D per plan; two director check-in tables (they tap Check in); one water table.
- Staff app posts added: Truck lots, Student crossing, Check-in A/B (Gate A schools), Check-in C (Lot C + Lakota West).
- KML North 6 -> data/kml_n4.json (job locations). Info page: overflow near the bus lot (weather permitting) or street.
- Each day-of job page has "Watch your post": the simulation embedded (sim ?embed=1), zoomed on the job's pins, starting ~3 min before
  the job's next event, with a pulsing pink marker (?mark=x,y,label). Parking jobs show spectator cars. "Open full screen" link.

## Oct 20 — public and internal sites (Jarrett: keep the live public site safe; split by FOLDER, not branch)
- One repo, branch main, one backend, two Amplify apps (monorepo roots). Amplify rebuilds only the app whose folder changed.
  site/ = public app (invitational.), deploys the backend. internal/ = new app (internal-invitational.), frontend only; its build
  copies the public site's amplify_outputs.json, so both use the same data.
- internal/ holds staff, guide, Control, sign-in, crew pages, auth/backend/live code, roster.json and crew.json (crew-code hash,
  no longer in the public bundle). It imports public pages/data/public files from site/ (@site alias; node_modules linked to site's).
- The public bundle has no staff code; those routes show "moved" and ?t= / ?crew= links are forwarded to the internal site.
- Shared site/ changes reach internal through internal/src/data/stamp.json (content hash, refreshed by npm run build / npm run data):
  commit it with the change. Rejected: branch-based split with VITE_SITE (Jarrett didn't want a second branch).
- Volunteer recruiting: big "Click here to sign up" (top and bottom) to SignUpGenius; crew landing has the link too. Not iframed:
  SignUpGenius usually blocks embedding and I can't test it from here.
- Internal home page = the volunteer page (Jarrett: the crew pages are the main focus, and he recruits from it too): same jobs and
  Sign up buttons as the public #/volunteer, plus "Open my job page" on each job (needs the crew code once) and at the top.
  Staff sign-in stays in the top bar. The public #/volunteer page is unchanged.

## Oct 20 — crew code words, concessions menu, "spectator lot"
- Staff sign-in = three crew code words (Jarrett: simple, quirky, sent to each crew by group text), not 34 cards. Words live in
  Parameter Store /invitational/role-codes (JSON {staff, guide, control}; a list allows two words while switching); the authorizer
  re-reads every 2 min, so a change in the AWS console is live in ~10 min and phones on the old word are signed out. First values:
  parking CONEHEAD, guides BANDAID, control VALHALLA (change control in the console). Each phone gets its own id per crew
  ("Parking 7F3") + typed name. Control "Sign-in links": type a word -> link + QR sign. Card tokens/roster/QR scripts removed.
  Rejected: publishing the old card codes in the site for no-code testing (would leak live credentials).
- Volunteer job pages open without the crew code for testing (internal/src/lib/open.ts).
- General information: concessions menu from the boosters' printed menu (grill splash; ice cream / granola bars have no price on it)
  + link to the printed menu image (site/public/menu/concession-menu.jpg).
- Wording (Jarrett): for volunteers and the public, spectator parking is the "spectator lot"; Lots A, B and C mean where the trucks go.
  Planning/sim keep "Lot B". Parking post "Lot B" renamed "Spectator lot"; lane status, LOT FULL sign/switch, public card, Info text.
- LOT FULL sign lives at Gate B (the spectators' way in and out), not Gate A (Jarrett).
- Truck attendant stands on the Gate A truck lane where Lots A and B meet, just south of Gate A, and leads each truck to its lane.
  Job maps show "Lot B (trucks)" = the early bands' five truck lanes only (not the whole lot); Lot C dropped from that job's map.
- "Watch your post" simulation only on jobs where trucks, buses, cars or bands pass (gates, crossing, truck lots, check-in tables,
  field, water, band guides, parking manager); indoor and stand jobs get the Where map only (watch flag in volunteer_roles.py).
- Gate staffing (Jarrett): Gate A = gatekeeper + Gate A truck attendant (golf cart; waits where Lots A and B meet, leads each truck
  to its lane; replaces "truck attendant"). Gate B = two gatekeepers (road; parking/lane status) and the traffic cop behind them.
  No Gate B truck attendant (no trucks come in there): the traffic cop (golf cart) is stationed where Lots A/B come out onto the
  main Gate B lane, stops traffic for bands/props going to Warm-up A/B and from warm-up to the field, and lets trucks/buses out.
- Shuttle driver (6-seat golf cart): bus drivers bus lot <-> Hospitality, rides for anyone who needs help. Position is FILLED:
  shown with a "Filled" chip, no Sign up, not in Most needed. Staff app post "Shuttle".
- Every crew job page starts with "When you get here" (Jarrett): 1) report to volunteer check-in (outside the band room), check in,
  coffee + donut, gear for the job; 2) parking jobs -> the parking lead, concessions jobs -> the concession managers, band guides ->
  meet the band at its trucks, everyone else -> their job area. "Not sure what to do next? Ask for Jarrett or Jason." Before show
  day the Right now card shows "First up on Saturday" (no countdowns).
- Wristbands (Jarrett, Oct 20): for visiting directors, band staff and bus drivers, handed out at director check-in; the wristband
  is what gets you into Hospitality. You're either on staff or not: no separate field-helper rule (Jarrett). Packets, PDFs and the check-in/hospitality job pages say this.
- Teardown: one checklist (Claude doc "Invitational Teardown Checklist", https://claude.ai/artifact/ELEH3ndgGppoLH7Lrkekfi) from the
  two old Drive docs. Water jugs -> visitor concession stand; sign frames -> visitor ticket booth, our signs on top of the booster
  cages in the band room; tables: source TBD (return there, cleaned off), count 10 or 11 (second director check-in table).
- Oct 21: volunteer page shows open SignUpGenius spots per job from SUG's PDF export (pkg/sug_status.py <pdf> ../site '<as of>' ->
  site/src/data/sug_open.json, counts only; the PDF has names/emails, keep it out of git). Cards: "N spots open" + the open shifts,
  or "Filled" with no Sign up button; Most needed is computed from it. SUG still has one "Parking" item: every parking post says
  "sign up under Parking and put the post you'd like in the comment"; the parking lead confirms posts.
- Oct 21 (Jarrett): hospitality covered; band guides and split the pot need ONE per slot (second spot = bring a friend); bakers off
  the recruiting page (enough baked goods); parking card asks for two shifts. Rules live in sug_status.py (COVERED, ONE_PER_SLOT).
- Oct 21 (Jarrett, testing as Control): spectator lanes default to Open until tapped, except Lane 2 (truck Lot B until the trucks
  leave) which starts Closed; Lane 3 notes its north half is trucks until ~5:31. Public "Parking right now" uses the same defaults.
  The whole-lot alert is "Send alert: spectator lot is FULL", greyed out until every open lane (not handicap) is marked Full, with a
  "Send it anyway" link. Live map: spectator lanes tinted by status and labelled (Lane 2..9, Handicap), "Truck Lot A/B/C" labels.
- Oct 21 (Jarrett): Lot C lane L5 (Kings) extended forward to the same front line as L1-L4 (CL[5] s1 406 -> 469): Kings' semi
  now sits ~63 ft further south, so the band unloading off the back of the truck stays clear of the Lot C bus drop lane.
  Scores: unchanged except 1 more car-band encounter (42 vs 41, noise); 0 vehicle overlaps. Maps, packets, sim regenerated.
- Oct 21 experiment (LOTC_ANG=1 in gen_plans.py, output out/_scratch/plan_north_flip_b_lotc_angled.json; live plan unchanged):
  Lot C as six angled bays parallel to the south edge (~50 deg), 27.4 ft wide, Madison on the south edge, filled south -> north in
  arrival order (Madison, Colerain, West Carrollton, Brookville, Carroll, Kings). Trucks come down the east side and curve into the bay
  in one motion (no backing), nose at the bus lane; out forward through the bus lane to the exit. Crews work out the back to the grass
  (~110 ft bus lane -> grass; semis ~37-39 ft behind the truck, boxes ~83). Last year's crew + Jarrett prefer it (room out the back).
  Results vs current straight lanes: scores identical (noise), 0 overlaps, no truck within 15 ft of another band, no truck/bus
  conflicts in Lot C; one moment: Colerain's semi swings across the back of Madison's bay at ~11:56 (spotter). lotc_compare.py checks it.
- Oct 21 DECIDED (Jarrett: "Send it"): the angled Lot C layout is LIVE (LOTC_ANG defaults on; LOTC_ANG=0 rebuilds the old straight
  lanes into out/_scratch for comparison). Bays "Lot C bay 1, south end" (Madison) .. "bay 6, north end" (Kings). Packets and the
  site directions say: come down the east side, pull into your bay in one curve, cab facing the bus lane, crew works out the back;
  leave straight out into the bus lane to the Lot C exit. Madison only uses half its bay, so Colerain's swing at ~11:56 is fine.
- Parking app bay pop-up: an empty bay offers "<school>'s trucks are here (check in)"; a checked-in bay offers "Trucks have left";
  a left bay offers "Trucks are back (undo)". A bay fills on check-in from any of: the gate's Arrivals list, the director check-in
  table, Control, or the bay pop-up.
- Oct 21 (Jarrett): trucks and directors check in SEPARATELY (they often arrive 30+ min apart). New activity TRUCKS_IN
  (gate posts, truck lots, bay pop-up, Control: "Trucks in") fills the bay; CHECKIN now means the director checked in
  (director check-in tables: "Director here"). Every list shows the other half ("director not checked in" / "trucks ✓ 11:02").
  Control: "trucks in" and "directors checked in" counts; Needs attention lists trucks overdue (arrival + 10 min) and directors
  not checked in by their check-in deadline, each noting whether the other half is there. Job pages updated (gates: tap Trucks in).
- Oct 21 (Jarrett): volunteer self check-in. QR sign at volunteer check-in = internal site ?t=THANKYOU (crew code word, its own
  Parameter Store entry /invitational/crew-code, 4th role "crew"). Flow #/hello: "Hi, thanks for volunteering! What's your name?" ->
  "What job did you sign up for?" (parking = one "Parking crew" choice) -> confirm -> the job page, with a sticky bar
  "Checked in as Sue · job · time · Check out · Not my job? Change"; parking crew taps "This is my post" on their gate page.
  Phone remembers it (localStorage); scanning again = welcome back. Events VOL_IN / VOL_JOB / VOL_OUT; Control (Bands & people)
  shows volunteers by job, checked out, and red = still checked in after the job's last shift. A staff phone that scans the
  volunteer QR keeps its staff sign-in. Printable sign: notes/Volunteer_check-in_QR_sign.pdf, or Control -> Sign-in links.
  Not done: real push notifications (see chat Oct 21: service worker + Web Push + sender; iPhone only from the Home Screen).
- Oct 21 (Jarrett): four QR signs at volunteer check-in, all starting with the same welcome (name -> job -> confirm):
  PARKING and DIRECTOR CHECK-IN (parking word) -> the parking app, post set from the job (gate, truck lots, shuttle, Check-in A/B
  or C; "Parking crew" picks later); BAND GUIDES (guide word) -> the guide screen; EVERYONE ELSE (crew word THANKYOU) -> the job
  page. Each sign lists only its jobs ("show every job" link). The Check out bar is on the parking app and guide screen too.
  Printable: notes/Volunteer_check-in_QR_signs.pdf (made with CONEHEAD / BANDAID / THANKYOU; if a word changes in AWS, remake
  that sign in Control -> Sign-in links).
- Oct 21: Control -> Activity "Start fresh" (passphrase RUFUS): writes a RESET marker; every screen ignores activity before the
  latest RESET (typed names kept), and the public lane card goes back to defaults. Nothing is deleted; undoing the "Started fresh"
  line restores everything. Use after testing and Saturday morning before gates.
- Bay pop-up: a checked-in or left bay can be "Reset to empty (trucks not here yet)" (BAY_RESET); a left bay can be "Trucks are back"
  (BAY_BACK, also undoes trucks marked gone). Control -> Bands & people: tap a school to open its bay (left bays drop off the map).

- Band guide screen (Oct 22): guides meet their band at its trucks, so there's no "walk to the trucks" stage. Stages: Meet the band
  (countdown to wustart - 20, button "I'm with my band") -> countdown to leave for warm-up -> warm-up, countdown to leave for the
  field -> at the field until the performance -> "Band has left the field: I'm done" (BAND_MOVE to 'done', shown on Control as
  "Off the field (guide finished)", no map dot). Done card offers "Guide another band". Every undo is an UNDO of the band's last
  BAND_MOVE, so it steps back exactly one stage.
- Band logo on the field (Oct 22): Control's live map shows the performing group's emblem on the performance field (with a pop-in),
  from its perform time until its "off the field" step, or until its guide taps "Band has left the field". Exhibitions show in their
  slot (12 min). Emblems are cropped from the 3x3 social cards (900px, performance order) by pkg/band_logos.py <cards dir> into
  site/public/logos/<name>.png (both apps serve site/public). Exhibitions live in EXHIBITIONS (site/src/lib/site.ts):
  Miamisburg Elementary and Middle School Color Guards 4:00 PM (no card; uses the Miamisburg emblem) and Lakota West Football Band
  4:15 PM. Both are on the public schedule. The Lakota West Football Band is part of the Lakota West crew (already in the plan).
- Oct 22 (later): field logo cut to a quarter of the first version's area (doesn't need to fill the field). Color guards' small truck
  and trailer park at the south curb of Band Alley just in front of the Lakota West bus line (x 870-914, east of the sidewalk to
  the stadium so the walkway stays clear); shown on the live maps 2:30-5:00 PM (arrival time not confirmed), in the Gate D and
  Band Alley duties. Not in the simulation; their warm-up spot is still being asked.
- Volunteer parking (Oct 22, new this year; KML v7 'Volunteer Parking'): Calvary Baptist Church, 748 S Gebhart Church Rd, across
  Gebhart from Gate E. Walk: cross at the bus lot entrance (Gate E), through the bus lot, up the path from the bus lot to volunteer
  check-in (~8 min); the golf-cart shuttle picks up at Gate E on request. Shown on #/volunteer (public and internal: card + map),
  as step 1 of every job page's "When you get here", and in the Gate E and shuttle duties. VOL_PARKING in site/src/lib/site.ts.
  KML v7 also added 'Overflow Parking' (grass north of the bus lot entrance): stored in pkg/data/kml_n5.json, not drawn yet.
- Messages envelope (Oct 22): staff, guide and Control screens show an envelope in the header with an unread count (pulses red) for
  messages to everyone / my role / me; tapping lists them all, newest first, and marks them read (per name, localStorage). For phones
  using the site as a plain web page that miss the pop-up. One LiveProvider now wraps the header and the screen (App.tsx).
- Menu (Oct 22, new printed menu): ice cream bars $1, granola bars $1, fruit/veggie cup $2.50; Deluxe and Chili style add-ons $3 each.
- Field logos are on Control's live map only, not in the Python simulation viewer.
- Oct 23: new job "Gate C truck attendant (golf cart)" (gate-c-truck): second person on Gate C, waits just inside Gate C and leads
  each Lot C school's trucks to its bay; parking app post Gate C. Mirrors the Gate A truck attendant.
- Oct 23: the parking app (CONEHEAD) now asks "Which job are you working?" and lists the same parking jobs, with the same titles,
  as the volunteer page (plus Parking crew = roaming, and the two director check-ins), instead of the 12 generic posts. Each job
  opens at its post (JOB_POST in internal/src/lib/vol.ts); the job bar shows the job title, its gate and a "job details" link.
  POST activities carry data.job; Control's Parking posts card shows "name · job".
- Oct 23 (LIVE): Lot A light poles. Two lights on the A2 centre line (~x 155 and ~x 220), right in Fairborn's old lane 3. Jarrett's fix
  (gen_plans LOTA_SPLIT=4, now the default): John Hardin lane 1, Piqua lane 2, Waynesville lane 5 unchanged; Fairborn (4:40) pulls to the
  EAST end of lane 4 and Lebanon (5:10) right behind it at the WEST end. Each bay is half the lot long (~107 ft) and takes in old lane 3 to
  the north (~48 ft wide; the poles sit inside as crew space, no truck drives there; both semis stay 11+ ft from a pole). Lane 4 behind
  Fairborn stays clear (cones) until Lebanon is in; Fairborn leaves first after awards. Packets for Fairborn/Lebanon say so; parking
  lead and Gate A truck attendant duties too. Audit: 0 vehicle overlaps; scores about the same as before.
  Other options kept for comparison only (LOTA_SPLIT=0 old lanes, 1 = 3N+2S, 2 = Lebanon to Lot B lane 2 with a 14-min wait,
  3 = John Hardin behind Taylor in Lot B lane 5): out/_scratch. Lot B is full when John Hardin arrives (3:25).
- Lot B also has lights on its middle line (lanes 2/3 seam): Jarrett says the bays seam on that row and crews work around them.

- Oct 23: sponsor block "Supported by Kettering Health Network" (logo links to https://ketteringhealth.org/, new tab) on the home page,
  General information and the visiting-schools list. Logo: site/public/brand/kettering-health-logo.svg
  (from their CDN), on a white card so it reads on the dark theme. Component Sponsor in site/src/components/Brand.tsx.
  Also on every school page (director packet) and top right of page 1 of every packet PDF (linked; school_packets.py SPONSOR).
- Oct 23: Setup crew (job setup-crew, welcome sign-in with THANKYOU, day-of only, not on the public page) -> #/setup checklist; the same
  list in reverse for teardown at #/setup/teardown (default after ~9:15 PM). One person per task (bring a friend): "I'm on it" / "Done";
  done tasks stay on the list with who and when; "Let it go" / "Not done after all" reopen. Activity kind TASK (text on|done|open,
  data {task, phase}); Control shows a Setup/Teardown progress card with late tasks; no beeps. Tasks live in
  internal/src/data/setupTasks.ts (41: 8 table tasks = 11 tables incl. 2 for NWD Ink + the volunteer check-in canopy and weights from the
  visitor concession stand; 20 A-frames = 31 inserts; 10 cones/barricades; 3 other). Tables: 15 in the Athletics Hallway by the
  west-side restroom door (call Jarrett if not outside; Gator or pickup), concession-stand tables first near the stands. Frames and
  cones: visitor admissions stand; inserts: competition box on the booster cages. Barricades are already at the road from Friday's
  game. Radios: Jarrett; vests inside the band room doors; volunteer check-in keeps its gear. No canopy at director check-in.
  Do Not Enter (3, single-sided): Band Alley west end at the Gate B drive; Lot B truck exit onto the Gate B drive; the Belvo
  entrance between Gates B and C (old bus drop). Director Check In 2 single-sided (A/B + C); Overflow 2 double-sided frames; arrow
  pairs share one frame.
- Oct 23: Setup crew is on the public volunteer page too (Setup and teardown group), with "No sign-up needed": walk up to volunteer
  check-in at 8:00 AM (setup) or after the 9:00 PM awards (teardown) and pick Setup crew. No SignUpGenius slot (WALKUP in Volunteer.tsx).
- Oct 23: the Setup crew job page (#/crew/setup-crew) shows the whole setup list read-only ("What needs to be done", grouped, with
  out-by times) plus where everything goes back at teardown, so volunteers can read it before signing in on the day.
- Oct 23: the simulation page's Site status box folds like the legend (folded by default on phones; folded it still shows trucks and
  buses on site). STATS in build_site_data.py.

## 2026-10-24 — Final SUG roster on Control, and sign-filtered job lists
- Final SignUpGenius export for the day (as of 10/24/26 6:57 AM) ingested. Open-spot counts refreshed in site/src/data/sug_open.json (40 open; parking most short).
- New Control → **Sign-ups** tab: every slot grouped by start hour, then job, with who signed up (×2 = two spots), "N open" chips, a name search, and "Jump to now".
- Names only, never emails. Because the internal site's JS is public, the roster ships ENCRYPTED (internal/src/data/roster.enc.json, AES-GCM, key = PBKDF2-SHA256 250k of the control code word). Control unlocks it automatically with its sign-in word; anyone else sees a locked box.
- Regenerate: `cd pkg && python3 sug_roster.py <SUG print-view.pdf> ../internal` (add `--show` to print it). Keep the SUG PDF itself out of git (it has emails). If the control code word changes, rerun so the roster re-encrypts.
- QR signs now filter the job list: PARKING (staff word) shows the 15 parking jobs; DIRECTOR CHECK-IN QR carries `&s=dci` and shows only the 2 director check-in tables; EVERYONE ELSE (crew word) hides parking and director check-in jobs and points people to those signs. Only the DIRECTOR CHECK-IN sign needed reprinting (notes/Volunteer_check-in_QR_signs.pdf page 2).
- A parking volunteer who picks generic "Parking crew" is asked which post on the parking app (roaming is an option); a specific post goes straight there.

## 2026-10-27 — Event wrap-up; repo reorganized for the next event
- Event went spectacularly; the app was a huge hit (Jarrett).
- This log moved from pkg/DECISIONS.md to docs/events/2026-10-24-miamisburg-invitational/. App-wide docs started in docs/app/ (ARCHITECTURE, DECISIONS, NEW_EVENT_GUIDE). Next event: 26 smaller bands all on site at once, new branding, slightly different flow — new decisions go in that event's own folder.
- Checked in: browser tests (tests/, run_all.sh), QR sign sheet + PDF printer, setup map tool, Lot A sims (tools/), planning notes and print artifacts (this folder).
