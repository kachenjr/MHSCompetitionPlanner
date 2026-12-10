import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
// base './' so the built site works from any path (Amplify root, a sub-folder, or opened from disk for a rehearsal)
export default defineConfig({ plugins: [react()], base: './', build: { chunkSizeWarningLimit: 1500 } });
