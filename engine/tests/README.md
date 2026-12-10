# Browser tests

> **Since Dec 10, 2026:** `engine/tests/run_all.sh [tests...]` runs against `EVENT` if set, otherwise the AA reference event,
> and puts the previous current event back when it's done. `eventsmoke` (first in the list) checks that every page of any event
> loads, shows that event's name and no other event's words, and uses that event's storage prefix:
> `EVENT=2027-01-23-mepa-preview engine/tests/run_all.sh eventsmoke`. The other tests are written around AA's data.

Playwright scripts that drive the built sites the way volunteers, parking staff, band guides and Control used them on Oct 24, 2026. They run against local previews in **rehearsal mode** (no AWS backend; state lives in the browser), so they are safe to run any time.

```
tests/run_all.sh              # build both sites, serve them, run everything
tests/run_all.sh codetest     # one test
```

- Internal site is served on **4179**, public site on **4181**.
- Local rehearsal sign-in words: `CONTROL`, `DAY`, `CREW`, `PARKING`, `GUIDE`, `THANKYOU` (real words live only in Parameter Store).
- `?clock=1:10pm` or `?clock=fri 6:00pm` on any internal URL pins the rehearsal clock (a bare hour below 8 means PM, so write `7:40am`).
- Screenshots land in `tests/shots/` (git-ignored).

| Test | What it covers |
|---|---|
| `e2e.py` | Parking day walk-through: welcome, post picker, Lot C arrivals, trucks in, director check-in, leaving by gate |
| `voltest.py` | Day code → name → kind of job → job → confirm → parking app; post; rescan says welcome back; check out; Control sees it; volunteer sign maker |
| `msgtest.py` | Control messages, pop-up and the message icon/inbox |
| `setuptest.py` | Setup crew sign-in → checklist: claim, done with who, progress, filters, undo, separate teardown list, Control card and feed |
| `spottest.py` | Trucks in: planned lane suggested, attendant picks the lane they took; next school offered the open lane; map/Control show real lanes; no issue raised; move from Control |
| `fieldtest.py` | Band logo on the field at set clock times, and every logo image loads |
| `guidetest.py` | Band guide flow: meet at truck, "I'm with my band", stage timers, done when off field. |
| `codetest.py` | One day code + two-layer picker: 9 kinds, change job without a code, wrong screen → pick a different job, Control (its own word), wrong code explains the day window |
| `rostertest.py` | Control → Sign-ups: the encrypted SignUpGenius roster (locked until the control word, by hour, name search) |
| `resettest.py` | Control's start-fresh reset (passphrase-gated) and bays returning to empty |
| `jobsweep.py` | Diagnostic, no assertions: prints the job lists on the public page, after sign-in, and in the parking post picker so you can compare them |
| `previewtest.py` | Preview mode before Friday 5 PM: look around the crew app on this phone only, nothing saved; gone after 5 PM |
| `controljobtest.py` | Control works a job without a second word: check in, the job's screen, Back to Control, Open my job / Switch job |
| `finalstest.py` | From prelims awards the guide picks from the ten finalists in finals order, with finals times and its own taps |
| `pubcheck.py` | Public pages render, the public header has no sign-in, crew links forward to internal, internal shares the volunteer page and serves the sim |
| `site/scripts/authtest.mts` | Lambda token authorizer with a mocked SSM: control any time, day code only in its window, SSM down keeps the last good codes (from `site/`: `npx tsx scripts/authtest.mts`) |

The tests use Miamisburg's data (band names, posts, jobs). A new event flavor will need their expectations updated.
