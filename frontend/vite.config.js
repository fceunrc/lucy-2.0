// By Carlos Dagorret (c) - 2026
import { defineConfig } from 'vite';
import vue from '@vitejs/plugin-vue';

export default defineConfig({
  base: '/static/',
  plugins: [vue()],
  build: {
    manifest: true,
    outDir: '../apps/dashboard/static/dashboard',
  },
  server: {
    host: 'localhost',
    port: 5173,
    proxy: {
      '/dashboard/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      },
    },
  },
});
