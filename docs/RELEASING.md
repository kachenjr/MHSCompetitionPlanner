# Releasing: one engine, each event on its own branch

**Short version:** work on `main`. Each event's sites deploy from its own branch, `live/<event-id>`. An event gets what's on
`main` only when you promote it: `scripts/promote.sh <event-id>`. To freeze an event (show week, or after the show), stop
promoting it.

```
main ──●──●──●──●──●──●──●──●──     engine, school and every event folder; all work lands here
        \        \        \
         \        \        live/2027-02-06-mepa-show      promoted when you choose
          \        live/2027-01-23-mepa-preview           frozen after Jan 23
           (live/... for every active event)
```

## Why this shape

The Invitational and AA were copies of one repo. AA's fixes never reached the Invitational, because the copy drifted on day one
(AA `WRAPUP.md`, lesson 7). Here, a fix to the engine or the school is made once on `main`, and every event can take it.
Because event-specific files live only in `events/<id>/`, two events never edit the same file, so promoting never conflicts.

What a `live/` branch gives you that a single `main` deploy wouldn't:
- **Move events one at a time.** A change for the Feb 6 show doesn't touch the Jan 23 sites until you promote Jan 23.
- **Freeze.** In show week, promote only what that show needs. After the show, its branch stays exactly as it ran.
- **Roll back.** Point the branch back at an earlier commit (`git push -f origin <commit>:live/<id>`).

## Promote

```
scripts/promote.sh 2027-01-23-mepa-preview --dry-run   # checks, lists the commits it would ship
scripts/promote.sh 2027-01-23-mepa-preview             # pushes main -> live/2027-01-23-mepa-preview
```

It refuses unless: you're on a clean `main`, the event is `active`, its stamp is current, and both sites type-check and build
for that event. Then it fast-forwards `live/<id>` to `main` and pushes, and Amplify deploys that event's two apps.

`promote.sh` pushes, so it is Jarrett's to run.

## Hotfix on show day

Normally: fix on `main`, commit, `scripts/promote.sh <id>`. If `main` has engine changes you don't want on show day yet:

```
git switch -c hotfix live/<id>      # start from what's live
# fix, build, test, commit
git push origin hotfix:live/<id>    # deploy
git switch main && git merge hotfix # bring the fix back to main (promote.sh refuses while live/<id> has commits main lacks)
```

## Stamps (why there are `stamps/` folders)

Amplify rebuilds an app only when files under its app root (`engine/site`, `engine/internal`) change. An event's data lives in
`events/<id>/`, so `scripts/stamp.mjs` writes a hash of everything that event's build reads into
`engine/site/stamps/<id>.json` and `engine/internal/stamps/<id>.json`. `npm run build` re-stamps the current event; commit the
stamps with the change. `promote.sh` refuses a stale stamp.

## Setting up a new event's Amplify apps (once per event)

Two Amplify apps per event, the same as the fall shows, both on the same GitHub repo:

| | Public app | Internal app |
|---|---|---|
| Branch | `live/<id>` (run `promote.sh` once first so it exists) | `live/<id>` |
| Monorepo app root | `engine/site` | `engine/internal` |
| Environment variable | `EVENT=<id>` | `EVENT=<id>` |
| Build settings | `amplify.yml` at the repo root (both apps share it) | same |
| Backend | yes: it deploys this event's AppSync + DynamoDB + authorizer | no: it reads the public app's `amplify_outputs.json` |
| Custom domain | `domains.public` in `event.json` | `domains.internal` |

Then:
1. The first deploy creates the Parameter Store value named in `event.json` `backend.codesParam`, with **no words**. Nothing can
   sign in until you open Systems Manager → Parameter Store and set the words (format: `engine/site/amplify/functions/token-auth/handler.ts`).
   This is deliberate (AA's lesson: its event word was never set, and the seed word stayed live).
2. Rehearse on the real site with `?clock=...`, then Control → Activity → Start fresh.

`scripts/check-deploy.mjs` runs first in both builds. It stops a build that has no `EVENT`, builds a `reference` or `archived`
event, or runs on any branch but `live/<EVENT>`. A misconfigured app can never deploy over another event's sites.

## Event status (`event.json` `status`)

| Status | Meaning |
|---|---|
| `active` | Builds and deploys from `live/<id>`. |
| `reference` | Builds locally (the browser tests run against it) but never deploys. AA is the reference event. |
| `archived` | Docs and data only; doesn't build here. Its code is in its own repo (the Invitational). |

After a show: set it to `reference` or `archived`, delete its Amplify apps when you're done with them, and leave `live/<id>` as
the record of what ran.
