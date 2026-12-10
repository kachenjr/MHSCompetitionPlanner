# Making a new flavor of the event app

A practical guide for building the app for a different competition: new branding, a slightly different event flow, and (for the
first target) 26 smaller bands all on site at once instead of ~21 bands staggered through the day. Read `ARCHITECTURE.md` first.
File:line references are to the repo as of Oct 24, 2026.

## 1. Inventory of event-specific things

Paths are from the repo root. "Data" means it regenerates from a command; "hand" means you edit the file.

| What | Files | How it is produced / regenerated | Notes |
|---|---|---|---|
| Site drawing (lots, lanes, gates, warm-ups, field, stands, paths, POIs, job pins) | `pkg/data/*.kml` -> `pkg/data/kml.json`, overlays `kml_v4.json`, `kml_n1..n5.json` | `cd pkg && python3 kml2json.py data/<file>.kml` (always writes `data/kml.json`; rename for overlays) | Feature NAMES are looked up by string in `gen_plans.py`, `build_site_data.py`, `build_volunteers.py`, `volunteer_roles.py`. Origin lat/lon is hard-coded (see section 3). |
| Aerial image + transform | `pkg/base/MHS_campus_ortho_clean.jpg`, `pkg/base/ortho.json` (S px/ft, X0, Y0) | hand; no script in this repo | Warped into the local feet frame; lots patched car-free. Filename is hard-coded in 8 scripts. |
| Bands, classes, check-in / warm-up / perform times, vehicles per band, area/lot | `pkg/gen_plans.py:42-63` (band table), `STUD` :65, `AWARDS1/2` :69, `LAST3`/`EARLY_OUT` :70, `arrival()` :75, host :529 | hand, then `cd pkg && python3 build_plans.py` | Source of every schedule on the site. Vehicle counts came from `pkg/data/transportation.csv` but are typed into the table. |
| Lot / bay geometry and route rules | `pkg/gen_plans.py` (gate points :80, drive :91, lane slicing, `CL` Lot C bays :161, bus lot, `WU` :111, `SEAT` :76, many more) | hand, then `python3 build_plans.py` | This is code, not data: coordinates and per-band special cases throughout (~860 lines). |
| Chosen plan | `pkg/out/plan_north_flip_b_expected.json`, `pkg/out/miamisburg_plans_compare.html` | `python3 build_plans.py` | Plan id `north_flip_b` is hard-coded in 4 consumers (section 3). |
| Site data, aerial, simulation page | `site/src/data/site.json`, `site/public/map/ortho.jpg`, `site/public/sim/index.html` | `cd site && npm run data` | `site.json` title/date/tz come from `pkg/build_site_data.py:90`. |
| Director packets | `site/src/data/packets.json`, `site/public/packets/*` | `npm run data` (needs Python Playwright for PDFs) | Text, good-to-know, sponsor, titles in `pkg/school_packets.py`. |
| Packet maps | `pkg/out/school_maps/*` | `npm run data` (runs `school_maps.py`) | gitignored. |
| Volunteer jobs, shifts, pins, gear, contacts, SUG link, groups, most needed | `pkg/volunteer_roles.py` (`SUG` :6, `CONTACTS` :7, `MOST_NEEDED` :9, `PARK_SHIFTS` :11, `GROUPS` :15, `ROLES` :25) | hand, then `npm run data` | Job ids are referenced from TypeScript (section 3). |
| Per-job "what happens when" timelines | `pkg/build_volunteers.py` (`timeline()` kinds :116-190, `SHOW` :113, hand shapes :15-17) -> `site/src/data/volunteers.json` | `npm run data` | Timeline kinds are named after Miamisburg gates (`gate_a`, `gate_b`, ...). |
| SignUpGenius open spots | `site/src/data/sug_open.json` | `cd pkg && python3 sug_status.py <export.pdf> ../site '<as of>'` | `MAP` :27 maps SUG item titles to job ids; `COVERED`/`ONE_PER_SLOT` :42-43; `band()` name cleanup. |
| SignUpGenius roster (Control -> Sign-ups) | `internal/src/data/roster.enc.json` | `cd pkg && python3 sug_roster.py <export.pdf> ../internal [WORD]` | Default key is parsed out of `backend.ts` (section 3). Re-run when the control word changes. |
| Field logos | `site/public/logos/<slug>.png` | `cd pkg && python3 band_logos.py <cards dir>` | Expects 3x3 social cards in performance order; `EXHIBITION_CARDS` in the script. |
| Exhibitions (non-scored slots, logo, small vehicle park) | `site/src/lib/site.ts:44-48` `EXHIBITIONS` | hand | Also on the public schedule and Control's field logo. |
| Parking posts and gate descriptions | `site/src/lib/site.ts:101-114` `POSTS` | hand | Post ids must match gate names in `site.json` and `JOB_POST`. |
| Job -> parking post | `internal/src/lib/vol.ts:33` `JOB_POST` | hand | |
| Spectator lanes | derived from bay names in `site.json` by regex (`site/src/lib/site.ts:129`) | from the plan | Bay names must look like `B4N (35): spectators` / `... handicap`. |
| Volunteer parking | `site/src/lib/site.ts:35-39` `VOL_PARKING`; copy in `site/src/components/VolParking.tsx`, `internal/src/pages/Crew.tsx:104-108` | hand | |
| Setup / teardown tasks | `internal/src/data/setupTasks.ts` (all of it; `TEARDOWN_FROM` :76) | hand | Places, quantities, storage rooms, map dots in site feet. |
| Public info: address, stadium, tickets, programs, concessions, menu, schedule link | `site/src/pages/Info.tsx:13-50`, `MENU` :77-110, menu image `site/public/menu/` | hand | Award session labels at :19; handicap lanes at :28 and :72. |
| Branding: name, date, venue, art, logo, colors, fonts, sponsor | `site/public/brand/*`, `site/src/components/Brand.tsx`, `site/src/styles.css:1,4,94`, `site/src/App.tsx:37`, `site/index.html:7,13`, `internal/index.html:12`, `site/public/manifest.webmanifest`, `site/public/icon.svg`, fonts in `site/src/main.tsx` / `internal/src/main.tsx` | hand | Sponsor also in PDFs: `pkg/school_packets.py:183`. |
| Domains | `site/src/lib/edition.ts:4-5` | hand + Amplify custom domains | |
| Code words | `site/amplify/backend.ts:14-16,24-26` (first values) + SSM `/invitational/role-codes`, `/invitational/crew-code` | console after first deploy | Parameter names are fixed strings (section 3). |
| Crew-page code | `site/tokens/crew-code.txt` (not in git) -> `internal/src/data/crew.json` | `npm run data` (creates one if missing) | Bypassed while `OPEN_CREW = true` (`internal/src/lib/open.ts:2`). |
| QR signs | generated on Control -> Sign-in links; printed PDFs kept outside the repo | Control screen | Remake when a word changes. Sign headings in `Control.tsx:155-164` (`VolSignMaker`). |
| Start-fresh passphrase | `internal/src/pages/Control.tsx:140` | hand | Also written in the comment at :138. |

## 2. Reusable engine

These parts carry over with no or minimal change:

- **Backend**: `Activity` log + `GuidePosition` + `LotStatus`, Lambda authorizer, SSM-held role words, rotation and sign-out.
- **Live state**: `reduce()`, undo, start fresh, alert routing, message targeting, envelope, people table (`internal/src/lib/live.tsx`).
- **Sign-in**: `?t=` links, per-phone identities, name prompt, rehearsal words, QR sign maker, `&s=` sign filter.
- **Volunteer flow**: `#/hello` check-in, check-out bar, job pages driven entirely by `volunteers.json`, recruiting page driven by
  `volunteers.json` + `sug_open.json`.
- **Setup checklist** UI and `TASK` events (only the task list is event data).
- **Parking app** mechanics: arrivals/leaving filtered by post, bay pop-up, truck sheet, lane panel, public "Parking right now".
- **Guide screen** stage machine, reminders, GPS sharing.
- **Control** layout and cards.
- **Maps**: `SiteMap` (pan/zoom SVG over an aerial in site feet), `Layers`, `BandViews`, `LotMap` - all read `site.json`.
- **Event clock** and rehearsal clock (once the 10:00 base is made configurable).
- **Two-site split** with the stamp file, rehearsal mode, Amplify build.
- **Pipeline shape**: KML -> local feet -> model -> `site.json` / packets / volunteers; audit and scoring; SUG PDF parsers (the
  parsers are generic, the title maps are not).

Not reusable as is: `pkg/gen_plans.py`. It is a hand-built model of one campus (coordinates, lot slicing, per-band exceptions,
the Miamisburg arrival road). A new site needs either a new model file or a generalization of it (section 4).

## 3. Hard-coded to Miamisburg inside code

Things that are not in a data file and that a new flavor will trip over. Grouped by what breaks.

### Will break the build or the deploy

| Where | What |
|---|---|
| `site/amplify/backend.ts:14`, `:24`; `site/amplify/functions/token-auth/handler.ts:17` | SSM parameter names `/invitational/role-codes` and `/invitational/crew-code` are fixed. SSM names are unique per account and region, so a second backend (another flavor, or another Amplify branch) in the same account/region will fail to create them. Make the name include the app/branch or a flavor id. |
| `pkg/build_site_data.py:10`, `pkg/build_volunteers.py:9`, `pkg/school_maps.py:11`, `pkg/school_packets.py:5` | Plan file `out/plan_north_flip_b_expected.json` / `PLAN='north_flip_b'`. |
| `pkg/build_site_data.py:95` | Simulation page is cut out of `out/miamisburg_plans_compare.html` (string-searched for `const ALL=`). |
| `pkg/build_site_data.py:14` and 7 other scripts | Aerial filename `base/MHS_campus_ortho_clean.jpg`. |
| `pkg/sug_roster.py:13` | Default passphrase is regex-parsed from `backend.ts` (`control: '...'`); breaks if that line's format changes. |
| `pkg/sug_status.py:27`, `pkg/sug_roster.py` `band()` | SUG item titles and band-name cleanup (`Exhibition: Lakota West Football`, `Marching Royals`) are this event's. Unmapped titles are printed, not fatal. |

### Event identity, date and venue in copy

| Where | What |
|---|---|
| `site/src/App.tsx:37` | Header: "Miamisburg / Invitational / Oct 24, 2026 · Miamisburg High School". |
| `site/src/components/Brand.tsx:12`, `:45`, `:64-68` | Art alt text, footer line, Kettering Health sponsor block. |
| `site/src/pages/Home.tsx:8`, `:10`; `Info.tsx:13`; `Volunteer.tsx:51`; `internal/src/pages/Hello.tsx:31`, `:44`; `Crew.tsx:32`, `:34` | "Saturday, October 24, 2026" written into page heads. |
| `site/src/pages/Info.tsx:19`, `:27-28`, `:45-50`, `:72`, `:77-110` | Award session class labels, Gate B / Belvo Rd, handicap Lanes 8 and 10, Holland Field address, ticket prices, CompetitionSuite link, boosters' concessions, menu. |
| `site/src/pages/School.tsx:36`, `:41`, `:53`, `:61` | PDF filename and print line with event name; host band "band room" wording. |
| `site/src/pages/Volunteer.tsx:42`, `:52`, `:75` | "outside the band room at 8:00 AM ... 9:00 PM awards"; "Twenty-one visiting bands"; contacts picked by index `VOL.contacts[0]` and `[2]`. |
| `site/src/components/VolParking.tsx:1-18`, `site/src/lib/site.ts:35-39`, `internal/src/pages/Crew.tsx:104-108`, `:143`, `:159` | Calvary Baptist Church, Gebhart Church Rd, Gate E, bus lot path, band room, Athletics Hallway. |
| `internal/src/pages/Hello.tsx:27` | "volunteer check-in table (outside the band room)". |
| `site/index.html:7`, `:13`; `internal/index.html:12`; `site/public/manifest.webmanifest` | Titles, description, app name. |
| `site/src/lib/edition.ts:4-5` | Both domains. |
| `pkg/build_site_data.py:90` | `site.json` `title`, `date`, `tz`, `t0`, `version`. |
| `pkg/school_packets.py:34`, `:44-60`, `:183`, `:194`, `:197` | Critique form link, good-to-know (Viking Conference Room, music repair vendor, hospital), sponsor, "Miamisburg Invitational" and date in PDF headers. |
| `pkg/volunteer_roles.py:1-25` and role texts | All job text, contacts, SUG URL. |
| `pkg/template.html:3` | Simulation page title. |

### Time base and day window

| Where | What |
|---|---|
| `site/src/lib/clock.ts:15-16` | Rehearsal clock parsing: minutes after 10:00; a bare hour below 8 is PM. |
| `site/src/lib/site.ts:60` | `fmtT` adds 10 hours. `site.json` `t0` exists but is never read. |
| `pkg/gen_plans.py:35`, `pkg/build_volunteers.py:20,23`, `pkg/school_packets.py` `fmt`, `pkg/sug_roster.py` `tmin`, `pkg/school_maps.py`, `pkg/score.py`, `pkg/audit2.py`, `pkg/snap.py` | Python `T()` / `fmt()` all assume 10:00. |
| `site/src/App.tsx:44` | Clock badge shows only from 7:00 AM (-180) to 11:00 PM (780). |
| `site/src/lib/clock.ts:39` | `isShowDay` window -600 .. 840. |
| `internal/src/pages/Crew.tsx:46-48` | "First up on Saturday" before 7:00 AM (-180); the word "Saturday" too. |
| `internal/src/data/setupTasks.ts:76` | `TEARDOWN_FROM = 675` (~9:15 PM). |
| `internal/src/pages/Control.tsx:202` | Setup card hides after 4:00 PM (360) once complete. |
| `pkg/build_site_data.py:103`, `pkg/score.py` `TT` | Simulation time clamped to 750 / sampled 0..760 (10:00 AM to ~10:30 PM). |
| `pkg/build_volunteers.py:113` | `SHOW`: break, drum majors, awards times typed in. |
| `internal/src/pages/Guide.tsx:28` | Guides meet the band at warm-up start - 20 min. |

### Site layout assumptions in TypeScript

| Where | What |
|---|---|
| `site/src/lib/site.ts:10`, `:23` | Exactly three warm-up areas: `wu: 'A' \| 'B' \| 'C'`, `warmups: Record<'A'\|'B'\|'C', ...>`. |
| `site/src/lib/site.ts:66-89` (`directions()`) | Truck/bus directions text per area `A/B`, `C`, `L`, naming Gate A/C/D, Belvo Rd, Gebhart Church Rd; x thresholds `< 0`, `> 1500` pick the road (:72). |
| `site/src/lib/site.ts:97` (`onCampus`) | Campus box `y < 372`, `40 < x < 1540` in site feet. |
| `site/src/lib/site.ts:101-114` | `POSTS`: Gate A-E, Truck lots, Student crossing, Check-in A/B and C, Spectator lot, Shuttle, Roaming, with Miamisburg descriptions. |
| `site/src/lib/site.ts:118`, `internal/src/pages/Control.tsx:24` | "Visiting school" = a band with trucks (`trucks.length > 0`). A small band that brings no truck would vanish from Arrivals/Leaving and from Control's trucks-in and director check-in counts. Use an explicit `host` flag instead. |
| `site/src/lib/site.ts:129` | Lanes parsed from bay names `B<n>[a-z][N/S] (<count>): spectators|handicap`; lane id `HC` is special. |
| `internal/src/lib/live.tsx:159`, `:162`; `site/src/components/BandViews.tsx:128` | Field staging point `[677,-379]` and visitor stands `[805,-540]` in Miamisburg feet. |
| `internal/src/components/LotMap.tsx:30`, `:44` | Bay name suffix ` (evening)`; "Truck Lot A/B/C" labels from `lotLabel` regex `^Lot ([ABC])`. |
| `internal/src/pages/Staff.tsx:124` | Help text "Lane 2 starts Closed: it is truck Lot B until the trucks leave". |
| `internal/src/pages/Guide.tsx:55` | "band entrance (north end of the stadium)". |
| `site/src/components/BandViews.tsx:19` | Extra "Exhibition" schedule row only for `b.name === 'Lakota West'`. |
| `site/src/components/BandViews.tsx:31-52` | Points of interest from the Oct 20 KML (hospitality, restrooms, flag pole, picnic, dumpsters). |
| `site/src/lib/site.ts:44-48` | `EXHIBITIONS`: Miamisburg color guards, Lakota West Football Band. |

### Site layout assumptions in Python (besides `gen_plans.py`)

| Where | What |
|---|---|
| `pkg/kml2json.py:2`, `pkg/build_site_data.py:17` | Origin `lat0=39.6276, lon0=-84.2608` for the local feet frame (also used for GPS on Control). |
| `pkg/build_site_data.py:21-35` | `LAYERS` read by KML feature names (`Warm Up A/B/C`, `Performance Field`, `Prop Staging Area 1`, `Gate *`, ...); dumpsters typed as coordinates. |
| `pkg/build_site_data.py:43` | `first_gate()` campus box `y < 345, -60 < x < 1480`. |
| `pkg/build_site_data.py:68` | Bay lookup special-cases `Lakota West`; `directorCheckin` maps areas `A/A2/B` -> AB, `C/L` -> C. |
| `pkg/build_volunteers.py:15-17`, `:33`, `:35`, `:59` | Hand-drawn shapes (Truck Lot B, truck posts), Lakota West lot text, campus box, Gate E side. |
| `pkg/gen_plans.py:42-75`, `:80-215`, `:529` | Band table, special cases for named bands (`Lakota West`, `Lebanon`, `Olentangy`, `Fairborn`, `Kings` appear 4-17 times each), gates, drive, lots, host `HOST='Miamisburg'`. |
| `pkg/bandmaps.py:24`, `pkg/score.py` | Host band filtered by name / by `'host'` in the entity name. |

### Role and job ids referenced from code

| Where | What |
|---|---|
| `internal/src/lib/vol.ts:33` | `JOB_POST` maps job ids (`gate-a`, `gate-b2`, `crossing`, `director-checkin-ab`, ...) to posts. |
| `site/src/pages/Volunteer.tsx:14`, `:23` | `PARKING_POST` exclusion list; `WALKUP = ['setup-crew']`; `bakers` special case. |
| `internal/src/pages/Hello.tsx:9-17` | Hidden jobs (`parking-manager`, `competition-manager`); group `parking`; id prefix `director-checkin`; `band-guide`. |
| `internal/src/pages/Crew.tsx:90-99` | `CONCESSIONS` ids and "where to go after check-in" text per job. |
| `internal/src/lib/vol.ts:39-45` `landAfterCheckIn` | `band-guide` -> guide screen, `setup-crew` -> checklist. |
| `internal/src/components/Signups.tsx:19` | `ITEMS_ONLY = ['Bake Sale Items']`. |

### Secrets and words in client code

| Where | What |
|---|---|
| `internal/src/lib/auth.ts:46` | Rehearsal `LOCAL` map includes the first crew word, so it is in the internal bundle (it is also on the printed sign). |
| `internal/src/pages/Control.tsx:158`, `:161` | Help text names the first crew word. |
| `internal/src/pages/Control.tsx:138`, `:140` | Start-fresh passphrase in plain text. |
| Storage prefix `invitational.*`, `BroadcastChannel('invitational')` | Only collides if two flavors are rehearsed on the same origin (same localhost port). |

## 4. What changes for 26 bands on site at once

The Miamisburg model staggers bands so bays are reused: early (A/AA) trucks leave around 5:15 and late bands take their space; Lot B
lanes open to spectators when trucks leave; a band's time on site is roughly check-in -30 min to after its awards. With 26 smaller
bands all present together:

- **Bays**: every band needs its own bay for the whole day. `gen_plans.py`'s layout logic (flip, `LOTA_SPLIT`, handoffs, `EARLY_OUT`,
  `LAST3`, bay `t0/t1` windows) does not apply. Expect to write a new layout section; keep the entity/legs/timeline output format so
  everything downstream still works.
- **Spectator lanes**: if no lane changes use during the day, no bay needs `t0`, `laneNow()` simply defaults to Open, and the
  "Lane 2 starts Closed" help text must go.
- **Bus lot**: peak demand is every bus at once. The model's bus lot logic and audits still help; check capacity first.
- **Smaller bands**: some may bring only a trailer or nothing. Fix the `trucks.length > 0` definition of a visiting school
  (section 3) before anything else, and check `arrivalOf()` / `bayStatus()` for bands with no vehicles.
- **Warm-ups**: the type allows exactly three areas (A/B/C). More areas, or no rotation, means widening the type and
  `build_site_data.py` `LAYERS.warmups`.
- **Schedule shape**: two awards sessions are assumed (`spectators.awards: [number, number]`, Info labels, `awardsOf()` fallback,
  `AWARDS1/2`, drum-major times in `SHOW`). One session or three needs code changes.
- **Parking app load**: 26 arrivals in a short window. Arrivals lists sort by planned arrival and filter by gate; check that each
  gate post's list stays short enough to use, and consider more director check-in posts (they are posts in `POSTS` with `gates`).
- **Guides**: one guide per band is already the model; 26 guides means 26 phones on the guide word and 26 GPS rows (fine for the backend).
- **Control**: the bands table, overdue list and live map all scale by band count; the map gets crowded. Field logo still works if
  each band has a logo file.
- **Simulation**: 26 bands at once means many more simultaneous entities; the page and `score.py` should cope but check load time
  of `sim/index.html` (the plan JSON is embedded).

## 5. Steps for a new flavor (one possible order)

1. Decide the multi-flavor setup (section 6) and the domains.
2. Draw the new site in Google Earth with the same feature naming where possible; make the aerial and `ortho.json`; set the
   origin lat/lon.
3. Build the plan model for the new site (new layout in `gen_plans.py` or a new generator writing the same JSON format); band table
   from the official schedule; `python3 build_plans.py`; audit until clean.
4. Update the hard-coded spots in section 3 (event name/date/venue, time base if not 10:00, `POSTS`, `JOB_POST`, `EXHIBITIONS`,
   `VOL_PARKING`, `directions()`, `STOPS`, lane regex, visiting-school rule).
5. Write `volunteer_roles.py` and `setupTasks.ts` for the new event; adjust `build_volunteers.py` timeline kinds to the new gates.
6. Branding: art, logo, colors in `styles.css`, fonts, manifest, titles, sponsor (site and PDFs).
7. Backend: change the SSM parameter names, set the first code words in `backend.ts`, deploy, then set real words in the console.
8. `cd site && npm run data`, build both apps, rehearse locally with `?clock=`, deploy, rehearse with phones, Start fresh.
9. Close to the day: SignUpGenius PDF -> `sug_status.py` and `sug_roster.py`; logos; print QR signs; turn `OPEN_CREW` off if wanted.

## 6. Things to decide for a multi-flavor setup

No recommendation here; these are the options with their tradeoffs.

### Option A: a long-lived branch per flavor

`main` stays Miamisburg; `flavor-x` branches off and changes data and copy in place.

- For: fastest to start; no refactor; each flavor is exactly what shipped. Amplify supports per-branch deploys natively.
- Against: engine fixes must be cherry-picked or merged both ways, and every event-specific line in section 3 is a merge conflict
  waiting to happen. Generated files (`site.json`, packets, stamp) conflict constantly. The SSM parameter names collide as soon as a
  second branch deploys its backend in the same account and region. Jarrett already rejected a branch-based split for public vs
  internal for similar reasons (Oct 20).

### Option B: config-driven event folder in one repo

Move everything event-specific into `events/<flavor>/` (event config: name, date, tz, base hour, domains, sponsor, contacts, posts,
exhibitions, volunteer parking; plus `volunteer_roles`, setup tasks, KML, aerial, brand assets, generated data). Build with
`EVENT=<flavor>`; the engine reads the config instead of constants.

- For: one engine, fixes reach every flavor; the hard-coded list in section 3 becomes a checklist of config keys; clean place for
  the next event after this one.
- Against: the most up-front work: roughly the whole of section 3 to extract, `site.json` and Vite imports to make dynamic or
  per-build, Amplify apps per flavor (2 per flavor with the public/internal split) and the stamp trick per flavor. `gen_plans.py`
  does not become config-driven by moving constants; the layout is code per site, so each flavor still needs its own model module.
  Risk of breaking the working Miamisburg build while refactoring, so it needs a regression check (rebuild Miamisburg, diff outputs).

### Option C: a copy of the repo per event

Clone into a new repo, rename, edit freely.

- For: complete isolation; nothing can break Miamisburg; separate AWS backend and SSM names by default if deployed to a different
  account (the names still collide in the same account and region); simplest mental model for a one-off event.
- Against: two codebases drift immediately; improvements made under event-day pressure in one never reach the other unless ported
  by hand. A third event means a third copy or a later consolidation anyway.

### Option D: hybrid (shared engine package + thin event repos or folders)

Extract the engine (backend, live state, screens, maps, pipeline scaffolding) into a shared package or a git submodule; each event
supplies data, copy, brand and its plan model.

- For: the clean long-term shape if flavors keep coming; event repos stay small.
- Against: the most engineering for the least immediate payoff; packaging React screens plus a Python pipeline plus an Amplify
  backend as a reusable unit is real work; versioning between engine and events becomes its own task.

### Other questions to settle whichever option is chosen

- One AWS backend per flavor, or one shared backend with an event id on every record? (Today the log has no event field; a shared
  backend would also need per-event code words.)
- Keep the two-site public/internal split per flavor (two Amplify apps each), or serve both from one app per flavor?
- Is the 10:00 AM base hour a config value, or is it kept and the new event's times expressed relative to it?
- Generalize `gen_plans.py` (lots and bays from KML plus a small rules file) or write a new model per site?
- Where do brand assets and the sponsor live, and does the PDF packet get the new branding too (Miamisburg's PDFs were not rebranded)?
- Who owns the code words and the SSM console for the new event?

## 7. What the AA Championships taught (Nov 2026)

The AA show was built as a copy of the Invitational repo (option C). It worked, and the two codebases drifted at once: none of the
AA fixes went back. The late and day-of changes are listed in
[`../events/2026-11-07-msba-class-aa-championships/WRAPUP.md`](../events/2026-11-07-msba-class-aa-championships/WRAPUP.md);
for choosing between the options above, the main lessons are:

- Plan for **live edits without a deploy**: setup tasks, table and post locations, job notes and banners all changed on the day.
- **Import official schedules** (CompetitionSuite logistical pages) for prelims and finals, and switch to finals from Control.
- Keep **event rules** (draw order, finals size, retreat) in event data, confirmed by the people running the show.
- Show **which code words work now** on Control, and warn about gaps in the event word's window.
- **One command rebuilds every output** after a map or data change (site data, packets, job pages, printouts).

