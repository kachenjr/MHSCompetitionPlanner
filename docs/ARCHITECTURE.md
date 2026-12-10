# Event app: architecture

## Layout since Dec 10, 2026 (read this first)

The rest of this document was written for the Invitational repo (Oct 24, 2026) and its paths are that repo's. The app works the
same way here; only where things live changed. One engine builds one event at a time, picked with `npm run event <id>`
(the link `engine/current-event`, or `EVENT=<id>` on Amplify).

| Then (Invitational / AA repo) | Now |
|---|---|
| `site/`, `internal/`, `pkg/`, `tools/`, `tests/` | `engine/site/`, `engine/internal/`, `engine/pkg/`, `engine/tools/`, `engine/tests/` |
| `site/src/data/*.json` (site, packets, volunteers, sug_open) | `events/<id>/app/*.json`, imported as `@event/app/...` |
| `internal/src/data/` (setupTasks.ts, crew.json, roster.enc.json, shift_names.json) | `events/<id>/app/` (setup logic: `engine/internal/src/lib/setup.ts`) |
| `internal/src/data/stamp.json` | `engine/site/stamps/<id>.json` and `engine/internal/stamps/<id>.json` (`scripts/stamp.mjs`) |
| `site/public/` | `events/<id>/public/` on top of `school/public/` (the aerial, the sponsor logo) |
| `site/src/lib/event.ts` constants, `edition.ts` domains | `events/<id>/event.json` (read by `site/src/lib/event.ts`) |
| `POSTS`, `directions()`, `VOL_PARKING`, `EXHIBITIONS` in `site/src/lib/site.ts`; `JOB_POST` in `vol.ts`; `NOTICE` | `events/<id>/app/places.ts`, built from `school/school.ts` (`FIELD_POSTS`, `fieldDirections`, `VOL_PARKING_SPOTS`) |
| Info page cards (parking, menu, tickets) | `events/<id>/app/content.tsx` (`EventInfo`) |
| `site/src/lib/finals.ts` rows | `events/<id>/app/finals.ts` |
| Sponsor in `Brand.tsx` | `school/school.ts` `SPONSOR`, shown when `event.json` `sponsor` is true |
| Titles, icons, colors in `index.html`, `styles.css` | `event.json` `html`, `brand`, `theme` (`engine/vite-event.ts` fills `{{...}}` in `index.html`) |
| `pkg/data/*.kml`, `kml*.json`; `pkg/base/` | `school/kml/`, `school/base/` |
| `pkg/out/plan_<PLAN>_expected.json` | `events/<id>/out/` (`engine/pkg/ev.py` has every path; `PLAN` = `event.json` `pipeline.plan`) |
| `pkg/volunteer_roles.py`, the plan model (`gen_plans.py`, `gen_aa.py`) | `events/<id>/pipeline/` |
| `site/tokens/crew-code.txt` | `events/<id>/tokens/crew-code.txt` (not in git) |
| SSM `/invitational/...`, `/aa-championships/codes` | `event.json` `backend.codesParam` (new events: `/mhs/<id>/codes`) |
| Storage keys `invitational.*` | `<event.json storage>.*` (AA keeps `invitational`) |
| `npm run data` (a chain of scripts with `../site`) | `npm run data` = `engine/pkg/data.sh` for the current event |
| One branch, `main`, deploys | Each event deploys from `live/<id>` (`docs/RELEASING.md`) |

---

How the band-competition event app fits together, as built for the Miamisburg Invitational (Oct 24, 2026). Written from the
code in `site/`, `internal/` and `pkg/`; the reasons behind most of it are in `DECISIONS.md` next to this file.

## The pieces

```
pkg/ (Python, offline)                     site/ (public app, owns the backend)        internal/ (staff app, frontend only)
  KML + aerial -> plan model -> JSON  ---->  src/data/*.json, public/*           <----  imports site/src via @site,
  director packets, maps, PDFs                React pages: home, schools, info,         serves site/public as its public dir
  volunteer roles + timelines                 volunteer, sim                            staff / guide / Control / crew / hello / setup
  SignUpGenius PDF import                    amplify/ = AppSync + DynamoDB + Lambda  <----  same backend (copied amplify_outputs.json)
```

| Part | What it is | Runs where |
|---|---|---|
| `pkg/` | Python model of the site: lots, bays, routes, every vehicle and band group minute by minute; exports the data the sites read | Jarrett's machine, by hand |
| `site/` | Public site. React 19 + Vite + TypeScript, hash routes. Also holds the Amplify Gen 2 backend (`site/amplify/`) | Amplify app 1 |
| `internal/` | Staff and volunteer site. Same stack; imports every public page and data file from `site/` | Amplify app 2 |

Both sites are static bundles. The only server pieces are one AppSync API, three DynamoDB tables and one Lambda authorizer.

## Two sites

| | Public (`site/`) | Internal (`internal/`) |
|---|---|---|
| Who | Visiting schools, families, prospective volunteers | Parking crew, band guides, Control, checked-in volunteers, setup crew |
| Domain | `invitational.miamisburgboosters.org` | `internal-invitational.miamisburgboosters.org` (`site/src/lib/edition.ts`) |
| Staff code in bundle | None. Staff routes render a "moved" card; `?t=` and `?crew=` links are forwarded to the internal site (`site/src/main.tsx`) | All of it |
| Backend use | Read-only: `LotStatus` via the public API key (`site/src/lib/publicLot.ts`) | Read/write with a role code word (`internal/src/lib/backend.ts`) |
| Home page | Two choices: visiting school / general info | The volunteer recruiting page with a "find your job" link on every job (`internal/src/pages/InternalHome.tsx`) |

How `internal/` shares `site/` (see `internal/vite.config.ts`):
- `@site/...` resolves to `site/src/...`; `publicDir` is `site/public` (sim, packets, maps, brand, logos).
- `internal/node_modules` is a symlink to `site/node_modules` (`npm run link`, run automatically by `predev`/`prebuild`).
- Amplify only rebuilds an app whose folder changed. `site/scripts/stamp-internal.mjs` writes a content hash of `site/src`,
  `site/public` and `site/package*.json` to `internal/src/data/stamp.json`; committing that file is what makes the internal app rebuild.

## Routes

All routes are hash routes (`#/...`), so both builds use `base: './'` and work from any path or from disk.

### Public (`site/src/App.tsx`, `publicPage()`)

| Route | Page | Data |
|---|---|---|
| `#/` | Home: event art, "I'm with a visiting school" / "General information", sponsor | none |
| `#/schools` | School picker with search, class, perform time | `site.json` bands |
| `#/school/<slug>` | Director packet: schedule, good-to-know, numbered stops each with its own zoomable map, PDF download, simulation link | `site.json`, `packets.json`, `public/packets/<slug>.pdf` |
| `#/info` | Performance schedule (bands + awards + exhibitions), "Parking right now" (live, hidden if nothing posted in 4 h), spectator parking map, concessions menu, tickets | `site.json`, `LotStatus`, `MENU` in `Info.tsx` |
| `#/volunteer` | Recruiting (unlisted): jobs by group, open SignUpGenius spots, Sign up button, volunteer parking | `volunteers.json`, `sug_open.json` |
| `#/signin`, `#/staff`, `#/guide`, `#/control`, `#/crew` | "Moved to the internal site" card | |
| anything else | Home | |

Static pages served from `site/public/` on both sites:
- `sim/index.html` - the simulation player for the chosen plan. URL params (added by `pkg/build_site_data.py`): `t` (minutes after
  10:00), `cars=1` (show spectator cars), `cx`,`cy`,`z` (center and zoom in site feet), `play=1`, `mark=x,y,label;...` (pink markers),
  `embed=1` (compact, for iframes).
- `packets/<slug>.pdf`, `packets/<slug>_vehicles.jpg`, `packets/<slug>_band.jpg`, `map/ortho.jpg`, `logos/<slug>.png`, `menu/`, `brand/`.

### Internal (`internal/src/App.tsx`)

| Route | Page | Who |
|---|---|---|
| `#/` | Volunteer page + "find your job" (`InternalHome`) | anyone |
| `#/hello`, `#/hello/change` | Volunteer self check-in: first name -> job -> confirm -> lands on the right screen; "welcome back" if already in | needs a session (any role); otherwise says "scan the QR" |
| `#/crew`, `#/crew/<job>` | Day-of job page: "When you get here", right now / next (from the plan), shifts, duties, gear, map pins, embedded simulation ("Watch your post"), who to call | anyone while `OPEN_CREW = true` (`internal/src/lib/open.ts`); else the crew code |
| `#/signin` | Type a code word | anyone |
| `#/staff` | Parking app: pick job/post; Arrivals (Trucks in / Director here), Leaving (Left site + undo), Spectator lanes, Lot map (tap bay / truck), Activity | `staff`, `control` |
| `#/guide` | Band guide: pick band; stage card with countdown (meet band -> warm-up -> field -> done), 5-minute and "now" alerts, optional GPS, route map, schedule | `guide`, `control` |
| `#/control` | Control: stats strip; tabs Live map / Bands & people / Sign-ups / Activity / Sign-in links; side: needs attention, spectator lot, setup progress, send message, inbox, latest | `control` only |
| `#/setup`, `#/setup/setup`, `#/setup/teardown` | Setup / teardown checklist ("I'm on it" / "Done") | any signed-in role |
| every public route | Same pages as the public site | anyone |

`control` can open every role's screen. A screen for another role shows "This screen is for another role". A live connection
(`LiveProvider`) is opened only on `staff`, `guide`, `control` and `setup` screens; it also wraps the header so the message envelope works.

## Roles and sign-in

### Roles

| Role | Label / phone identity | Home | Code word |
|---|---|---|---|
| `staff` | Parking staff, "Parking 7F3" | `#/staff` | `staff` in SSM `/invitational/role-codes` |
| `guide` | Band guide, "Guide 7F3" | `#/guide` | `guide` in the same parameter |
| `control` | Control | `#/control` | `control` in the same parameter |
| `crew` | Volunteer | `#/hello` | SSM `/invitational/crew-code` |

First values are in `site/amplify/backend.ts` (see that file; they are not repeated here). After the first deploy the console value
wins: a deploy keeps it unless the text in `backend.ts` changes.

### How a code word becomes a session

1. The word arrives as `?t=WORD` (QR sign or texted link) or is typed on `#/signin`. Case, spaces and punctuation are ignored (`normCode`).
2. `signInWithCode()` (`internal/src/lib/auth.ts`) tries `staff`, `guide`, `control`, `crew` in turn: for each it makes a 1-row
   `Activity.list` call with the header `role:WORD`. The first role the server accepts wins.
3. The Lambda authorizer (`site/amplify/functions/token-auth/handler.ts`) reads both SSM parameters (cached 2 min), allows a word or a
   list of words per role, and returns a 300 s TTL on success. So a changed word takes effect within about 10 minutes.
4. The session `{token: "role:WORD", role, name: "Parking 7F3", display?}` is stored. The phone identity suffix is random, kept per role,
   so signing in again keeps the same post / band.
5. On first use of a live screen the person types their name (`NamePrompt`); a `HELLO` activity tells Control who holds the phone.
6. Any API call rejected as unauthorized signs the phone out with "the code word for your crew was changed" (`rejected()` in `backend.ts`).

After a `?t=` sign-in (`internal/src/main.tsx`): Control goes to `#/control`; any other role goes to `#/hello` unless this phone is
already checked in as a volunteer, in which case it goes to its role home. A `crew` word scanned on a phone already signed in as
staff/guide keeps the staff session and opens `#/hello`.

### QR signs and the `&s=` marker

Control -> Sign-in links makes links and printable QR cards for the three crew words, plus the volunteer check-in sign (`VolSign`)
with a heading picked from EVERYONE ELSE / PARKING / DIRECTOR CHECK-IN / BAND GUIDES. `volLink(word, sign)` builds `?t=WORD&s=SIGN`.
Only `s=dci` is used: `consumeUrlCode()` stores it in sessionStorage (`invitational.sign`) and `#/hello` then lists only the two
director check-in jobs. Without it the job list depends on the role: staff word = parking jobs + director check-in, guide word =
band guide, crew word = everything except parking and director check-in. "Show every job" is always offered.

### Rehearsal (local) codes

With no `amplify_outputs.json` next to the page, `checkToken()` returns `'local'` and the words in the `LOCAL` map in `auth.ts`
(`PARKING`, `STAFF`, `GUIDE`, `CONTROL`, `CREW`, plus the first crew word) sign in without a server.

### Crew-page code (separate from the above)

`?crew=CODE` is checked against `internal/src/data/crew.json` (`crewHash` = sha256 of the code in `site/tokens/crew-code.txt`,
not in git, created by `build_volunteers.py` if missing) and remembered in localStorage. Currently bypassed by `OPEN_CREW = true`.

### Browser storage keys

| Key | Store | Holds |
|---|---|---|
| `invitational.session` | localStorage and sessionStorage | the session; sessionStorage is read first, so a tab signed in by its own link keeps that identity (lets one computer run several roles) |
| `invitational.tag.<role>` | localStorage | this phone's 3-character identity per role |
| `invitational.names` | localStorage | typed name per identity |
| `invitational.sign` | sessionStorage | which QR sign was scanned (`dci`) |
| `invitational.vol` | localStorage | volunteer check-in record `{name, job, at, out?}` |
| `invitational.crew` | localStorage | crew-code hash once entered |
| `invitational.msgRead.<identity>` | localStorage | newest message seen (envelope unread count) |
| `invitational.rosterWord` | sessionStorage | word typed to unlock the Sign-ups roster |
| `invitational.clock` | sessionStorage | rehearsal clock `{startT, realStart, speed}` |
| `gps`, `warn:<band>:<t>:<lead>` | sessionStorage | guide GPS toggle; reminders already fired |
| `invitational.log`, `.pos`, `.lot` | localStorage | rehearsal-mode backend (activity, positions, lot status); `BroadcastChannel('invitational')` syncs tabs |

## Backend

`site/amplify/data/resource.ts`, `site/amplify/backend.ts`:

| Table | Shape | Auth |
|---|---|---|
| `Activity` | Append-only event log: `kind, band, bay, truck, to, text, data (JSON string), actor, actorName, actorRole, at` | Lambda authorizer (any valid role word) |
| `GuidePosition` | One row per guide phone (`id` = phone identity), `band, lat, lon, acc, at`; upserted every ~15 s while sharing | Lambda |
| `LotStatus` | Public snapshot: one row per spectator lane (`id` = lane, status open/filling/full/closed) plus `id: 'lot'` (full/open) | Lambda write; public API key read only (365 days) |

- No user pools. The authorizer only knows roles, not people. Any valid word, including the crew word printed on the volunteer
  sign, can read and write every record; the screens keep people to their role.
- `kind` is a free string, so new event kinds need no backend change (the comment in `resource.ts` lists only the early ones).
- Every client subscribes to `Activity.onCreate` and `GuidePosition.onCreate/onUpdate`; on connect it lists the whole log (pages of 1000).
- `data.et` is stamped on every write with the event clock (`nowT()`), so rehearsal-clock runs record plan-time, not wall time.
- No offline queue: a failed write shows "Not saved" and the person taps again.

## The live activity log

`internal/src/lib/live.tsx` `reduce(acts)` rebuilds the whole live state from the log on every change:
1. Collect every `UNDO`'s `data.target`; undone events are skipped (an `UNDO` of an `UNDO` is not supported).
2. Sort by `at`. Find the latest non-undone `RESET`; ignore everything before it except `HELLO` (typed names survive).
3. Every event updates `people[actor]` (name, role, last action), even an undone one.
4. Apply the kinds below. `feed` = the surviving events, newest first.

| Kind | Written by | Fields | Effect in `reduce()` |
|---|---|---|---|
| `TRUCKS_IN` | Parking (gate Arrivals, bay pop-up), Control | `band` | `trucksIn[band]`: the school's trucks are on site; the bay fills |
| `CHECKIN` | Director check-in posts ("Director here"), any staff in the school sheet | `band` | `checkins[band]`: the director checked in (separate from trucks) |
| `BAY_LEFT` | Bay pop-up | `bay` (= band name) | `bays[bay] = left` |
| `BAY_ISSUE` | Bay pop-up | `bay`, `text` (note), `data.actualBand` | `bays[bay] = issue`; alerts everyone |
| `BAY_CLEAR` | Bay pop-up | `bay` | removes the bay state |
| `BAY_BACK` | Bay pop-up ("trucks are back") | `band` | removes the bay state and every truck-gone mark for that band |
| `BAY_RESET` | Bay pop-up ("reset to empty") | `band` | as `BAY_BACK`, and clears `trucksIn` |
| `TRUCK_GONE` | Tap a truck on the lot map | `truck` (vehicle id), `band` | `trucks[id].gone`; last one gone = bay shows left |
| `TRUCK_BACK` | Truck sheet undo | `truck` | removes the gone mark |
| `CHECKOUT` | Parking "Left site" | `band` | `checkouts[band]`: the school has left (undo = `UNDO` of it) |
| `GUIDE_ASSIGN` | Guide picks / drops a band | `band` or null | `guides[actor] = band` |
| `BAND_MOVE` | Guide stage buttons | `band`, `data.to` (`lot`, `wu`, `staging`, `perform`, `lot2`, `stands`, `buses`, `done`), `data.label` | `bandLoc[band]`; Control draws a purple dot at that stop when there is no fresh GPS |
| `POST` | Parking job picker; volunteer check-in for parking jobs | `text` (post id) or empty, `data.job` | `posts[actor]` |
| `LANE` | Spectator lanes panel | `bay` (lane id), `text` open/filling/full | `lanes[id]`; also copied to `LotStatus` |
| `LOT_FULL` | "Spectator lot is FULL" switch | `text` full/open | `lotFull`; alerts parking and Control; copied to `LotStatus` row `lot` |
| `VOL_IN` | `#/hello` check-in | `text` (job id), `actorName` | `vols[actor]` |
| `VOL_JOB` | "I'm working a different job", "This is my post" | `text` (job id) | updates `vols[actor].job` |
| `VOL_OUT` | Check out bar | `text` (job id) | `vols[actor].out` |
| `TASK` | Setup checklist | `text` on/done/open, `data.task`, `data.phase` setup/teardown | `tasks['phase:task']`; `open` deletes it |
| `MESSAGE` | Control "Send a message" | `to` = `all` / `role:<role>` / `user:<identity>`, `text` | feed + inbox + envelope for matching phones |
| `HELLO` | First live screen after a name is typed | `actorName` | people table only; kept across `RESET` |
| `UNDO` | Activity log undo, guide "tapped too soon", Leaving undo | `data.target` (activity id) | target is ignored everywhere |
| `RESET` | Control -> Activity -> Start fresh (passphrase) | | everything earlier is ignored; undoing the `RESET` line brings it back. Also writes default lane rows to `LotStatus` |

Who gets buzzed (`shouldAlert`): never your own events or `HELLO`. Messages: if addressed to you. Control: everything except
`GUIDE_ASSIGN`, `POST`, `LANE`, `TASK`. Parking: `CHECKIN`, `TRUCKS_IN`, `BAY_LEFT`, `BAY_ISSUE`, `TRUCK_GONE`, `LOT_FULL`.
Guides: events about their own band except `BAND_MOVE`. Alerts = toast + beep + vibration + system notification when the tab is hidden
(`internal/src/lib/notify.ts`); no service-worker push.

Derived views worth knowing:
- `bayStatus()` (`internal/src/components/LotMap.tsx`): issue > left (checkout / left / all trucks gone) > in > done (past plan
  departure) > late (arrival + 10 min) > soon (arrival - 45 min) > later.
- `laneNow()`: a lane nobody has tapped is Open, except lanes that open later in the plan (bay `t0`), which start Closed.
- Control "Needs attention": issues, trucks overdue, directors not checked in by their check-in time.
- Field logo on Control's map: the band between `perform` and `back_to_trucks` (or until its guide taps done), else an `EXHIBITIONS` slot.

## Event clock

All times everywhere are minutes after 10:00 AM on the event day (`T(h,m) = (h-10)*60+m` in Python, `fmtT`/`nowT` in
`site/src/lib/site.ts` and `site/src/lib/clock.ts`). `nowT()` uses `site.json` `date` and `tz`; `site.json` `t0` exists but is not read.
`?clock=13:20` (24 h or `1:20pm`; bare hours below 8 mean PM) plus optional `&speed=10` runs a tab on a pretend clock until
`?clock=off`. Works on the live site too.

## Data pipeline

`cd site && npm run data` runs, from `pkg/`:
`build_site_data.py ../site` -> `school_maps.py` -> `school_packets.py --site ../site` -> `build_volunteers.py ../site` -> `npm run stamp`.
It reads the plan output; it does not re-run the simulation.

| Step | Command (from `pkg/`) | Reads | Writes | Consumed by |
|---|---|---|---|---|
| KML import | `python3 kml2json.py data/<file>.kml` | Google Earth KML | `data/kml.json` (always this name; later overlays were saved as `kml_v4.json`, `kml_n1..n5.json`) | `gen_plans.py`, `build_site_data.py`, `build_volunteers.py` |
| Plan model | `python3 build_plans.py` (or `PLAN=north_flip_b DEMAND=expected python3 gen_plans.py`) | `data/kml*.json`, band table and geometry inside `gen_plans.py` | `out/plan_<PLAN>_expected.json` (entities, legs, timelines, bays), `out/scorecard.json`, `out/miamisburg_plans_compare.html` | everything below |
| Audit / score | run by `build_plans.py`: `audit2.py`, `score.py` | plan JSON | console, `out/scorecard.json` | Jarrett |
| Site data | `python3 build_site_data.py ../site` | `out/plan_north_flip_b_expected.json`, `out/miamisburg_plans_compare.html`, `base/` aerial | `site/src/data/site.json`, `site/public/map/ortho.jpg`, `site/public/sim/index.html` | every map, schedule, parking app, Control, sim links |
| School maps | `python3 school_maps.py` | plan JSON, `site.json`, aerial | `out/school_maps/<slug>_{vehicles,band}.jpg`, `index.json` | `school_packets.py` |
| Packets | `python3 school_packets.py --site ../site` | plan JSON, `site.json`, school maps | `site/src/data/packets.json`, `site/public/packets/<slug>.pdf` + map JPGs (PDFs need Python Playwright) | `#/school/<slug>` |
| Volunteers | `python3 build_volunteers.py ../site` | `volunteer_roles.py`, plan JSON, `site.json`, KML | `site/src/data/volunteers.json`, `internal/src/data/crew.json` (+ `site/tokens/crew-code.txt` if missing) | `#/volunteer`, `#/crew`, `#/hello`, Control |
| SUG open spots | `python3 sug_status.py <export.pdf> ../site '<as of>'` (manual) | SignUpGenius "Print SignUp View" PDF | `site/src/data/sug_open.json` (counts only) | `#/volunteer` |
| SUG roster | `python3 sug_roster.py <export.pdf> ../internal [PASSPHRASE]` (manual) | same PDF | `internal/src/data/roster.enc.json` (names only, AES-GCM, PBKDF2-SHA256 250k of the control word by default) | Control -> Sign-ups |
| Band logos | `python3 band_logos.py <cards dir>` (manual) | 3x3 social cards in performance order | `site/public/logos/<slug>.png` | Control field logo |
| Stamp | `npm run stamp` (also `prebuild`) | `site/src`, `site/public`, `site/package*.json` | `internal/src/data/stamp.json` | Amplify rebuild trigger |

Legacy, not in the chain: `gen.py`, `build.py`, `audit.py`, `plan.py`, `master.py`, `bandmaps.py`, `snap.py` (stills), `lotc_compare.py`
(Lot C check), `archive/`. `pkg/README.md` describes the older `gen.py` model.

The site reads static JSON at build time (`import raw from '../data/site.json'`): a data change needs a rebuild and deploy.

## Build, stamp, deploy

- Repo: one private GitHub repo, branch `main`. Two Amplify apps, both "monorepo" apps on `main`.
- Public app: app root `site`. `amplify.yml` at the repo root (a copy is in `rootfiles/amplify.yml` here):
  backend phase `npm install` + `npx ampx pipeline-deploy --branch $AWS_BRANCH --app-id $AWS_APP_ID`; frontend phase
  `cp amplify_outputs.json public/` then `npm run build` (`prebuild` = stamp; `tsc -b && vite build`), artifacts `dist/`.
  `npm install`, not `npm ci`: `npm ci` rejects the lock file for the Amplify/CDK packages.
- Internal app: app root `internal`, frontend only. Its build settings are not in this copy of the repo; per `site/README.md` it
  copies the public app's `amplify_outputs.json` so both use one backend. It also needs `site/node_modules` installed (symlinked).
- Backend changes (`site/amplify/`) deploy only with the public app.
- Change in `site/` that the internal site should get: run `npm run build` or `npm run stamp` in `site/` and commit
  `internal/src/data/stamp.json` with the change.
- Local: `cd site && npm run dev` (public, 5173), `cd internal && npm run dev` (5174). `npm run build && npx vite preview` gives a
  rehearsal build with the local backend.

## Where event-specific data lives

| Kind of data | Location |
|---|---|
| Site geometry (lots, lanes, gates, warm-ups, field, paths, POIs) | `pkg/data/*.kml` -> `pkg/data/kml*.json`; aerial `pkg/base/MHS_campus_ortho_clean.jpg` + `pkg/base/ortho.json` |
| Bands, classes, schedule, vehicles, bay assignment, route rules | `pkg/gen_plans.py` (band table, constants, hand-placed coordinates); vehicle counts originally `pkg/data/transportation.csv` |
| Chosen plan and its export | `pkg/out/plan_north_flip_b_expected.json` -> `site/src/data/site.json` |
| Packet text, good-to-know, sponsor in PDFs | `pkg/school_packets.py` |
| Volunteer jobs, shifts, pins, contacts, SUG link | `pkg/volunteer_roles.py`; timelines in `pkg/build_volunteers.py` |
| SUG item -> job mapping, staffing rules | `pkg/sug_status.py` (`MAP`, `COVERED`, `ONE_PER_SLOT`) |
| Parking posts, lane parsing, directions text, volunteer parking, exhibitions | `site/src/lib/site.ts` |
| Job -> parking post | `internal/src/lib/vol.ts` `JOB_POST` |
| Setup / teardown tasks | `internal/src/data/setupTasks.ts` |
| Public copy: info, tickets, menu, address | `site/src/pages/Info.tsx`, `Home.tsx`, `Volunteer.tsx` |
| Branding | `site/public/brand/`, `site/src/components/Brand.tsx`, `site/src/styles.css`, `site/index.html`, `internal/index.html`, `site/public/manifest.webmanifest` |
| Domains | `site/src/lib/edition.ts` |
| Code words | `site/amplify/backend.ts` (first values) + SSM Parameter Store (live values) |
| Crew-page code | `site/tokens/crew-code.txt` (not in git) -> `internal/src/data/crew.json` |
| Roster | `internal/src/data/roster.enc.json` |

`NEW_EVENT_GUIDE.md` lists every one of these with the command that regenerates it, plus the event facts that are hard-coded in code.

## File map

```
amplify.yml                         (repo root on the real repo) Amplify build for the public app
site/
  amplify/backend.ts                SSM parameters for code words, wires authorizer + data
  amplify/data/resource.ts          Activity, GuidePosition, LotStatus schema and auth modes
  amplify/functions/token-auth/     Lambda authorizer ("role:WORD" -> SSM lookup)
  scripts/stamp-internal.mjs        content hash -> internal/src/data/stamp.json
  src/App.tsx, main.tsx             public routes, Brandbar, ClockBadge, ?t/?crew forwarding
  src/lib/site.ts                   site.json types + helpers, POSTS, LANES, directions(), VOL_PARKING, EXHIBITIONS
  src/lib/clock.ts                  event clock and rehearsal clock
  src/lib/publicLot.ts              public LotStatus reader
  src/lib/volunteers.ts             volunteers.json types
  src/lib/edition.ts                public / internal URLs
  src/pages/                        Home, Schools, School, Info, Volunteer
  src/components/                   SiteMap (pan/zoom SVG over the aerial), Layers, BandViews (per-band maps), Brand, VolParking
  src/data/                         site.json, packets.json, volunteers.json, sug_open.json (all generated)
  public/                           brand, logos, map, menu, packets, sim (mostly generated)
  tokens/                           crew-code.txt (not in git)
internal/
  vite.config.ts                    @site alias, publicDir = ../site/public
  src/App.tsx, main.tsx             internal routes, role gating, ?t / ?crew handling
  src/lib/auth.ts                   code-word sign-in, sessions, identities, rehearsal words
  src/lib/backend.ts                cloud (Amplify) and local (rehearsal) backends; event kinds
  src/lib/live.tsx                  reduce(), describe(), alerts, LiveProvider, STOPS, lane defaults
  src/lib/vol.ts                    volunteer check-in, JOB_POST, landing after check-in
  src/lib/crew.ts, open.ts          crew-page code gate and its bypass
  src/lib/notify.ts                 toasts, beep, vibration, notifications
  src/pages/                        Staff, Guide, Control, Crew, Hello, Setup, SignIn, InternalHome
  src/components/                   LotMap, Common (ConnBar, Inbox, Feed, Sheet, NamePrompt, MsgButton), VolBar, VolSign, Signups, Toasts
  src/data/                         setupTasks.ts (hand-edited), crew.json, roster.enc.json, stamp.json (generated)
pkg/
  gen_plans.py                      THE model: band table, lots, bays, routes, timings, spectator cars (PLAN, DEMAND, LOTA_SPLIT, LOTC_ANG...)
  build_plans.py, audit2.py, score.py   run plans, check overlaps / close passes, scorecard, compare page
  build_site_data.py                plan -> site.json, aerial, sim page
  school_maps.py, school_packets.py director packet maps, text, PDFs
  volunteer_roles.py, build_volunteers.py   jobs and per-job timelines
  sug_status.py, sug_roster.py      SignUpGenius PDF import (counts / encrypted names)
  band_logos.py                     field logos from social cards
  kml2json.py                       KML -> local feet
  data/, base/, out/                KML, aerial, generated outputs
  DECISIONS.md                      chronological decision log for this event
```
