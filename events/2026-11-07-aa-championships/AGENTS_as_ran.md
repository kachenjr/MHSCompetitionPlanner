# Working in this repo (for coding agents)

Event app and planning tools for band competitions hosted at Miamisburg High School, by Jarrett (Short Guy Studios).
This repo ran the **Class AA MSBA Championships (Nov 7, 2026)**. It was forked from the Miamisburg Invitational repo
(`~/source/Band Competition Planning`), which is frozen as it ran on Oct 24, 2026.

Start with `docs/README.md` (map of the docs), then `docs/app/ARCHITECTURE.md`, `docs/app/DECISIONS.md` and
`docs/app/NEW_EVENT_GUIDE.md`. The AA event's log and wrap-up are in `docs/events/2026-11-07-msba-class-aa-championships/`.

## Jarrett's standing rules

- **Never change the Invitational repo** (`~/source/Band Competition Planning`).
- **Code words live only in AWS Parameter Store** (`/aa-championships/codes`), never in git. `site/amplify/backend.ts` holds only
  the first (seed) value: don't edit its `stringValue`, because a deploy overwrites the console value when that text changes.
  Any word that has ever been in git history (the seed values) counts as public: never use it as a live word.
- **No SignUpGenius exports and no full names in git.** First names per shift ship in plain text
  (`internal/src/data/shift_names.json`, Jarrett's choice); the full roster ships names only, encrypted (`roster.enc.json`).
  Printouts with full names (`tools/checkin_roster/`) are made locally and handed over, not committed.
- **Never show who we think will make finals** on the sites or crew materials before finalists are announced. Crew printouts
  stop at prelims awards (`NEUTRAL=1` for `peak_map.py`).
- **© 2026 Short Guy Studios**, small and plain, on code and web pages; **not** on printed maps or handouts.
- **Printouts are in color** unless Jarrett asks for black and white.
- **Map directions: up/down/left/right** (up = north on the maps), not east/west.
- Don't create or copy files into Jarrett's Google Drive unless he asks.
- If he says a file is attached and nothing came through, stop and ask for it.
- "Don't change anything yet" / "think with me" means plan only.
- **Jarrett pushes.** Pushing `main` to `origin` deploys both sites (Amplify). Commit, then tell him it's ready to push.
- **Log decisions** as they're made, newest at the bottom: event-specific ones in `docs/events/<event>/DECISIONS.md`, app-wide
  ones in `docs/app/DECISIONS.md` (table rows: decision, why, date).
- **Verify from the output**: rebuild, look at the page or PDF (screenshot), run the tests. Say what you checked.

## Layout

- `site/`: public site (React + Vite, Amplify Gen 2 backend in `site/amplify/`). `internal/`: crew site (shares `site/public`
  and `@site` code). Hash routes. Domains: aa.miamisburgboosters.org and aa-internal.miamisburgboosters.org.
- `pkg/`: Python data pipeline (KML -> site feet -> plan -> `site.json`, school maps and packets, volunteer data, SUG import).
- `tools/`: printouts and analysis (parking maps, crew briefing, setup checklist, band guide sheets, check-in roster, logistics
  map, day simulation). `tests/`: Playwright browser tests.

## Setup

- Node 22: `npm install` in `site/` and `internal/` (Amplify builds use `npm install`, not `npm ci`).
- Python 3.13: `pip install -r requirements.txt`, then `playwright install chromium`. `pdftotext` (poppler) for the old
  SUG PDF exports.

## Regenerating data (AA, from `pkg/` unless noted)

1. `python3 ../tools/day_sim/day_sim.py <event_dir> <plan.json>` (day simulation)
2. `PLAN=aa python3 gen_aa.py`, then `python3 build_aa_sim.py`
3. `PLAN=aa python3 build_site_data.py ../site`
4. `PLAN=aa python3 school_maps.py` (never with `ONLY=`: it overwrites the index), then `PLAN=aa python3 school_packets.py --site ../site`
5. `PLAN=aa python3 build_volunteers.py ../site`
6. SignUpGenius: `python3 sug_status.py <export> ../site` and `python3 sug_roster.py <export> ../internal`. SUG's
   "sign-ups only" download has no slot sizes: add `BASE=<an earlier full export>`.

Site geometry comes from the Google Earth KML (`pkg/data/kml_n10.json` is the latest). Times in the data are minutes after
10:00 AM on the event day (Friday 6:00 PM = -960).

## Testing

`tests/run_all.sh` builds both sites, serves them (internal on 4179, public on 4181) and runs every test (about 8 minutes);
`tests/run_all.sh setuptest` runs one. The internal site runs in **rehearsal mode** locally (no AWS): rehearsal words CONTROL,
DAY, CREW, PARKING, GUIDE, THANKYOU; `?clock=fri 6:00pm` or `?clock=7:40am` pins the clock (a bare hour below 8 means PM).
