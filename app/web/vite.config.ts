import { defineConfig } from 'vite';

/** Dev only: `WARTHOTH_SERVER=http://127.0.0.1:PORT npm run dev` proxies the API. */
const server = process.env.WARTHOTH_SERVER;

export default defineConfig({
  base: '/',
  build: { outDir: 'dist', emptyOutDir: true, assetsInlineLimit: 0, modulePreload: { polyfill: false } },
  server: {
    host: '127.0.0.1',
    ...(server ? { proxy: { '/v1': { target: server, changeOrigin: true, headers: { origin: server } } } } : {}),
  },
});
