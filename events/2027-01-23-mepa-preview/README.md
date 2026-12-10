# MEPA Preview Show

Saturday, January 23, 2027 at Miamisburg High School. Made from `events/_template` on 2026-12-10.

- Config: `event.json` (names, dates, domains, Parameter Store name, colors). Pick this event: `cd engine/site && npm run event 2027-01-23-mepa-preview`.
- What the sites read: `app/` (site data, packets, jobs, setup tasks, posts, info cards). Public files: `public/`.
- Log: `DECISIONS.md`. Scratch: `notes/` (not in git).
- Deploys from the branch `live/2027-01-23-mepa-preview` (`docs/RELEASING.md`).

## To do before this event can go live

- [ ] Confirm the event's name, the domains in `event.json`, and set up its two Amplify apps (`docs/RELEASING.md`).
- [ ] Set the code words in Parameter Store (`backend.codesParam`) after the first deploy; nothing signs in until you do.
- [ ] Schedule: units, classes, times (CompetitionSuite link in `event.json` `schedule`).
- [ ] Site plan and model (`pipeline/`), then `engine/pkg/data.sh`.
- [ ] Volunteer jobs (`pipeline/volunteer_roles.py`), SignUpGenius link (`event.json` `signup`).
- [ ] Setup tasks (`app/setupTasks.ts`), posts and volunteer parking (`app/places.ts`), info cards (`app/content.tsx`).
- [ ] Art, icons and colors (`public/brand/`, `event.json` `brand`, `html.icons`, `theme`).
