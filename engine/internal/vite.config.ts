import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { fileURLToPath } from 'node:url';
// Internal site. Shares code, data and public files with the public site in ../site:
//   @site/...  -> ../site/src/...      public/ -> ../site/public (sim, packets, maps, brand)
// node_modules here is a link to ../site/node_modules (npm run link, done automatically by dev/build).
const site = fileURLToPath(new URL('../site', import.meta.url));
export default defineConfig({
  plugins: [react()],
  base: './',
  publicDir: site + '/public',
  resolve: { alias: { '@site': site + '/src' }, dedupe: ['react', 'react-dom', 'aws-amplify'] },
  server: { fs: { allow: ['..'] } },
  build: { chunkSizeWarningLimit: 1500 },
});
