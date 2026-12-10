// Amplify rebuilds an app only when files in its own folder change. The internal app (../internal) also uses this
// folder's code, data and public files, so this writes a content hash of them to ../internal/src/data/stamp.json.
// Commit that file with your change and the internal site rebuilds too. Runs with `npm run data` and before `npm run build`.
import { createHash } from 'node:crypto';
import { readdirSync, readFileSync, writeFileSync, existsSync, statSync } from 'node:fs';
import { join, relative } from 'node:path';

const SKIP = new Set(['public/amplify_outputs.json']);
const files = [];
const walk = d => { for (const n of readdirSync(d).sort()) { const p = join(d, n); statSync(p).isDirectory() ? walk(p) : files.push(p); } };
['src', 'public'].forEach(walk);
files.push('package.json', 'package-lock.json');
const h = createHash('sha256');
for (const f of files) { const r = relative('.', f); if (SKIP.has(r)) continue; h.update(r + '\0'); h.update(readFileSync(f)); }
const hash = h.digest('hex').slice(0, 16);
const out = '../internal/src/data/stamp.json';
const old = existsSync(out) ? JSON.parse(readFileSync(out, 'utf8')).site : null;
if (old !== hash) { writeFileSync(out, JSON.stringify({ site: hash, note: 'content hash of site/src, site/public and site/package*.json; see site/scripts/stamp-internal.mjs' }, null, 1) + '\n'); console.log('internal stamp', hash); }
else console.log('internal stamp unchanged', hash);
