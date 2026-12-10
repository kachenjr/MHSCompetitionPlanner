#!/usr/bin/env node
// Point the engine at one event: engine/current-event -> ../events/<id> (a local link, not in git).
//   node scripts/use-event.mjs <id>       pick an event (a unique prefix is enough: "mepa-p" finds 2027-01-23-mepa-preview)
//   node scripts/use-event.mjs            show the current one and the list
//   EVENT=<id> ...                        the same, from the environment (Amplify sets EVENT per app)
//   node scripts/use-event.mjs --ensure   (before dev/build) EVENT if set, else keep the current link; fail if there is none
// Also links <repo>/node_modules -> engine/site/node_modules, so the event's own .ts/.tsx files (outside engine/) resolve react
// and the engine's types the same way the engine does. © 2026 Short Guy Studios.
import { existsSync, lstatSync, readdirSync, readFileSync, readlinkSync, symlinkSync, unlinkSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const EVENTS = join(ROOT, 'events');
const LINK = join(ROOT, 'engine', 'current-event');
const events = readdirSync(EVENTS).filter(d => !d.startsWith('_') && existsSync(join(EVENTS, d, 'event.json')))
  .map(d => ({ id: d, ...JSON.parse(readFileSync(join(EVENTS, d, 'event.json'), 'utf8')) }));
const buildable = events.filter(e => e.status !== 'archived');

const current = () => { try { return readlinkSync(LINK).split('/').pop(); } catch { return null; } };
const ensure = process.argv.includes('--ensure');   // before dev / build: EVENT wins; otherwise the link must already exist
const want = process.argv.slice(2).find(a => !a.startsWith('--')) || process.env.EVENT;
if (!want && ensure) {
  if (current()) process.exit(0);
  console.error('No event picked. Run `npm run event <id>` in engine/site (or set EVENT=<id>); `npm run event` lists them.'); process.exit(1);
}
if (!want) {
  console.log(`current event: ${current() ?? '(none)'}\n`);
  for (const e of events) console.log(`  ${e.id.padEnd(34)} ${e.status ?? 'active'}${e.id === current() ? '   <- current' : ''}`);
  console.log('\nnode scripts/use-event.mjs <id>   (or npm run event <id> in engine/site)');
  process.exit(0);
}
const hits = buildable.filter(e => e.id === want || e.id.startsWith(want) || e.id.includes(want));
const exact = buildable.find(e => e.id === want);
const ev = exact ?? (hits.length === 1 ? hits[0] : null);
if (!ev) {
  const arch = events.find(e => e.id.includes(want) && e.status === 'archived');
  console.error(arch ? `${arch.id} is archived (${arch.archivedNote ?? 'its code is in its own repo'}); it does not build here.`
    : hits.length ? `"${want}" matches more than one event: ${hits.map(e => e.id).join(', ')}` : `no event "${want}". Events: ${buildable.map(e => e.id).join(', ')}`);
  process.exit(1);
}
const target = `../events/${ev.id}`;
if (current() !== ev.id) {
  try { if (lstatSync(LINK)) unlinkSync(LINK); } catch { /* no link yet */ }
  symlinkSync(target, LINK);
}
const nm = join(ROOT, 'node_modules');
try { lstatSync(nm); } catch { symlinkSync('engine/site/node_modules', nm); }
if (!ensure || process.env.EVENT) console.log(`event: ${ev.id} (${ev.name}, ${ev.date})`);
