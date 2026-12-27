import react from '@vitejs/plugin-react'
import { defineConfig } from 'vitest/config'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      // The browser calls /api on the Vite server, and Vite passes it on to FastAPI.
      '/api': 'http://127.0.0.1:8000',
    },
  },
  test: {
    include: ['src/**/*.test.{ts,tsx}'], // the tests in e2e/ are for Playwright
    environment: 'jsdom', // a simulated browser, so tests can render components
    setupFiles: './src/test/setup.ts',
    restoreMocks: true,
    unstubGlobals: true,
    unstubEnvs: true,
  },
})
