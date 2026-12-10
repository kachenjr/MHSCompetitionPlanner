import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { eventBuild } from '../vite-event';
// Public site. The event (events/<id>/) comes in through engine/current-event: see ../vite-event.ts.
// base './' so the built site works from any path (Amplify root, a sub-folder, or opened from disk for a rehearsal)
const ev = eventBuild('public');
export default defineConfig({
  plugins: [react(), ...ev.plugins],
  base: './',
  publicDir: ev.publicDir,
  resolve: { alias: ev.alias, dedupe: ['react', 'react-dom', 'aws-amplify'] },
  server: { fs: { allow: ev.fsAllow } },
  build: { chunkSizeWarningLimit: 1500 },
});
