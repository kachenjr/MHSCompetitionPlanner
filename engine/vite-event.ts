// What both sites' vite.config.ts share: which event this build is for, and how its files reach the engine.
//   @event/...   -> events/<id>/...           (event.json, app/ data and code, public/)   via the engine/current-event link
//   @school/...  -> school/...                (Miamisburg HS: facts every event shares)
//   @site/...    -> engine/site/src/...       (so event code can import the engine's types and helpers)
// Public files are layered: school/public first, then events/<id>/public on top (same path = the event's file wins).
// index.html gets the event's title, description, icons and colors from event.json ({{...}} placeholders).
// Pick the event with `npm run event <id>` (or EVENT=<id>). © 2026 Short Guy Studios.
import { cpSync, createReadStream, existsSync, readFileSync, realpathSync, statSync } from 'node:fs';
import { extname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import type { Plugin } from 'vite';

export const ENGINE = fileURLToPath(new URL('.', import.meta.url)).replace(/\/$/, '');
export const ROOT = resolve(ENGINE, '..');
const LINK = join(ENGINE, 'current-event');

export function currentEvent() {
  if (!existsSync(LINK)) throw new Error('No event picked: run `npm run event <id>` in engine/site (or set EVENT=<id>). `npm run event` lists them.');
  const dir = realpathSync(LINK);
  const cfg = JSON.parse(readFileSync(join(dir, 'event.json'), 'utf8'));
  if (process.env.EVENT && !dir.endsWith('/' + process.env.EVENT)) throw new Error(`EVENT=${process.env.EVENT} but engine/current-event points at ${dir}: run npm run event`);
  return { dir, cfg, id: dir.split('/').pop()! };
}

const MIME: Record<string, string> = { '.json': 'application/json', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp',
  '.svg': 'image/svg+xml', '.pdf': 'application/pdf', '.html': 'text/html', '.webmanifest': 'application/manifest+json', '.css': 'text/css' };

/** school/public under the event's public dir: served in dev, copied into dist (without overwriting the event's files) at build */
function schoolPublic(eventPublic: string, schoolPublicDir: string): Plugin {
  let outDir = '';
  return {
    name: 'mhs-school-public',
    configResolved(c) { outDir = resolve(c.root, c.build.outDir); },
    configureServer(server) {
      server.middlewares.use((req, res, next) => {
        const p = decodeURIComponent((req.url || '').split('?')[0]);
        if (!p || p.endsWith('/') || existsSync(join(eventPublic, p))) return next();
        const f = join(schoolPublicDir, p);
        if (!f.startsWith(schoolPublicDir) || !existsSync(f) || !statSync(f).isFile()) return next();
        res.setHeader('Content-Type', MIME[extname(f)] ?? 'application/octet-stream'); createReadStream(f).pipe(res);
      });
    },
    writeBundle() { if (existsSync(schoolPublicDir)) cpSync(schoolPublicDir, outDir, { recursive: true, force: false, errorOnExist: false }); },
  };
}

/** {{key}} in index.html from event.json "html" and "theme" */
function eventHtml(cfg: any, which: 'public' | 'internal'): Plugin {
  const h = cfg.html ?? {}; const icons = h.icons ?? {};
  const vals: Record<string, string> = {
    title: which === 'internal' ? (h.internalTitle ?? `${cfg.short} · Crew`) : (h.title ?? cfg.name),
    description: h.description ?? `${cfg.name}, ${cfg.dateLong} at ${cfg.venue}.`,
    themeColor: cfg.theme?.stage ?? '#0b0a0c',
    icon32: icons['32'] ?? 'icon.svg', icon64: icons['64'] ?? icons['32'] ?? 'icon.svg', icon180: icons['180'] ?? icons['64'] ?? 'icon.svg',
    preload: which === 'public' && cfg.brand?.art ? `<link rel="preload" as="image" href="./${cfg.brand.art}" />` : '',
    theme: themeCss(cfg.theme),
  };
  return {
    name: 'mhs-event-html',
    transformIndexHtml(html) {
      return html.replace(/\{\{(\w+)\}\}/g, (_, k) => { if (!(k in vals)) throw new Error(`index.html: unknown {{${k}}}`); return vals[k]; });
    },
  };
}

/** event.json "theme" -> CSS variables that win over the engine's defaults in styles.css (:root:root is more specific than :root) */
function themeCss(t: any): string {
  if (!t) return '';
  const vars = (o: Record<string, string | undefined> = {}) => Object.entries(o).filter(([, v]) => v).map(([k, v]) => `--${k}:${v}`).join(';');
  // stagePurple: the bright color on the dark stage (header bands, hero wave); glowA/glowB: the hero's glow, center then edge
  const light = vars({ accent: t.accent, gold: t.gold, purple: t.purple, teal: t.teal ?? t.gold, stage: t.stage, 'head-a': t.headA ?? t.purple, 'head-b': t.headB ?? t.gold,
    'stage-purple': t.stagePurple, 'glow-a': t.glowA, 'glow-b': t.glowB, ...(t.light ?? {}) });
  const dark = vars(t.dark ?? {});
  return `<style id="event-theme">:root:root{${light}}${dark ? `@media (prefers-color-scheme:dark){:root:root{${dark}}}` : ''}</style>`;
}

/** aliases, public dir and plugins for one of the two sites */
export function eventBuild(which: 'public' | 'internal') {
  const ev = currentEvent();
  const school = join(ROOT, 'school');
  const eventPublic = join(ev.dir, 'public');
  console.log(`[event] ${ev.id}: ${ev.cfg.name} (${which} site)`);
  return {
    event: ev,
    publicDir: eventPublic,
    alias: { '@event': ev.dir, '@school': school, '@site': join(ENGINE, 'site', 'src'), '@internal': join(ENGINE, 'internal', 'src') },
    plugins: [schoolPublic(eventPublic, join(school, 'public')), eventHtml(ev.cfg, which)],
    fsAllow: [ROOT],
  };
}
