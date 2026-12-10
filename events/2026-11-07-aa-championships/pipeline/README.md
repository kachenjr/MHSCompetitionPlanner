# AA Championships pipeline (as it ran, Nov 7, 2026)

`gen_aa.py` is the plan model (staging, trailer bays, field times), `build_aa_sim.py` makes the day-sim pages,
`volunteer_roles.py` and `sug_shifts.json` feed `engine/pkg/build_volunteers.py`, `transportation.csv` is the bands' vehicle list.

Kept so the engine's tests and pipeline have a full event to run against (`status: reference`). Things to know:

- `out/aa_sim*.html` are older than the published sim pages in `public/sim/`. Re-running `build_site_data.py` gives different
  sim pages; the published ones are kept. Don't regenerate them.
- `crew.json`'s code word isn't in git, so `build_volunteers.py` makes a new one. Don't commit that.
- Paths come from `engine/pkg/ev.py`; run with `npm run event aa` first (or `EVENT=2026-11-07-aa-championships`).
