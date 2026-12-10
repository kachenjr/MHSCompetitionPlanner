# Docs

Three layers: the **engine** (any event), the **school** (Miamisburg HS), and **one event**.

## Engine and school

| Doc | What's in it |
|---|---|
| [ARCHITECTURE.md](ARCHITECTURE.md) | How the public site, internal site, Amplify backend, activity log and Python pipeline fit together. Written for the Invitational; the "Layout since Dec 10, 2026" section at the top maps its paths to this repo |
| [RELEASING.md](RELEASING.md) | `live/<event>` branches, promoting, freezing, hotfixes, stamps, setting up an event's Amplify apps |
| [ENGINE_BACKLOG.md](ENGINE_BACKLOG.md) | What the engine still assumes (field show vs indoor), in the order the MEPA shows need it; the AA wrap-up's lessons |
| [DECISIONS.md](DECISIONS.md) | App-wide decisions and principles, with the why |
| [NEW_EVENT_GUIDE.md](NEW_EVENT_GUIDE.md) | Making a new event: `scripts/new-event.mjs`, then what to fill in. The Oct 2026 inventory of event-specific things is kept below it |
| [../school/README.md](../school/README.md) | What's in `school/` and when to change it |

## Events

| Event | Folder | Status |
|---|---|---|
| Miamisburg Invitational, Sat Oct 24 2026 | [../events/2026-10-24-invitational/](../events/2026-10-24-invitational/) | archived (docs, data, the Invitational model) |
| MSBA Class AA Championships, Sat Nov 7 2026 | [../events/2026-11-07-aa-championships/](../events/2026-11-07-aa-championships/) (wrap-up: `WRAPUP.md`) | reference (the tests run on it) |
| MEPA Preview Show, Sat Jan 23 2027 | [../events/2027-01-23-mepa-preview/](../events/2027-01-23-mepa-preview/) | active |
| MEPA Indoor Show, Sat Feb 6 2027 | [../events/2027-02-06-mepa-show/](../events/2027-02-06-mepa-show/) | active |

Each event folder holds `event.json`, its `DECISIONS.md` (the running log, newest at the bottom), `app/` and `public/` (what its
sites read and serve), `pipeline/` (its own Python), and its notes and artifacts.

## Also in the repo

- `AGENTS.md` (repo root): working rules and commands for coding agents. `requirements.txt`: Python packages.
- `engine/tests/README.md`, `engine/tools/README.md`, `engine/pkg/ev.py` (where the pipeline reads and writes).

## Kept out of git on purpose

- SignUpGenius exports (they include everyone's email). The roster that ships is names only, encrypted.
- `events/*/tokens/` (the crew-page code), `engine/current-event` (a local link), `Claude outputs/`, `notes/`.
