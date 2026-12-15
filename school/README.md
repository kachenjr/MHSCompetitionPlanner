# Miamisburg High School: what every event shares

Everything here is the same whichever show we're hosting. Change it once and every event picks it up on its next build.

| Path | What |
|---|---|
| `school.ts` | `SCHOOL` (name, address), `SPONSOR` (Kettering Health, shown when an event's `event.json` has `"sponsor": true`), `VOL_PARKING_SPOTS` (the greenhouse lot and its walk), `FIELD_POSTS` and `fieldDirections()` (the stadium-show parking posts and gate directions used by AA) |
| `site_base.json` | Time zone, map frame, geo transform and map layers. `scripts/new-event.mjs` copies it into a new event's `app/site.json` |
| `public/` | Served by every event's sites under the event's own `public/`: the aerial (`map/ortho.jpg`), the sponsor logo, the default icon |
| `kml/` | Campus KML drawings (lots, lanes, gates, walk paths) and their converted `.json` (`engine/pkg/kml2json.py`) |
| `base/` | The aerial source and its `ortho.json`, the Oct 24 site layout |
| `reference/` | Slides and documents from the school or the boosters. `reference/mepa_2026/`: last year's MEPA indoor/outdoor maps, `build_overlay.py` (puts them on the marching KML), `preview.jpg` |
| `kml/MEPA_2026_on_Marching_Plan.kmz` | The marching plan with last year's MEPA maps on it (open in Google Earth). `MEPA_2026_layer.kml` and `kml_mepa.json` are the MEPA routes, gates, doors and rooms alone |

Event-specific places (where a show parks its buses, where a crew stands) belong in the event's `app/places.ts`, which can
build on what's here.
