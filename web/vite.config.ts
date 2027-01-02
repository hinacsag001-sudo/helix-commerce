import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
  base: '/shop/',
  build: {
    outDir: '../src/helixcommerce/api/static',
    emptyOutDir: true,
  },
  server: {
    proxy: {
      '/auth': 'http://127.0.0.1:8000',
      '/admin': 'http://127.0.0.1:8000',
      '/businesses': 'http://127.0.0.1:8000',
      '/products': 'http://127.0.0.1:8000',
      '/knowledge-base': 'http://127.0.0.1:8000',
      '/orders': 'http://127.0.0.1:8000',
      '/agents': 'http://127.0.0.1:8000',
      '/sales': 'http://127.0.0.1:8000',
      '/service': 'http://127.0.0.1:8000',
      '/store': 'http://127.0.0.1:8000',
    },
  },
})
