# AA Championships Planning

Parking and site-flow planning for the **Class AA MSBA Championships, Saturday Nov 7, 2026** at Miamisburg High School.

Forked (git clone) from the Miamisburg Invitational repo on Oct 29, 2026, which is frozen as it ran on Oct 24. Everything shared
(sites, data pipeline, tools, tests) came along; this event's work lives here. Later this becomes the base for a reusable framework.

- Event folder: `docs/events/2026-11-07-msba-class-aa-championships/` (README, DECISIONS log, schedule and vehicles, plans, day sim)
- Locked parking plan: `plan_best_published.json` → `plan_best_published.pdf` (`tools/peak_parking/peak_map.py`)
- Day simulation: `day_sim.html` (open in a browser) ← `python3 tools/day_sim/day_sim.py <event_dir> <plan.json>`
- Director logistics map: `tools/logistics_map/`
- App docs from the Invitational: `docs/app/` (ARCHITECTURE, DECISIONS, NEW_EVENT_GUIDE)

Remote: `origin` on GitHub (kachenjr/AACompetitionPlanner). Pushing `main` deploys both sites (Amplify).

Working in this repo: `AGENTS.md` (rules and commands). Python setup: `pip install -r requirements.txt`. AA wrap-up and lessons: `docs/events/2026-11-07-msba-class-aa-championships/WRAPUP.md`.

---
© 2026 Short Guy Studios. All rights reserved. See [LICENSE](LICENSE).
