import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'
import { fileURLToPath } from 'node:url'

const backend = 'http://127.0.0.1:' + (process.env.API_PORT || '5656')
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: { 'fs/promises': fileURLToPath(new URL('./src/no-files.ts', import.meta.url)) },
  },
  server: { fs: { allow: ['.', '../tmp/safrs-jsonapi-client/dist'] }, proxy: { '/api': backend, '/ui': backend, '/jsonapi.json': backend } },
})
