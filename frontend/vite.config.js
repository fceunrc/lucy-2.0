import { defineConfig } from 'vite';
import vue from '@vitejs/plugin-vue';

export default defineConfig({
  plugins: [vue()],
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
