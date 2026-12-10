import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { eventBuild } from '../vite-event';
// Internal site. Shares code with the public site (@site -> ../site/src) and the event's files and public dir (see ../vite-event.ts).
// node_modules here is a link to ../site/node_modules (npm run link, done automatically by dev/build).
const ev = eventBuild('internal');
export default defineConfig({
  plugins: [react(), ...ev.plugins],
  base: './',
  publicDir: ev.publicDir,
  resolve: { alias: ev.alias, dedupe: ['react', 'react-dom', 'aws-amplify'] },
  server: { fs: { allow: ev.fsAllow } },
  build: { chunkSizeWarningLimit: 1500 },
});
