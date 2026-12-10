# Miamisburg Invitational — Saturday, October 24, 2026

Holland Field, Miamisburg High School, 1860 Belvo Rd, Miamisburg, OH. Hosted by the Miamisburg Band and Guard Boosters. Jarrett ran parking and site flow; Jason was competition manager.

**Outcome:** the event went spectacularly and the app was a huge hit (Jarrett, Oct 27).

## Shape of the day

- 22 bands including the host (Miamisburg), plus the Lakota West Football Band exhibition. Bands arrived in waves from mid-morning, each going check-in → warm-up → perform → stands → leave, with two awards sessions and the host band performing last.
- Trucks and buses parked in Lots A, B and C using the **North flipped** plan (V1, Oct 19): early bands' trucks in Lot B, later in Lot A, buses drop on the Lot B pull-through. Lot A later split for the light poles (`LOTA_SPLIT='4'`, Oct 23).
- Spectators parked in the spectator lot and lanes; volunteers parked at Calvary Baptist Church.
- Public site: https://invitational.miamisburgboosters.org — internal site: https://internal-invitational.miamisburgboosters.org
- Sponsor: Kettering Health (logo on the public site and director packets).

## What's here

| Path | What |
|---|---|
| `DECISIONS.md` | The full running log for this event (schedule facts, lots, plans V1–V1.4, site and volunteer decisions, Oct 18 → Oct 24). Newest at the bottom. |
| `notes/` | Planning notes: pinned items (domain setup, open questions), SignUpGenius fix list, volunteer plan, host-letter fixes. |
| `artifacts/Volunteer_check-in_QR_signs.pdf` | The 4 printed QR check-in signs as used on the day. |
| `artifacts/Setup_tasks.kml` | Setup tables and signs as map pins (Google Earth / My Maps). |
| `artifacts/setup_map_*.png` | Setup maps with every table and sign labeled. |
| `artifacts/lota_opt4.png`, `artifacts/lotb_lights.png` | Lot A light-pole layout chosen, and Lot B light row. |

## Event data still living in code/data folders

This event's data is also what the app currently ships: `site/src/data/*.json`, `internal/src/data/*` (setup tasks, encrypted roster), `pkg/data/*.kml`, `pkg/out/plan_*.json`, `site/public/packets/`, `site/public/logos/`. See `docs/app/NEW_EVENT_GUIDE.md` for the full list before changing it for the next event.
