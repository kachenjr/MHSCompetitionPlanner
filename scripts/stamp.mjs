#!/usr/bin/env node
// Amplify rebuilds an app only when files under its own folder (engine/site or engine/internal) change. An event's data lives in
// events/<id>/ and the school's in school/, so this writes a content hash of everything an event's build reads into
//   engine/site/stamps/<id>.json  and  engine/internal/stamps/<id>.json
// Commit those with the change and both of that event's apps rebuild. Runs before every build (npm run build) and in promote.sh.
//   node scripts/stamp.mjs [<id>]          (default: the current event)
//   node scripts/stamp.mjs --check [<id>]  exit 1 if a stamp is out of date (tests, promote.sh)
// © 2026 Short Guy Studios.
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, readdirSync, readlinkSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2); const check = args.includes('--check');
const id = args.find(a => !a.startsWith('--')) ?? (() => { try { return readlinkSync(join(ROOT, 'engine/current-event')).split('/').pop(); } catch { return null; } })();
if (!id || !existsSync(join(ROOT, 'events', id, 'event.json'))) { console.error('stamp: which event? (npm run event <id>)'); process.exit(1); }

// what a build of this event reads (not docs, notes, pipeline inputs or the stamps themselves)
const INPUTS = [
  'engine/vite-event.ts',
  'engine/site/src', 'engine/site/amplify', 'engine/site/index.html', 'engine/site/vite.config.ts', 'engine/site/package.json', 'engine/site/package-lock.json',
  'engine/site/tsconfig.json', 'engine/site/tsconfig.app.json', 'engine/site/tsconfig.node.json',
  'engine/internal/src', 'engine/internal/index.html', 'engine/internal/vite.config.ts', 'engine/internal/package.json', 'engine/internal/tsconfig.json',
  'school/school.ts', 'school/public',
  `events/${id}/event.json`, `events/${id}/app`, `events/${id}/public`,
  'amplify.yml', 'scripts/use-event.mjs',
];
const SKIP = /(^|\/)(node_modules|dist|\.amplify|\.DS_Store)(\/|$)|amplify_outputs\.json$/;
const files = [];
const walk = p => { if (SKIP.test(p) || !existsSync(p)) return; statSync(p).isDirectory() ? readdirSync(p).sort().forEach(n => walk(join(p, n))) : files.push(p); };
INPUTS.forEach(p => walk(join(ROOT, p)));
const h = createHash('sha256');
for (const f of files) { h.update(relative(ROOT, f) + '\0'); h.update(readFileSync(f)); }
const hash = h.digest('hex').slice(0, 16);

let stale = false;
for (const app of ['site', 'internal']) {
  const out = join(ROOT, 'engine', app, 'stamps', `${id}.json`);
  const old = existsSync(out) ? JSON.parse(readFileSync(out, 'utf8')).hash : null;
  if (old === hash) continue;
  stale = true;
  if (!check) { mkdirSync(dirname(out), { recursive: true });
    writeFileSync(out, JSON.stringify({ event: id, hash, note: 'content hash of what this event\'s build reads; see scripts/stamp.mjs' }, null, 1) + '\n'); }
}
if (check) { console.log(stale ? `stamp: ${id} is out of date (node scripts/stamp.mjs ${id}, then commit)` : `stamp: ${id} up to date (${hash})`); process.exit(stale ? 1 : 0); }
console.log(stale ? `stamp: ${id} -> ${hash}` : `stamp: ${id} unchanged (${hash})`);
