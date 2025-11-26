import react from '@vitejs/plugin-react'
import path from 'path'
import { defineConfig } from 'vite'

// Build output goes to Django's static folder so Django can serve the built SPA
export default defineConfig({
  plugins: [react()],
  root: path.resolve(__dirname, 'src'),
  base: '/static/frontend/',
  build: {
    outDir: path.resolve(__dirname, '../static/frontend'),
    emptyOutDir: true,
    rollupOptions: {
      input: path.resolve(__dirname, 'src', 'index.html')
    }
  }
})
