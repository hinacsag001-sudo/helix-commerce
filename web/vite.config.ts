import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  base: '/shop/',
  build: {
    outDir: '../src/helixcommerce/api/static',
    emptyOutDir: true,
  },
  server: {
    proxy: {
      '/store': 'http://127.0.0.1:8000',
    },
  },
})
