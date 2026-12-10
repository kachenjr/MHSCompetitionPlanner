# One-off tools

> **Since Dec 10, 2026:** these tools read the current event (`npm run event <id>`) through `engine/pkg/ev.py`; school files
> come from `school/`. Several are written around a field show (bays, trailers, the stadium) and need work for an indoor
> show (`docs/ENGINE_BACKLOG.md`). Printouts with full names stay local (`events/<id>/printouts/private/`, ignored by git).

Helpers used to produce print material and analysis for the Oct 24, 2026 Miamisburg Invitational. Not part of `npm run data`.

| Tool | Use |
|---|---|
| `qr_signs/signs.html` | The 4 printed volunteer check-in QR signs (PARKING, DIRECTOR CHECK-IN, BAND GUIDE, EVERYONE ELSE). QR codes are embedded PNGs. |
| `qr_signs/to_pdf.py` | `python3 tools/qr_signs/to_pdf.py [signs.html] [out.pdf]` prints the sheet to PDF (Letter, one sign per page). |
| `setup_map/setup_map.py` | Setup map with every table (T#) and sign (S#) as a labeled dot on the aerial. `python3 tools/setup_map/setup_map.py tools/setup_map/tasks.json out_dir/`. Sign labels in the script are Miamisburg-specific. |
| `analysis/lot_a_lights_sims.py` | Lot A light-pole layout options compare page (decided: `LOTA_SPLIT='4'`). Run from `pkg/`. |
| `logistics_map/make_map.py` | Director truck & bus logistics map (Letter landscape PDF + PNG): Gate A for warm-up A/B, Gate C for warm-up C, buses to the bus lot at Gate E, truck lanes without school names, Lot C pull-up line. `python3 tools/logistics_map/make_map.py tools/logistics_map/` |
| `peak_parking/` | Peak-state truck parking plans on the painted lot lines. `best_plan.py <event_dir> <plan.json> [schedule_rotation.csv]` finds the best assignment; `peak_map.py <event_dir> <plan.json>` draws it (PDF/PNG). Geometry in `lanes.py`, band data and vehicle lengths in `bands.py`. `bays.py <plan.json> <event_dir>`: the named parking bays (A1-A12, B1-B12, C1-C12, L1) and which a plan puts each school in. |
| `rsvg.py` | Render an SVG to PNG with Chromium: `python3 tools/rsvg.py in.svg out.png 1200 [bg]`. |
| `shoot.py` | Screenshot helper for the local internal preview. |

## Remaking the QR signs

Each QR is `https://<internal domain>/?t=<code word>` plus `&s=dci` for the DIRECTOR CHECK-IN sign (shows only the 2 director check-in tables). Control → Sign-in links also draws these on screen.

```
npx qrcode -w 900 -o parking.png "https://internal-invitational.miamisburgboosters.org/?t=<WORD>"
```

Swap the PNG into `signs.html` as a `data:image/png;base64,...` image, then run `to_pdf.py`. Scan every printed code before the event.
