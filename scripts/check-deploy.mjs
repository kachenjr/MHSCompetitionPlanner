#!/usr/bin/env node
// Amplify build guard (first step of both apps' builds, amplify.yml): refuse to deploy
//   - without EVENT set on the Amplify app,
//   - an event that isn't active (archived, or the reference event kept for tests),
//   - from any branch but live/<EVENT> (so main, or another event's branch, can never deploy over this event's sites).
// ALLOW_BRANCH=<branch> on the Amplify app lets one other branch through (a rehearsal app). © 2026 Short Guy Studios.
import { existsSync, readFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const { EVENT, AWS_BRANCH, ALLOW_BRANCH } = process.env;
const fail = (m) => { console.error(`check-deploy: ${m}`); process.exit(1); };
if (!EVENT) fail('set the environment variable EVENT=<event-id> on this Amplify app (App settings -> Environment variables).');
const f = join(ROOT, 'events', EVENT, 'event.json');
if (!existsSync(f)) fail(`no events/${EVENT}/event.json on this branch.`);
const ev = JSON.parse(readFileSync(f, 'utf8'));
if (ev.status && ev.status !== 'active') fail(`${EVENT} is ${ev.status}: it is not deployed from this repo.`);
const want = `live/${EVENT}`;
if (AWS_BRANCH && AWS_BRANCH !== want && AWS_BRANCH !== ALLOW_BRANCH) fail(`this app builds ${EVENT}, which deploys only from ${want} (this is ${AWS_BRANCH}).`);
console.log(`check-deploy: ${EVENT} from ${AWS_BRANCH ?? '(local)'} ok`);
