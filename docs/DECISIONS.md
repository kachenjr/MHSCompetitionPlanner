# Event app: app-wide decisions

The decisions and principles from `docs/events/2026-10-24-miamisburg-invitational/DECISIONS.md` (the Miamisburg Invitational log, Oct 17-24, 2026) that apply to the app in
general, not to one site or schedule. Each item: the decision, then why. Dates are 2026 and come from the log; "(code)" means the
behavior is in the code but the log does not record when or why.

## Privacy and security

| Decision | Why | Date |
|---|---|---|
| No volunteer names or emails in any public data. The SignUpGenius import writes counts only (`sug_open.json`). | The site's files are public; the SUG export has names and emails. | Oct 20-21 |
| The Sign-ups roster on Control is names only and ships encrypted (AES-GCM, key = PBKDF2-SHA256 of the control word). Control unlocks it with its own sign-in word. | The internal site's JS is public too. | Oct 24 |
| Keep the SUG PDF export out of git. | It has everyone's email. | Oct 21, Oct 24 |
| The crew-page code ships only as a sha256 hash, and only in the internal bundle. | Nothing usable in the public bundle. | Oct 20 |
| Do not publish old sign-in codes in the site for no-code testing. | Would leak live credentials. | Oct 20 |
| Public API key is read-only and covers only `LotStatus`. | Spectators need the lot status without signing in; nothing else. | Oct 20 |
| No user accounts: a Lambda authorizer checks a role code word. | Volunteers sign in once from a text or a QR; no passwords to manage. | Oct 19-20 |
| Any valid word can technically write any record; the screens keep people to their role. Keep the control word to Control. | Accepted tradeoff of role-only auth. Note the crew word is printed on a public sign. | (README) |
| Directors' personal phone numbers stay off the public packets. | Public site; a directors-only page is the idea for next time. | Oct 20 |

## Sign-in

| Decision | Why | Date |
|---|---|---|
| **AA (Oct 29): two codes total.** One day code for every volunteer (placeholder `DOWNBEAT`) that works only from the day before through event night, and the control code (`VALHALLA`) any time. Both in one SSM parameter, `/aa-championships/codes` = `{control, day, dayFrom, dayTo}`; `control` and `day` may be lists. | Per-crew codes were overkill. The real worry is people poking at it at home before the event; a dated window solves that. | Oct 29 |
| After the code: first name -> kind of job (9: Parking & traffic, Band guides, Check-in tables, Setup & teardown, On the field, Hospitality & building, Stands & food, Press box, Money) -> the job -> confirm. A kind with one job skips to confirm. | Two short lists are easier on a phone than one long one. | Oct 29 |
| The job picks the screen: parking jobs and director check-in -> parking app; band guide -> guide screen; everything else -> its job page. "Change job" in the header switches any time with no code; a screen for another job says so and offers "Pick a different job". | The server only knows control vs crew; the phone's role follows the job. | Oct 29 |
| One QR sign for everyone (Control -> Volunteer sign). Replaces the four signs and the per-crew words below. | One table, one sign. | Oct 29 |
| *(Invitational, superseded for AA)* Three crew code words (parking, guides, control); a fourth `crew` role; four QR signs filtered by `&s=`; words as JSON per role in SSM. | | Oct 20-24 |
| Authorizer re-reads SSM every 2 min and keeps the last good codes if SSM fails; accepted sign-ins cached 5 min. | Change a code in the console without a deploy; live in ~10 min. | Oct 20, Oct 29 |
| Phones on a changed code are signed out with "sign in with the new one". | A rotated code must actually lock people out. | Oct 20 |
| Each phone gets its own identity per role ("Parking 7F3") plus the name the person types. | Posts, guide bands and direct messages never mix between two people. | Oct 19-20 |
| Code words are case/space/punctuation-insensitive. | Typed on phones, often read aloud. | (code) |
| If the day code changes, reprint the volunteer sign (Control -> Volunteer sign). If the control code changes, re-run `sug_roster.py` so the roster re-encrypts. | The sign embeds the day code; the roster key is the control code. | Oct 21, Oct 24, Oct 29 |
| Volunteer job pages open without the crew code for now (`OPEN_CREW`). | Testing convenience; flip back when needed. | Oct 20 |
| **Several volunteer words, each with its own window** (`days: [{word, from, to}]` in the codes parameter, alongside the old `day`/`dayFrom`/`dayTo`). A word works while any of its windows is open. | Jarrett: a test word that works now, and the event word from Friday setup. | Nov 3 |
| **Preview word** (`PREVIEW`, in the code on purpose): before Friday 5:00 PM the sign-in page fills it in, with a note that it's safe to poke around and the real code comes at volunteer check-in. A preview session is never sent to the server: it runs on the rehearsal backend (this phone only), with a preview bar on every screen. At Friday 5:00 PM the word stops working, and a preview phone is signed out and forgets its pretend check-in and taps. A real code typed over a preview replaces it completely. | Jarrett: let volunteers see the whole app ahead of time without breaking it. Prefilling the real test word would have put junk in the shared log, the public parking card and guide GPS positions (the reset doesn't clear those). | Nov 4 |

## UX and plain language

| Decision | Why | Date |
|---|---|---|
| "Work first, then cool." | Function before polish on event-day screens. | Oct 20 |
| Volunteers and the public say "spectator lot"; "Lot A/B/C" means where the trucks go. Planning and the simulation can keep internal names. | People should not need the planners' naming. | Oct 20 |
| Every day-of job page starts with "When you get here" (park, check in, who to report to) and ends with who to call. "Not sure what to do next? Ask for Jarrett or Jason." | A first-time volunteer should never wonder what to do first. | Oct 20 |
| Before show day the job page shows "First up on Saturday" instead of countdowns. | Countdowns days early are noise. | Oct 20 |
| Each school's page is its director packet: schedule, then numbered stops, each with its own text and zoomable map, plus a PDF. | Jarrett preferred the step-by-step format; one link to send a director. | Oct 19 |
| Packets show "Check in by <official time>" plus a suggested arrival 30 min earlier. | Check-in time is a deadline, not an arrival time. | Oct 20 |
| Embedded simulation ("Watch your post") only on jobs where trucks, buses, cars or bands pass; indoor and stand jobs get the map only. | Animation is useful only where something moves. | Oct 20 |
| Small, reversible actions with undo rather than confirmations (check-out, bay states, guide stages, task claims). The whole-lot FULL alert is the exception: it needs a confirm tap and stays greyed out until every open lane is Full, with "Send it anyway". | Fast taps in the field; the one alert that sends spectators away needs a deliberate step. | Oct 20-21 |
| Messages envelope with unread count on staff, guide and Control screens. | Phones using the site as a plain web page miss pop-ups. | Oct 22 |
| Alerts = in-page banner + sound + vibration + system notification when the tab is hidden. No real push yet. | iPhones only show notifications for Home Screen web apps; the banner always works. Push needs a service worker + sender. | Oct 19, Oct 21 |
| No offline queue: a failed write says "Not saved", tap again. | Simpler than sync logic; signal is usually there. | (README) |
| Recruiting: big "Click here to sign up" at top and bottom linking to SignUpGenius, not an iframe. | SignUpGenius usually blocks embedding. | Oct 20 |
| Theme taken from the event's shirt art; print stays white; map and route colors stay fixed so they match the PDF legends. | Looks like the event; maps read the same everywhere. | Oct 19 |

## Data model

| Decision | Why | Date |
|---|---|---|
| One append-only `Activity` log; every screen rebuilds state by replaying it (`reduce()`). | One source of truth; any screen can join late; history for free. | Oct 19 |
| Nothing is deleted. Undo is an `UNDO` event pointing at an activity id. | Mistakes are cheap to fix and visible in the log. | Oct 19 |
| "Start fresh" writes a `RESET` marker (passphrase-gated); screens ignore what came before it, typed names kept; undoing the `RESET` line restores everything. | Clear test data and start the day clean without deleting anything. | Oct 21 |
| Trucks and directors check in separately (`TRUCKS_IN` vs `CHECKIN`); every list shows the other half. | They often arrive 30+ minutes apart. | Oct 21 |
| A bay fills on `TRUCKS_IN` from any source: gate Arrivals, the bay pop-up, Control. Bay pop-up can also reset to empty or say trucks are back. | Whoever sees it first records it. | Oct 21 |
| Parking is one role; the phone picks a post (later: picks the same job titles as the volunteer page) and can change it. `POST` carries `data.job`. | One word for the whole parking crew; the screen filters by gate. | Oct 20, Oct 23 |
| Schools are matched to gates from their planned truck routes (`gateIn`/`gateOut`), the same rule as the packet maps. | No second hand-kept table to drift. | Oct 20 |
| Public lot status is a separate snapshot table written next to the `LANE`/`LOT_FULL` events; the log stays the source of truth. Public card hides if nothing in 4 hours. | Public reads without a role word; stale data never shows. | Oct 20 |
| Lane defaults: Open until tapped, except lanes that are truck space until a planned time, which start Closed. Public card uses the same defaults. | Matches what the crew sees at the start. | Oct 21 |
| GPS positions in their own upserted table, separate from the log. | High-frequency updates should not flood the event log. | Oct 19 |
| Unit of time everywhere: minutes after 10:00 AM on the event day. | The plan, packets, site and log all compare times directly. | Oct 19 |
| The generator is the source. Site data, packets, PDFs and volunteer timelines are all generated from the chosen plan; edits made in the exported Claude doc do not flow back. | Packets, site and simulation always agree. | Oct 19-20 |
| Volunteer "what happens when" timelines are computed from the plan, not written by hand. | They always match the packets and the simulation. | Oct 20 |
| Bays can carry `t0`/`t1` windows (appear / vanish). | Lots change use during the day (truck space becomes spectator space). | Oct 19 |
| Verify the schedule against the official competition schedule with an independent check, and re-check every generated output after changes. | An older schedule had slipped in (every perform 5 min early, warm-ups short). | Oct 20 |

## Public vs internal split

| Decision | Why | Date |
|---|---|---|
| Split by folder, not by branch: one repo, branch `main`, two Amplify apps (monorepo roots `site/`, `internal/`), one backend owned by the public app. | Keep the live public site safe from staff-screen work. Rejected: a second branch with a `VITE_SITE` flag. | Oct 20 |
| The public bundle has no staff code; staff routes say "moved"; `?t=` / `?crew=` links are forwarded to the internal site. | Smaller attack surface; old links keep working. | Oct 20 |
| Internal imports public pages, data and `public/` from `site/`; a content-hash stamp file makes Amplify rebuild internal when `site/` changes. | Amplify only rebuilds the app whose folder changed. | Oct 20 |
| Internal home page is the volunteer page (same jobs and Sign up buttons) plus a job-page link on each job. | The crew pages are the main focus there, and Jarrett recruits from it. | Oct 20 |

## Volunteer flow

| Decision | Why | Date |
|---|---|---|
| **First names on the job pages' shifts** ("Your shifts": each shift with who signed up and how many spots are still open), from the SUG export by `sug_status.py` -> `internal/src/data/shift_names.json`. First names only (the SUG's First column; a last initial only when two people in one shift share a first name; the boosters' own account shows as "Boosters"). These are plain text in git and readable by anyone with the link; the full roster stays encrypted for Control. | Jarrett's choice, Nov 4, to show who's on each shift. | Nov 4 |
| **SUG's sign-ups-only export works too (Nov 6).** That download has one row per person (First Name, Last Name, Sign Up Items: '11/07/2026 9:00AM-1:30PM - EST Concessions (2) - comment') and no open spots, slot sizes or slot locations (the band, for Band Guides). `sug_load.py` takes those from an earlier full export (`BASE=<full export> sug_status.py <new>`, same for `sug_roster.py`), drops its names and fills every slot from the new list; a slot the base doesn't have is added at the size signed up and printed. | Jarrett's Nov 6 download came in that format; the slot sizes and band-guide bands haven't changed since Nov 3. | Nov 6 |
| Recruiting page is public but unlisted (`#/volunteer`). | Shared deliberately, not part of the spectator flow. | Oct 20 |
| Day-of job pages: right now / next from the plan, shifts, duties, map pins, gear, app card, contacts. | One page per job that answers "where, what, when, who". | Oct 20 |
| Open spots come from SUG's PDF export (counts per job, "Filled" with no Sign up button, "Most needed" computed). | SUG has no usable API; the PDF export works. | Oct 21 |
| SUG has one "Parking" item: every parking post says "sign up under Parking, put the post in the comment"; the parking lead confirms posts. | Keeps SUG simple; posts are assigned on the day. | Oct 21 |
| Staffing rules live in the importer (`COVERED`, `ONE_PER_SLOT`: second spot = bring a friend). | Recruiting messages match reality without editing SUG. | Oct 21 |
| Self check-in at the table: scan QR -> first name -> job -> confirm -> the right screen (parking app with post set, guide screen, setup checklist, or job page). `VOL_IN` / `VOL_JOB` / `VOL_OUT`. | Control sees who is here; volunteers land on their tool in one flow. | Oct 21, Oct 23 |
| Sticky "Checked in as ... · Check out · Not my job? Change" bar on job pages, parking app and guide screen; parking crew can tap "This is my post". | Easy job switches and check-out without hunting. | Oct 21 |
| **Control can work a job without a second code word (Nov 6).** The Control dashboard has "Work a job" (checked in: "Open my job" / "Switch job"): the usual check-in (name filled in, kind of job, job) then the job's screen: parking app at its post, guide screen, setup checklist or job page. The phone stays signed in as Control (`setRole` never demotes Control; `landAfterCheckIn` opens the job's screen from the job itself). On job screens the check-in bar has "Back to Control" and the header has "Control" and "work a job". Control's volunteer list shows the Control person checked in at that job, like anyone else. | Jarrett fills in for volunteers on the day and wants to bounce between the dashboard and a job. A volunteer found a way tonight (sign in with VALHALLA from a job link); this makes it a button. | Nov 6 |
| Control lists volunteers by job; red = still checked in after the job's last shift. | Spot forgotten check-outs at teardown. | Oct 21 |
| Band guide stages: meet the band at its trucks (warm-up start - 20) -> leave for warm-up -> leave for the field -> "Band has left the field: I'm done". Each undo steps back one stage. 5-minute and "now" reminders. | Guides meet bands at the trucks; the screen is a countdown to the next move. | Oct 19, Oct 22 |
| Setup crew is walk-up (no SUG slot), shown on the public page with "No sign-up needed". | Anyone at the table can help. | Oct 23 |

| **Trucks in asks where they parked.** The plan's lane is suggested first; the attendant taps the lane the school actually took. TRUCKS_IN carries `data.spot`; a later correction is `SPOT` (band, text = lane). The map draws the school in the lane it took, the next school planned there is offered the lane left open, and Control shows "Lot C bay 2 (planned bay 1)". | Things happen day of. On Oct 24 a school in another lane had to be reported as an issue and looked like an error; now it's just where they are. Issues are for real problems (blocked lane, truck too long). | Oct 29 |
| **Parking bays replace lanes (AA, Nov 2).** Fixed, named bays: Lots A/B two per lane, numbered from the top right (A1 = top lane's right/front half, A2 its left/back half, A3/A4 the next lane down; same in B); Lot C one per stall, C1 (top) to C12; L1 = the lane behind the school. A school's planned bays come from where its planned trucks sit (`tools/peak_parking/bays.py`, `band.bays` in site.json, `parkBays` for the grid); the second school in a lane starts at the back bay when it fits. **Trucks in:** pick the school, the app suggests its bays (the plan's if nothing's wrong, else the nearest open bays in the same lot that fit, then A<->B; early in the day, a bay held for a later school before one that would box a school in); tap the suggestion, or tap other bays and confirm (the confirm lists what's wrong: taken, held for a school not in yet, boxes in a front bay, can't get past to a front bay, too short). `TRUCKS_IN data.spot = 'A3 A4'`; `SPOT` text = bays. An empty bay on the map asks who's parking there. **Moving a school that's in:** parking lead and manager, Gate A/C truck attendants, Control; gatekeepers record arrivals only. The map draws the bay grid (named, coloured by the school in it or held for). Spectator rows in the AA data are named Lane 4..9 (B4..B9 are truck bays now). | Jarrett: pick the band, suggest where, let them click another spot, verify it's a different spot; lanes as named bays ("Bay", two per lane), assign at the gate, move by the lot crew or Control. | Nov 2 |
| **Lot map shows the whole plan.** Every empty bay carries the name of the school planned for it (on the school's first bay), all day, not only within 30 minutes of its arrival window as before; a bay two schools share (B12: Finneytown's second truck and Northwest) names the one whose first bay it is. Schools whose day is over drop off. Colours still say what's happening (later / arriving soon / overdue / trucks in). Phones open zoomed on Truck Lots A/B so the names are readable; pan or zoom out for Lot C. | Jarrett, Nov 6: parking crew saw only bay numbers before their schools were due; they want to see which school goes where. | Nov 6 |
| Parking volunteers get a printed map of the lot they cover; director check-in gets a printed logistics schedule (`tools/peak_parking/peak_map.py` writes both). | Nobody should need a phone for every truck. | Oct 29 |

## Setup and teardown checklist

| Decision | Why | Date |
|---|---|---|
| One shared checklist, one person per task (bring a friend for heavy ones): "I'm on it" claims, "Done" checks off; done tasks stay with who and when; "Let it go" / "Not done after all" reopen. | No doubled-up work; visible progress. | Oct 23 |
| Teardown is the same list in reverse with "bring it back to"; the page defaults to teardown after a set time. | Everything that went out comes back to where it came from. | Oct 23 |
| Each task: what, quantity, where to get it, where it goes, out-by time, map dot, where it goes back. | A volunteer can do it without asking. | Oct 23 |
| Tasks are a hand-edited TypeScript list; the page, Control's progress card and the feed all read it. Event kind `TASK`. | One file to edit. | Oct 23 |
| Control shows progress and late tasks; task events do not beep. | Useful status without alert fatigue. | Oct 23 |
| Read-only preview of the list on the setup crew job page. | Volunteers can read it before the day. | Oct 23 |
| Sign tasks show a picture of the sign (a drawing of the A-frame with the insert's words; a real photo replaces it via `photo`) and the map of where it goes. | Match insert to spot without guessing. | Oct 29 |
| Hand-out supplies are tasks too: wristbands and the printed logistics schedule to both director check-in tables, wristbands to the shuttle driver, the re-entry hand stamp to the admission gate, printed lot maps to volunteer check-in. | They go out with the job that hands them over. | Oct 29 |
| **AA: setup checklist by day.** Tasks due before 10:00 PM the night before (`by < -600`) show under "Friday night, from 5:00 PM", the rest under "Saturday morning"; each by kind. Times the night before print as "Fri 5:00 PM" (`fmtT`); the rehearsal clock takes `?clock=fri 5:30pm`. Teardown opens at finals awards (9:45 PM). | Jarrett: setup moves to Friday night (stadium free); water, check-in gear, donuts, printouts and wristbands go out Saturday morning. | Nov 2 |
| **Practice run before the real checklist.** Until an hour before setup (`PRACTICE_UNTIL`, Friday 5:00 PM) the checklist works fully but taps stay in the page (React state on that phone): nothing reaches the shared log, a banner says so, and the toast reads "Practice run: not saved". From Friday 5:00 PM the real shared list runs, empty. | Jarrett: let people see how it works ahead of time without anything to reset. | Nov 4 |
| A task that changes something and changes it back (the door mullions, Nov 7) is one task in both lists: neutral title ("Door mullion: <door>"), setup says take it out, `back` says put it back. Setup-only / teardown-only tasks (`only`) are for things that happen once. | One row per door in each list; no second set of ids to keep in step. | Nov 7 |
| The practice run opens **without a code**: `#/setup` skips sign-in before `PRACTICE_UNTIL` and runs with no live connection (`useLiveOpt()` returns null, so nothing can be written). From Friday 5:00 PM `#/setup` asks for the code again. | Jarrett tried the link and got the code prompt; the point is that anyone can look. | Nov 4 |
| Setup crew "When you get here" has two parts: Friday night (park anywhere at the high school during band practice, open the checklist) and Saturday morning (volunteer parking, check-in, then the checklist). | Jarrett: Friday setup is during band practice, no check-in. | Nov 4 |

## Simulation and planning

| Decision | Why | Date |
|---|---|---|
| One generator (`gen_plans.py`), plans selected by env var; every plan compared at the same times on one page. | Comparisons isolate the one thing that differs. | Oct 18-19 |
| Run an audit after every change (vehicle overlaps, moving through parked, close passes to walking bands); `audit2.py` uses real footprints every 2 s. | Catch geometry errors before they reach packets. | Oct 18 |
| Score plans on student/car encounters, cars beside working trucks, car/truck close calls, gate loads, stalls, overflow, exit queue. | Decide on numbers, not impressions. | Oct 19 |
| Treat small score differences as noise; re-roll the spectator cars (`CARSEED`) before claiming a difference. | Run-to-run spread is about +-5 encounters. | Oct 19 |
| Archive rejected plans, do not delete them; experiments sit behind env flags (`LOTA_SPLIT`, `LOTC_ANG`, `LOTC_EAST`, `ARRSHIFT`) and write to `out/_scratch`. | Easy to revisit; the live plan never changes by accident. | Oct 19-23 |
| Planning priorities: every arriving truck has a place to park; keep spectator cars away from parked trucks (traffic can be stopped while kids walk, but nobody can police cars beside trucks all day). | What decided the Miamisburg plan; good defaults for any site. | Oct 18-19 |
| Vehicle sizes: semi 72 ft incl. cab, box truck 26 ft, pickup + trailer 44 ft. Arrivals = check-in - 30 min unless a band's slot needs otherwise. | Confirmed with Jarrett; matched what directors do. | Oct 18 |
| The site's simulation page is the comparison page cut down to the chosen plan, cars off by default, with URL params for time, zoom, markers and an embed mode; default speed 30x. | One player for school pages, job pages and Control. | Oct 19-20 |
| Field logos are on Control's live map only, not in the Python simulation. | Cosmetic; not worth porting. | Oct 22 |
| Git tag the baseline plan (`v1`). | Diff any later change against the decision point. | Oct 19 |

## Ops

| Decision | Why | Date |
|---|---|---|
| Copyright: © 2026 Short Guy Studios, all rights reserved. `LICENSE` at the repo root, `author`/`license: UNLICENSED` in both package.json files, and one small line on every web page (site footers, staff screens, the simulations). Not on the printed maps and schedules (Oct 30). | Jarrett's work; nothing flashy, just enough to claim it. | Oct 29–30 |
| Rehearsal mode: without `amplify_outputs.json` the internal site runs on localStorage + BroadcastChannel; one computer can run a tab per role. `?clock=` works on the live site too. | Practice the day without AWS, then with real phones. | Oct 19 |
| Use "Start fresh" after testing and on the morning of the event before gates open. | Test taps must not show on event day. | Oct 21 |
| Backend changes deploy with the public app; new tables need that redeploy before the internal screens use them (the code checks and degrades). | One backend, owned by one app. | Oct 20 |
| Amplify build uses `npm install`, not `npm ci`. | `npm ci` rejects the lock file for the Amplify/CDK packages. | (amplify.yml) |
| Generated map images (`out/school_maps/`) are gitignored; regenerate them. PDFs need Python Playwright; without it the rest still builds. | Large, reproducible files. | Oct 19 |
| Cost for an event day is pennies (AppSync, DynamoDB, Lambda on demand; hosting in the free tier). | No reason to scale anything down. | (README) |

## Repo handoff (Dec 2026)

| Decision | Why | Date |
|---|---|---|
| `AGENTS.md` at the repo root holds the standing rules and commands for any coding agent; `requirements.txt` lists the Python packages. | Development moves to Duet; the rules lived only in chat and Claude project notes before. | Dec 10 |
| `/*.tgz` is ignored at the repo root; the stray `.aa_b6.tgz` bundle is out of git. | Device-sync bundles were never part of the project. | Dec 10 |
| Docs and tests name no code words (live or retired). | Words live only in Parameter Store; a word in git counts as public. | Dec 10 |

## Repo shape (Dec 10, 2026)

| Decision | Why | Date |
|---|---|---|
| A new repo, MHSCompetitions: one engine (`engine/`), the school (`school/`), one folder per event (`events/<id>/`). The old repos stay as they are. | The repo-copy approach drifted at once: none of AA's fixes reached the Invitational (AA wrap-up, lesson 7). Jarrett wants the base to move on for every event, and each event to move on its own. | Dec 10 |
| Each event deploys from its own branch `live/<event-id>`; `scripts/promote.sh` fast-forwards it to `main`. Not GitHub forks. | Promoting is per event and can be stopped (freeze for show week); forks of your own repo aren't allowed in one GitHub account, and merging between forks is the drift problem again. | Dec 10 |
| Fresh git history; the Invitational and AA come in as event folders (Invitational archived, AA kept buildable as the reference event the tests run on). | The AA repo's history is 762 MB, and its seed words are in it. The old repos keep their history. | Dec 10 |
| The engine reads the event through `engine/current-event` (`npm run event <id>`): `@event/...` and `@school/...` in code, layered public files, `index.html` and colors from `event.json`. | One build per event with no event text in engine code; Amplify picks the event with `EVENT=<id>`. | Dec 10 |
| The backend's Parameter Store name comes from `event.json`, and its first value has no words. | Two events' backends can share an AWS account; a forgotten word fails closed instead of leaving a seed word live (AA, Nov 6). | Dec 10 |
| Browser storage keys and the rehearsal channel use the event's `storage` prefix (AA keeps `invitational`). | Two events rehearsed on one computer don't mix; AA's phones and tests behave as before. | Dec 10 |
| `scripts/check-deploy.mjs` runs first in both Amplify builds: no `EVENT`, a non-active event, or a branch other than `live/<EVENT>` stops the build. | A misconfigured Amplify app can never deploy over another event's sites. | Dec 10 |
| `engine/tests/eventsmoke.py`: any event's routes open with no page error and show that event, not another. | The other tests check AA's data; this one checks a new event (even an empty one) before it's promoted. | Dec 10 |
| Last year's MEPA maps (Indoor and Outdoor Map 2026 PDFs, booster Drive) are placed on the marching KML in `school/`: `school/kml/MEPA_2026_on_Marching_Plan.kmz` (marching plan + the 4 maps as ground overlays + a MEPA layer), `MEPA_2026_layer.kml` / `kml_mepa.json` (the layer alone), made by `school/reference/mepa_2026/build_overlay.py`. The extra equipment entrance is the S. Gebhart Church Rd. gate (the marching plan's Gate D). | Both MEPA shows (and any later indoor show) use the same building and lots; one drawing in site feet starts ENGINE_BACKLOG item 1. Gate D is trucks in and buses out on the 2026 map. | Dec 14 |
| MEPA maps use our Gate A-E names. Bus flow: every bus in Gate C, drop off at the Performer Entrance, out Gate D; buses that stay go around (S. Gebhart Church Rd., Belvo Rd.) to Gate A and park in Lot A. Equipment (about one box truck or pickup + enclosed trailer per group) comes in Gate D. | Jarrett has gate signs (ours or football's). Lot C's 12 stalls can't hold every group's bus and truck, so last year's "park in Lot C" is out. How it flows with everyone on site is still open. | Dec 14 |
| The indoor map is redrawn clean (`school/reference/mepa_2026/floorplan.json`): building outline, show areas, last year's routes, doors, room numbers; no locker rooms, offices or other room names. The original slides stay in the KMZ, off. | Easier to read; room numbers kept for reference. | Dec 14 |
| Volunteer check-in picker (`internal/src/pages/Hello.tsx`): a day-of job none of the fixed fall types cover gets a type named after its volunteers.json group. | Indoor shows have their own job groups (ENGINE_BACKLOG #9); no change for the fall events, whose jobs are all covered. | Dec 22 |
