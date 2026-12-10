# Working in this repo (for coding agents)

Event apps and planning tools for the competitions Miamisburg High School hosts, by Jarrett (Short Guy Studios). One **engine**,
the **school** (what's true of Miamisburg HS for every show), and one folder per **event**. Started Dec 10, 2026 from the AA
Championships repo; see `docs/RELEASING.md` for how events move.

Start with `docs/README.md`, then `docs/ARCHITECTURE.md` and `docs/RELEASING.md`. What the engine still can't do for an indoor
show is in `docs/ENGINE_BACKLOG.md`.

| Event | Folder | Status |
|---|---|---|
| Miamisburg Invitational, Oct 24 2026 | `events/2026-10-24-invitational/` | archived (code frozen in `~/source/Band Competition Planning`) |
| MSBA Class AA Championships, Nov 7 2026 | `events/2026-11-07-aa-championships/` | reference: builds, the tests run on it, never deploys |
| MEPA Preview Show, Jan 23 2027 | `events/2027-01-23-mepa-preview/` | active (working name) |
| MEPA Indoor Show, Feb 6 2027 | `events/2027-02-06-mepa-show/` | active (working name) |

## Jarrett's standing rules

- **Never change the old repos**: `~/source/Band Competition Planning` (Invitational) and `~/source/CompetitionPlanning/AA Championships Planning`.
- **Event-specific things go in `events/<id>/`, school facts in `school/`, never in `engine/`.** If engine code needs a name, date,
  place or job id, it reads it from the event (`@event/...`) or the school (`@school/...`). That is the whole point of this repo.
- **Code words live only in AWS Parameter Store** (the event's `backend.codesParam`), never in git. The backend's first value has
  no words; never put one in `engine/site/amplify/backend.ts`, and never edit its `stringValue` after an event's backend is deployed
  (a deploy overwrites the console value when that text changes). Any word that has ever been in git counts as public.
- **No SignUpGenius exports and no full names in git.** First names per shift ship in plain text (`app/shift_names.json`,
  Jarrett's choice); the full roster ships names only, encrypted (`app/roster.enc.json`). Printouts with full names
  (`engine/tools/checkin_roster/`) are made locally and handed over, not committed.
- **Never show who we think will make finals** on the sites or crew materials before finalists are announced.
- **© 2026 Short Guy Studios**, small and plain, on code and web pages; **not** on printed maps or handouts.
- **Printouts are in color** unless Jarrett asks for black and white.
- **Map directions: up/down/left/right** (up = north on the maps), not east/west.
- Don't create or copy files into Jarrett's Google Drive unless he asks.
- If he says a file is attached and nothing came through, stop and ask for it.
- "Don't change anything yet" / "think with me" means plan only.
- **Jarrett pushes.** Pushing `live/<event-id>` deploys that event (`scripts/promote.sh`). Commit on `main`, then tell him what's
  ready to promote. Pushing `main` deploys nothing.
- **Log decisions** as they're made, newest at the bottom: event ones in `events/<id>/DECISIONS.md`, engine/school ones in
  `docs/DECISIONS.md` (table rows: decision, why, date).
- **Verify from the output**: rebuild, look at the page or PDF (screenshot), run the tests. Say what you checked.

## Layout

```
engine/            the app and tools, for any event (no event names, dates or words in here)
  site/            public site (React + Vite); amplify/ = the backend (AppSync, DynamoDB, Lambda authorizer)
  internal/        crew site (imports site/ code as @site)
  pkg/             Python data pipeline (ev.py says where an event's files are; data.sh runs it)
  tools/           printouts and analysis      tests/   browser tests (run_all.sh)
  vite-event.ts    how both sites find the event: @event, @school, layered public files, index.html, theme
  current-event -> ../events/<id>   (local link, not in git: which event you're working on)
school/            Miamisburg HS: school.ts (sponsor, volunteer parking spots, field-show posts and directions), site_base.json
                   (map + layers), kml/ (Google Earth drawing in site feet), base/ (aerial), public/ (shared files: aerial, sponsor logo)
events/<id>/       event.json (config), app/ (data + code the sites read), public/, pipeline/ (its own Python), out/, docs
events/_template/  what scripts/new-event.mjs copies
scripts/           use-event, new-event, stamp, promote.sh, check-deploy (Amplify)
docs/              ARCHITECTURE, RELEASING, DECISIONS, NEW_EVENT_GUIDE, ENGINE_BACKLOG
```

## Setup

- Node 22 (25 works locally): `npm install` in `engine/site` (internal links to its node_modules; Amplify uses `npm install`, not `npm ci`).
- Python 3.13+: `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt && .venv/bin/python -m playwright install chromium`.
  `pdftotext` (poppler) for old SUG PDF exports.

## Commands

```
cd engine/site
npm run event                      # list events, show the current one
npm run event mepa-preview         # point the engine at an event (any unique part of its id)
npm run dev                        # public site (5173); cd ../internal && npm run dev  (crew site, 5174)
npm run build                      # type-check + build + re-stamp the current event (commit engine/*/stamps/<id>.json)
npm run data                       # rebuild the event's site data, packets, job pages from its plan (engine/pkg/data.sh)

node scripts/new-event.mjs 2027-03-06-xyz --name "..." --kind indoor     # a new event from the template
scripts/promote.sh <event-id> [--dry-run]                                # Jarrett: deploy main to that event
EVENT=2026-11-07-aa-championships engine/tests/run_all.sh                # every browser test (on the AA reference event, ~9 min)
EVENT=<id> engine/tests/run_all.sh eventsmoke                            # one event: every route opens, no errors, right event
```

Times in the data are minutes after 10:00 AM on the event day (6:00 PM the night before = -960). The internal site runs in
**rehearsal mode** locally (no AWS): words CONTROL and DAY; `?clock=fri 6:00pm` or `?clock=7:40am` pins the clock (a bare hour
below 8 means PM).
