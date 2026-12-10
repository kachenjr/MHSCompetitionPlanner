# MHS Competitions

Event websites and planning tools for the competitions hosted at **Miamisburg High School**: one engine shared by every show,
the school's own facts, and a folder per event.

| | Where | |
|---|---|---|
| Engine | `engine/` | public site, crew site, backend, data pipeline, printouts, tests |
| The school | `school/` | campus drawing and aerial, sponsor, volunteer parking, field-show gates and directions |
| Events | `events/<date>-<name>/` | Invitational (Oct 24 2026, archived), AA Championships (Nov 7 2026, reference), MEPA Preview (Jan 23 2027), MEPA Indoor Show (Feb 6 2027) |

Each event deploys its own two sites from its own branch, `live/<event-id>`, and takes engine improvements when you promote it
(`scripts/promote.sh`). See [docs/RELEASING.md](docs/RELEASING.md).

- Working here: [AGENTS.md](AGENTS.md) (rules and commands), [docs/README.md](docs/README.md) (map of the docs).
- New event: `node scripts/new-event.mjs <yyyy-mm-dd-name> --name "..."`, then the to-do list in its README.

---
© 2026 Short Guy Studios. All rights reserved. See [LICENSE](LICENSE).
