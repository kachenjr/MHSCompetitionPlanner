# Miamisburg Invitational — event website (AWS Amplify)

> **Engine since Dec 10, 2026.** This README was written for the Oct 24 Invitational; the app works the same way, but
> data comes from the current event (`events/<id>/`, picked with `npm run event <id>`). Path map: `docs/ARCHITECTURE.md`.
> Deploys: `docs/RELEASING.md`.

One site, four kinds of visitor:

| Who | How they get in | What they see |
|---|---|---|
| Visiting schools, families | Just open the site | “Are you from a school or looking for general info?” → pick your school → schedule, where your trucks enter and park, where buses drop off and go park, where your warm-up is, and a button that opens the simulation right before your trucks and buses arrive (spectator cars hidden). General information shows **Parking right now** (Lot B lanes with space / filling / full, or *Lot B is full*) once the parking crew has posted a status in the last 4 hours. |
| Parking staff | Sign-in card (QR or code) | After the name, **pick a post** (Gate A, C, D, B, E, Lot B, Roaming; change any time). **Arrivals**: the schools whose trucks come in at your gate, with **Check in** (everyone else gets an alert). **Leaving**: the schools that leave by your gate, with **Left site** (and undo). **Lot B lanes**: Open / Filling / Full per lane and a *Lot B is full* switch (two taps), which also feeds the public page. Lot map: tap a bay → *trucks have left* / *a different school is here*, tap a truck → *gone*. |
| Band guides | Sign-in card | Pick the band you’re guiding; countdown to the next step; **5-minute warnings** before leaving for warm-up and before warm-up ends; optional GPS sharing; **Band is moving to …** button (alerts control). |
| Control (Jarrett) | Sign-in card | Live map built from everyone’s inputs (bays, trucks, band dots from GPS or last move), overdue arrivals and issues, Lot B lanes (can set them too), who is at which post, schools that have left, activity log with undo, **send a message** to everyone / a role / one person, and a printable sheet of sign-in cards with QR codes. |

## Two sites, one repo (Oct 20)
| Site | Amplify app | Folder (monorepo root) | Has |
|---|---|---|---|
| invitational.miamisburgboosters.org | the original app (owns the backend) | `site/` | home, schools + packets, info, volunteer recruiting, simulation |
| internal-invitational.miamisburgboosters.org | second app, frontend only | `internal/` | all of that + staff, guide, Control, sign-in, volunteer job pages |
- Both build from `main`. Amplify rebuilds only the app whose folder changed: staff-screen work in `internal/` never touches the public site.
- `internal/` imports the public pages, data and `public/` files from `site/` (`@site/...` = `site/src/...`), and its `node_modules`
  is a link to `site/node_modules`. Because of that, `npm run build` and `npm run data` here refresh `internal/src/data/stamp.json`
  (a hash of `site/src`, `site/public`, `package*.json`): commit it and the internal site rebuilds with the change.
- The internal build copies the public site's `amplify_outputs.json`, so both sites use the same backend (check-ins, lanes,
  the public parking card). Backend changes (`site/amplify/`) deploy with the public app.
- The public site keeps no staff code: staff routes show "moved", and old `?t=` / `?crew=` links are forwarded to the internal site.
- Staff sign-in uses three crew code words in Parameter Store (see "Sign-in codes"). Crew-page code hash: `../internal/src/data/crew.json`.
- Local: `npm run dev` here (public), `cd ../internal && npm run dev` (internal, port 5174).

## Volunteer pages
- **Recruiting** (`#/volunteer`, public, not linked from the home page): every job with what it is, its shifts and a Sign up button to SignUpGenius.
- **Day of** (`#/crew`, `#/crew/<job>`): opens on the internal site from the shared link `/?crew=<code>#/crew` (code in `tokens/crew-code.txt`, not in git;
  the page keeps it on the phone). Each job shows right now / next from the parking plan, its shifts, where (map), the job, and who to call.
- Content: `../pkg/volunteer_roles.py` (jobs, shifts from SignUpGenius, map pins); timelines: `../pkg/build_volunteers.py` (part of `npm run data`).

## Deploying on AWS Amplify

Yes — Amplify Hosting is the “connect it and they do the rest” service. Point it at a Git repository; every push builds and
publishes the site. Because this site also has a small backend (the live check-ins, alerts and messages), it uses
**Amplify Gen 2**, which builds that backend from the `amplify/` folder in the same push. That needs a Git provider
(GitHub, GitLab, Bitbucket or CodeCommit); the drag-and-drop upload only works for plain static sites.

1. The planning folder is the Git repo (remote: `git@github.com:kachenjr/CompetitionParkingPlanner.git`, private) and this
   `site/` folder is the app inside it. Push with `git push -u origin main --tags`.
   `site/tokens/tokens-private.csv` is in `.gitignore` on purpose — never push it.
2. AWS console → **Amplify** → **Create new app** → GitHub → pick the repo and the `main` branch → tick
   **My app is a monorepo** and enter `site` as the root directory. Amplify reads `amplify.yml` at the repo root
   (it builds from `site/`) and the `site/amplify/` backend; accept the defaults → **Save and deploy**.
   The first deploy takes about 10–15 minutes (it creates the API, a small database and the token-check function).
3. Your site is at `https://main.<app-id>.amplifyapp.com` (add a custom domain under *Hosting → Custom domains* if you like).
4. Open the internal site, sign in with the control code word, go to **Sign-in links**: type each crew's word to get its link
   (text it to the crew) and a QR sign to print. See "Sign-in codes" below.

Cost for an event day is pennies (AppSync, DynamoDB, Lambda on demand; hosting in the free tier).

## Sign-in codes (crew code words)

Three code words, one per crew: parking (`staff`), band guides (`guide`) and `control`. Send them to each crew by text or group
message, or as a sign-in link `https://internal-invitational.miamisburgboosters.org/?t=WORD` (Control -> *Sign-in links* makes the
links and a printable QR sign for the volunteer check-in table). Case and spaces don't matter ("Cone head" = CONEHEAD).

- **Where they live:** AWS console -> Systems Manager -> Parameter Store -> `/invitational/role-codes`, JSON like
  `{"staff":"CONEHEAD","guide":"BANDAID","control":"VALHALLA"}`. Edit the value there to change a word; no deploy needed. The server
  re-reads it every 2 minutes and keeps an accepted sign-in for 5, so a change is live within ~10 minutes and phones on the old word
  are signed out with a "sign in with the new one" message. A list (`"guide":["BANDAID","NEWWORD"]`) lets two words work while you switch.
- The first values come from `amplify/backend.ts`. A deploy keeps the console value unless that text changes, so leave it alone.
- **Identity:** each phone gets its own id for its crew (e.g. "Parking 7F3", kept on the phone) plus the name the person types, so
  posts, guide bands and direct messages never mix. Control's *Bands & people* tab lists everyone: name, phone id, last action.
- The volunteer job pages (`#/crew`) don't need a code right now (testing; `internal/src/lib/open.ts`).

## Rehearsing before the event

Without AWS (one computer, several tabs stay in sync):

```
npm install
npm run build && npx vite preview        # http://localhost:4173
```

Open one tab per role, e.g. `http://localhost:4173/?t=parking&clock=17:05` (without AWS the words `parking`, `guide` and `control` sign in). `clock=` runs that tab on a
pretend show-day clock (add `&speed=10` to make it run 10× faster; `?clock=off` stops it). The screen says “Rehearsal mode”
when it is not connected to the cloud. After deploying you can use `?clock=` on the real site too, to practice with phones.

## Updating the plan

The site’s maps and times come from the simulation’s chosen plan (`pkg/out/plan_north_flip_b_expected.json`).
After re-running the simulation: `npm run data` (rebuilds `src/data/site.json`, `public/map/ortho.jpg`, `public/sim/`, the school maps,
`src/data/packets.json` and the director-packet PDFs in `public/packets/`), then push. The PDFs need Python Playwright
(`pip install playwright && playwright install chromium`); without it the rest still rebuilds.

Each school's page (`#/school/<name>`) is that school's director packet: schedule, truck/bus map and steps, band-movement map
and steps, and a **Download director packet (PDF)** button. Send directors the link to their page or the PDF.

## Good to know

- **Alerts** reach anyone who has the site open: an in-page banner + sound + vibration, and a system notification when
  the tab is in the background (Android, desktop). iPhones only show system notifications for sites added to the Home
  Screen (Share → Add to Home Screen); the in-page banner always works. Tap *Turn on alerts* once on each phone.
- **GPS** works while the guide’s screen is on with the page open; phones pause it when locked. The “moving to” button
  is the backup and also alerts control.
- Any current code word can technically write any record; the screens keep people to their role. Keep the control word to control.
- Lot B status is in the Activity log (source of truth) and copied to the public `LotStatus` table. The public page reads that table
  with the read-only API key (valid 365 days from the deploy that created it); until the backend has redeployed it just stays hidden.
- No offline queue: if a phone has no signal, the button shows “Not saved” and they can tap again.

## Layout

```
amplify/            backend (Gen 2): data/resource.ts (Activity log + GuidePosition + LotStatus, public read-only API key), functions/token-auth (Lambda authorizer: crew code words from Parameter Store)
../amplify.yml      Amplify build (repo root, appRoot site): deploy backend, copy amplify_outputs.json, build the site
src/lib/            site data, clock, sign-in, data layer (cloud + local rehearsal), live state, alerts
src/pages/          Home, Schools, School, Info, SignIn, Staff, Guide, Control
src/components/     SiteMap (pan/zoom aerial), layers, lot map, band views
public/map, sim     aerial image and the simulation page
scripts/            stamp-internal.mjs (internal rebuild stamp)
tokens/             crew-code.txt (volunteer job pages code; not in git). tokens-private.csv = old sign-in cards, no longer used
```
