# Engine backlog

What the engine still assumes, written Dec 10, 2026 when the repo was split into engine / school / events. The split moved
everything that differed between the two fall shows into `event.json` and `events/<id>/app/`. What's left below is mostly
**field show vs indoor show**, because the engine has only ever run fall marching band shows.

The MEPA scaffolds (`events/2027-01-23-mepa-preview`, `events/2027-02-06-mepa-show`) build and pass `tests/eventsmoke.py`
with no units, jobs or tasks. Everything below is what it takes to fill them in.

## 1. Needed for the MEPA shows (before Jan 23)

Ordered by what blocks what. Most need facts from Jarrett or MEPA first (marked **ask**).

| # | What | Where it bites | Notes |
|---|---|---|---|
| 1 | **ask** The indoor layout: unload doors, trailer/van parking, equipment staging, warm-up rooms (body, equipment, music), the performance gym and its entrances, spectator entrance, ticket table, concessions, hospitality, critique | No drawing of the inside yet: `school/kml` has the outdoors only (`layers.indoor` is 4 hallway paths to the Commons) | A Google Earth drawing like the fall ones works; a floor plan (PDF/photo) with Jarrett's notes is enough to start. This belongs in `school/`: both MEPA shows use it, and any later indoor show. **Started Dec 14:** last year's MEPA maps are on the KML (`school/kml/MEPA_2026_on_Marching_Plan.kmz`, `kml_mepa.json`); 2027 changes still to confirm. |
| 2 | **ask** The schedule: units, classes, check-in / warm-up rotation / performance times, awards | Every page | MEPA uses CompetitionSuite like MSBA did? Then an importer (§3, item 2) pays off twice. |
| 3 | An indoor plan model in `events/<id>/pipeline/` writing the same plan JSON (`out/plan_<plan>_expected.json`) | `engine/pkg/data.sh` | AA's `gen_aa.py` is the example. Units walk door → staging → warm-up rooms → gym floor → exit → reload, instead of lots → warm-up A/B/C → field → stands. |
| 4 | Warm-up areas are typed as exactly `'A' \| 'B' \| 'C'` | `site/src/lib/site.ts:12,25`, `build_site_data.py` `LAYERS.warmups` | Make them ids from the data (`Gym 2`, `Cafeteria`, ...) with labels. |
| 5 | "Visiting school" = a band with trucks (`trucks.length > 0`) | `site/src/lib/site.ts` `VISITING`, `internal/src/components/LotMap.tsx:15`, `internal/src/pages/Control.tsx:26,94` | Units that bring a van or nothing vanish from arrivals and Control counts. Use the explicit `host` flag. |
| 6 | Wording by kind: "band", "director packet", "trucks and buses", "field", "stands" | `site/src/pages/School.tsx` (the stops), `Schools.tsx`, `components/BandViews.tsx`, `internal/src/pages/Guide.tsx:57` ("north end of the stadium"), guide stages `STOPS` in `internal/src/lib/live.tsx` | `event.json` `kind` is already `indoor` for MEPA; give the engine a word list per kind (unit/band, floor/field, ...) and an indoor set of packet stops. |
| 7 | Control's stat tiles are field-show tiles (trucks in, spectator lanes, lot FULL) | `internal/src/pages/Control.tsx` | Per-kind tile set; the live map, people, messages and setup card are fine as they are. |
| 8 | Field geometry in code: staging point `[677,-379]`, visitor stands `[805,-540]` | `internal/src/lib/live.tsx:166,169`, `site/src/components/BandViews.tsx:128` | Move to `site.json` layers (named points). |
| 9 | Volunteer jobs for an indoor show | `events/<id>/pipeline/volunteer_roles.py` (new), job ids used in code: `band-guide`, `setup-crew`, `parking-manager` (`internal/src/lib/vol.ts`, `pages/Crew.tsx`, `pages/Hello.tsx`, `site/src/components/SignUp.tsx`), `Bake Sale Items` (`components/Signups.tsx:20`) | Keep those ids if the jobs exist (unit guides = `band-guide` works as is), or move the special cases into `places.ts`. |
| 10 | Per-job timelines are named after the fall gates (`gate_a`, `gate_b`, ...) | `engine/pkg/build_volunteers.py` `timeline()` | Indoor timeline kinds, or timelines from the plan. |
| 11 | `PLAN == 'aa'` switches in the pipeline | `engine/pkg/build_site_data.py`, `build_volunteers.py`, `school_maps.py`, `school_packets.py` | Turn each into an `event.json` `pipeline` option as the MEPA model needs it. |
| 12 | Times: 10:00 AM base; the clock badge shows 7 AM to 11 PM; "a bare hour below 8 is PM" in `?clock=`; show day window | `site/src/App.tsx:47`, `site/src/lib/clock.ts:16,40`, `fmtT` | Fine if MEPA runs inside 7 AM to 11 PM; times before 10:00 are just negative. Check once the schedule is in. |
| 13 | Two awards sessions (`spectators.awards: [number, number]`) | `site/src/lib/site.ts`, `awardsOf()` | One session for MEPA probably. |
| 14 | "band room" in engine copy (Crew page volunteer check-in, host band's stops) | `internal/src/pages/Crew.tsx:125,132,135,174`, `site/src/lib/site.ts:20`, `BandViews.tsx:118` | Use `SCHOOL.volunteerCheckin` (`school/school.ts`); confirm where check-in is for an indoor show. |
| 15 | An exhibition row only for `Lakota West` | `site/src/components/BandViews.tsx:19` | Read exhibitions from `places.ts`. |
| 16 | Setup tasks, posts, volunteer parking, info cards for each MEPA show | `events/<id>/app/setupTasks.ts`, `places.ts`, `content.tsx` | Placeholders now. Volunteer parking defaults to the Greenhouse church (AA's): confirm. |
| 17 | **ask** Art, colors, names, domains, sponsor | `event.json` (`name`, `brand`, `theme`, `domains`, `sponsor`), `public/brand/` | The names are working names; the theme is a placeholder blue/teal. |

## 2. Housekeeping

- AA's model (`events/2026-11-07-aa-championships/pipeline/gen_aa.py`, `build_aa_sim.py`) is archived as it ran. It expects the
  old paths (`pkg/out`, `tools/day_sim` with `AA_EVENT`). It isn't rerun; AA's outputs are committed.
- AA's committed `out/aa_sim*.html` are older than the sim pages it published (Henry County's bays moved after the last
  commit of those files), so `build_site_data.py` from them gives a slightly different sim than AA's `public/sim/`. The published
  pages are the record.
- The rehearsal `LOCAL` words in `internal/src/lib/auth.ts` include AA's first (seed) words. They only work with no backend
  (rehearsal), and they're public anyway.

## 3. From the AA wrap-up (the next version, not needed for MEPA)

From `events/2026-11-07-aa-championships/WRAPUP.md`, the lessons that are engine work:

1. **Edits without a deploy**: setup tasks, table spots, job notes and a banner editable from Control (stored in the backend).
2. **Import the official schedule** from CompetitionSuite logistical pages, prelims and finals, and switch to finals from Control.
3. **Event rules in data** (draw order, finals size, retreat), confirmed by the directors, shown in one place.
4. **Code-word check on Control**: which words work right now, and a warning when the event window has none. (The no-words
   first value in `backend.ts` already makes a forgotten word fail closed.)
5. **One command rebuilds every output**: `npm run data` now rebuilds site data, packets and job pages; printouts
   (`engine/tools/`) still run one by one. A "print center" page is the goal.
6. **Own the sign-ups** (WhosMyCrew) instead of importing SignUpGenius exports.
