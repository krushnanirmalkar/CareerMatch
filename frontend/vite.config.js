import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// The Flask API (api.py) runs on 5000; /api is proxied so the browser only
// ever talks to this origin.
export default defineConfig({
  plugins: [react()],
  server: {
    host: '127.0.0.1',
    port: 5173,
    strictPort: true,
    proxy: {
      '/api': {
        target: 'http://127.0.0.1:5000',
        changeOrigin: true
      }
    }
  }
})
