#!/usr/bin/env node
// Make a new event folder from events/_template, with the school's base map (school/site_base.json) as its starting site data.
//   node scripts/new-event.mjs <yyyy-mm-dd-slug> --name "MEPA Preview Show" [--short "MEPA Preview"] [--top MEPA] [--sub "Preview Show"]
//        [--kind indoor|field] [--slug mepa-preview]
// The date comes from the id. --slug is the short name used in the domains and storage keys (default: the id without the date).
// Then: npm run event <id> in engine/site, and the to-do list in the new README.md. © 2026 Short Guy Studios.
import { cpSync, existsSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { dirname, extname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const [id, ...rest] = process.argv.slice(2);
const opt = {}; for (let i = 0; i < rest.length; i += 2) opt[rest[i].replace(/^--/, '')] = rest[i + 1];
const m = /^(\d{4})-(\d{2})-(\d{2})-([a-z0-9-]+)$/.exec(id ?? '');
if (!m || !opt.name) { console.error('usage: node scripts/new-event.mjs <yyyy-mm-dd-slug> --name "Event name" [--short ..] [--top ..] [--sub ..] [--kind indoor|field] [--slug ..]'); process.exit(1); }
const dir = join(ROOT, 'events', id);
if (existsSync(dir)) { console.error(`events/${id} already exists`); process.exit(1); }

const day = `${m[1]}-${m[2]}-${m[3]}`; const d = new Date(day + 'T12:00:00Z');
const fmt = (o) => d.toLocaleDateString('en-US', { ...o, timeZone: 'UTC' });
const V = {
  id, day, name: opt.name, short: opt.short ?? opt.name, top: opt.top ?? opt.name.split(' ')[0], sub: opt.sub ?? opt.name.split(' ').slice(1).join(' '),
  kind: opt.kind ?? 'field', slug: opt.slug ?? m[4],
  dateLong: fmt({ weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' }), dateShort: fmt({ month: 'short', day: 'numeric', year: 'numeric' }),
  today: new Date().toISOString().slice(0, 10),
};
cpSync(join(ROOT, 'events', '_template'), dir, { recursive: true });
const TEXT = new Set(['.json', '.md', '.ts', '.tsx', '.webmanifest']);
const walk = (p) => statSync(p).isDirectory() ? readdirSync(p).forEach(n => walk(join(p, n))) : TEXT.has(extname(p)) &&
  writeFileSync(p, readFileSync(p, 'utf8').replace(/\{\{(\w+)\}\}/g, (s, k) => (k in V ? V[k] : s)));
walk(dir);
// starting site data: the school's map and layers, no schools yet (the event's pipeline replaces it)
const base = JSON.parse(readFileSync(join(ROOT, 'school', 'site_base.json'), 'utf8'));
const site = { title: `${V.short} · ${V.dateShort}`, date: day, tz: base.tz, t0: base.t0, plan: 'none', version: 'scaffold', map: base.map, geo: base.geo,
  layers: base.layers, bays: [], parkBays: [], bands: [], spectators: { regularDay: 0, regularEvening: 0, handicap: 0, lateOpens: null, awards: [0, 0] } };
writeFileSync(join(dir, 'app', 'site.json'), JSON.stringify(site));
console.log(`events/${id}: ${V.name}, ${V.dateLong} (${V.kind}). Next: cd engine/site && npm run event ${id}`);
