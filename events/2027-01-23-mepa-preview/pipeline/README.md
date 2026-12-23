# MEPA Preview Show: pipeline

This event's own Python and inputs. `engine/pkg/ev.py` puts this folder on `sys.path`, so `engine/pkg` scripts import
`volunteer_roles.py` from here.

What the engine's pipeline (`engine/pkg/data.sh`) expects from this event:

| File | What | Example |
|---|---|---|
| `../out/plan_<plan>_expected.json` | The plan: entities, legs, timelines, bays (`event.json` `pipeline.plan` names it) | AA: `gen_aa.py` |
| `volunteer_roles.py` | `SUG`, `CONTACTS`, `MOST_NEEDED`, `GROUPS`, `ROLES` | AA: `../../2026-11-07-aa-championships/pipeline/volunteer_roles.py` |
| `../out/<sim>.html` | Simulation pages (`event.json` `pipeline.sim`) | AA: `build_aa_sim.py` |

Until there is a plan, the sites build from the placeholder data in `../app/` (no schools, no jobs).

Until there is a plan, `build_mepa_volunteers.py` writes `../app/volunteers.json` (the volunteer jobs) directly. Run it after
changing a job, then re-stamp.
