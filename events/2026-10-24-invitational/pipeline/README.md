# Miamisburg Invitational — site flow model

> **Archived (Dec 10, 2026).** Kept as it ran for the Oct 24 Invitational. The paths below are the Invitational repo's:
> `data/` and `base/` now live in `school/kml/` and `school/base/`, so these scripts don't run here without path changes.
> The live Invitational repo (`~/source/Band Competition Planning`) is never changed.

Everything here regenerates the animated site-flow page and the static master plan from data. Edit the data or the
generator, run `python build.py`, publish `out/miamisburg_site_flow.html` (claude.ai artifact, Amplify, S3 — it's one
self-contained file).

## Layout
- `data/kml.json` — your Google Earth drawings converted to the local frame (feet east/north of lon -84.2608, lat 39.6276).
  `data/Competition_Parking.kml` is the source; to refresh after redrawing, run `python kml2json.py data/Competition_Parking.kml`.
- `data/transportation.csv` — vehicles per band (as received from the director).
- `base/MHS_campus_ortho_clean.jpg` + `base/ortho.json` — the OSIP III 2022 orthoimagery (public domain), warped into the
  local frame at 3 px/ft, lots patched car-free. `ortho.json` holds S (px/ft), X0, Y0: px = ((X-X0)*S, (Y0-Y)*S).
- `gen.py` — THE MODEL. Band table (schedule, lot, bay, vehicles), bay geometry, routes, timings; writes `out/anim.json`.
- `audit.py` — fails if two parked vehicles overlap, a moving vehicle passes through a parked one, or anything stops in the
  truck lane. Run after every change; `build.py` runs it for you.
- `template.html` — the page; `build.py` injects CFG/DATA/IMG.
- `plan.py` + `master.py` — the static master plan drawing (`python master.py` -> `out/master_parking_plan.png`).

## Conventions that the model depends on
- Band table rows: (name, class, lot A/B/C/L, bay, check-in, warm-up A/B/C, warm-up start, perform, semis, boxes, trailers, buses).
  Times are `T(h,m)` in 24h. Lot follows the warm-up area: A/B -> Lots A and B, C -> Lot C, L -> the lane.
- Bays: Lot A A1-A8 (first band into a row takes the EAST bay), Lot B B1-B6 (two 105-ft bays per module, east bay first),
  Lot C C1 (entrance road) + C2-C6 (angled 2-line bays, south to north), bus posts P1-P10 on the lane, E1-E9 on the Exit Only row.
- Rules encoded: trucks before buses; first vehicle in pulls to the far end; convoys stop at the far end and queue behind;
  pull-through everywhere except buses in the bus lot and Lot C's bus bays; 10 MPH behind the school; awards = 20 min,
  bands release 90 s apart; the last three bands go to trucks first, everyone else straight to buses.
- KML naming the model reads: `Truck Lot A`, `Main Lot ( Truck B and Spectator`, `Lot C`, `No Traffic Lane`, `Bus Lot`,
  `Truck Lot B Line 1..3`, `Spectator Line 1..5`, `Lot C School Bus 2 ex`, `Warm up A`, `Warm Up B`, `Warm Up C`,
  `Performance Field`, `Prop Staging Area 1/2`, `Visitor Stands`, `Home Stands`, `Band Entrance`, the band path lines,
  `Gate A..E`. Sidewalks: name paths `Sidewalk - ...`; crossings: placemarks `Crossing - ...` (not consumed yet).

## Typical edits
- Schedule change / band swap: edit the band table in `gen.py` (keep vehicles with the band). `python build.py`.
- Move a bay: change the coordinates in the lot block of `gen.py` (Lot A rows, Lot B `BAYX`/rows, Lot C `CB` line indices)
  and the matching `BAYPOLYS` entry so the outline moves too.
- Change a rule of thumb: `ready_time()`, `AWARDS1/2`, speeds `WALK/ROAD/LOT` near the top.

## Next: the parking-staff app
`out/anim.json` already has every bay and every vehicle's planned arrival/departure. A check-in app only needs three
events per vehicle (arrived at gate, in bay, left bay) keyed by band + vehicle; diffing those against the plan gives you
"who's late", "which bays are free", and a live version of this page. Suggested stack for Amplify: a static front end (this
page plus a bay-status overlay), AppSync/DynamoDB for the three event types, Cognito for staff logins. General parking is the
same model with a count per lot instead of per bay.
