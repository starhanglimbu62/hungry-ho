import react from '@vitejs/plugin-react'
import path from 'path'
import { defineConfig, loadEnv } from 'vite'

// Build output goes to Django's static folder so Django can serve the built SPA
export default defineConfig(({ command, mode }) => {
  // Load environment variables from parent directory (.env in project root)
  const env = loadEnv(mode, path.resolve(__dirname, '..'), '')
  
  return {
    define: {
      // Make OAuth credentials available in frontend
      'window.GOOGLE_CLIENT_ID': JSON.stringify(env.GOOGLE_CLIENT_ID || ''),
      'window.FACEBOOK_APP_ID': JSON.stringify(env.FACEBOOK_APP_ID || '')
    },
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
  }
})

