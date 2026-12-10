# AA Championships wrap-up: what changed late, and what it says about the next version

Written Dec 10, 2026, from the build log (`DECISIONS.md` in this folder). It records what had to change in the last days and on
the day, because those are the best requirements for turning this app into something reusable. How the day went from the crews'
side is Jarrett's to add.

## Changed in the last week

| When | What | What it took |
|---|---|---|
| Nov 3 | Volunteer parking moved to the Greenhouse church across Belvo from Gate C | Copy on the volunteer and job pages |
| Nov 3 | Two volunteer words, each with its own window (a test word, then the event word) | Authorizer change (`days` list in the Parameter Store value) |
| Nov 4 | Practice run of the setup checklist before Friday 5 PM; a preview mode to look around the crew app (this phone only); first names on job shifts | Client-side preview mode; `shift_names.json` from the SUG export |
| Nov 5 | Our own band's buses (Gate D, about 4:30) and parent drop-offs through the front lane; Hart County leaves around the school | Gate timelines, printouts, day sim |
| Nov 5 | Basketball practice all day: parking rules before and after 3 PM; Gate B moves a DO NOT ENTER sign at 3 PM | Gate duties, printouts |
| Nov 5 | Finals number drawn at director check-in, not on the field | School pages, packets, finals page |
| Nov 6 | Field manager dot, real sign photos in the setup list, gate barricades to the cage under the home stands, water table stamps | Setup tasks, job pages |
| Nov 6 | SignUpGenius link with "Got the time? Sign up!" buttons that scroll SUG to the right item (text fragments) | `SignUp.tsx` |
| Nov 6 | Printouts: parking crew briefing, gate printouts, "Where everyone is parked", setup sign-in QR sheet, printed setup checklist | `tools/` |
| Nov 6 | The event word had never been set: Parameter Store still held the seed value from the first deploy | Jarrett pasted the new value in the AWS console |
| Nov 6 | Control can work a job without a second word; the parking lot map names every school's planned bay all day | `Control.tsx`, `LotMap.tsx` |

## Changed on the day (Nov 7)

| Time | What | What it took |
|---|---|---|
| 5:30 AM | Director check-in A/B moved (KML 10) | New KML, rebuilt site data, all 26 school packets (maps and PDFs), job pages, setup tasks, five printouts |
| 5:30 AM | Setup list: chairs at both director check-ins and the water table; door mullions out (master key) at three entrances, back at teardown | `setupTasks.ts`, printed checklist |
| 5:45 AM | Band guide sheets: one page per band (schedule and map) | `tools/guide_sheets/` |
| 5:45 AM | A SUG slot spelled "Frankin HS" never matched Franklin | Fuzzy band match in the SUG import |
| 5:50 AM | Volunteer check-in roster: every job and shift with names | `tools/checkin_roster/` (PDF has names, not in git) |
| 5:42 PM | Finals logistical schedule arrived (CompetitionSuite URL); the first finals walk to warm-up was 5:45 PM | Hand-coded `site/src/lib/finals.ts`; guide app switches to the finalists at prelims awards |
| 5:42 PM | Teardown: every white MAINT table back to the Athletics Hallway (15) | Setup task text + a teardown task |
| 6:00 PM | Our pages had the draw order backwards (higher number performs later) | Apology note on "Made finals?", packets, job duties |

## What this says for the next version

1. **Day-of edits shouldn't need a developer.** The setup list, a check-in table's spot, a job's notes, an apology banner: each
   was a code change, a rebuild and a push at 5 AM. Control (or an "event editor" page) should change these live.
2. **Import the official schedules.** Prelims and finals both came from CompetitionSuite logistical pages; finals arrived three
   minutes before the first finals walk. An importer that reads that page and switches the app to finals would have taken
   seconds instead of a rushed hand-coded file.
3. **Rules come from the people running the show.** The draw order was assumed, and wrong on a public page. Rules like that
   belong in event data, confirmed by the directors or the circuit, with an obvious place to correct them.
4. **Code words need a visible check.** The event word was never set, and the seed word was quietly live. Control should show
   which words work right now (without showing them to anyone else) and warn when the event word's window has no word.
5. **Sign-ups change shape.** SUG's download format changed between exports, and a typo broke a match. Owning sign-ups
   (WhosMyCrew) would remove the import step altogether.
6. **Every map edit fans out.** One moved table meant site data, 26 packets, job pages and five printouts. Generated outputs
   should all rebuild from one command, and printouts should be one "print center" page instead of a folder of scripts.
7. **The repo-copy approach (option C in `docs/app/NEW_EVENT_GUIDE.md`) worked for one event and drifted at once.** None of the
   AA fixes reached the Invitational code. A reusable version needs one engine and per-event data.
