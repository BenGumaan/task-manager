import { defineConfig, devices } from '@playwright/test'

const isCI = Boolean(process.env.CI)

// End-to-end tests: a real browser uses the whole app (nginx, FastAPI and PostgreSQL).
// Start the app first, with its own empty database: npm run e2e:up
export default defineConfig({
  testDir: './e2e',
  fullyParallel: true,
  forbidOnly: isCI, // a forgotten test.only would silently skip the other tests
  retries: isCI ? 1 : 0, // the report shows a test that needed a second try as "flaky"
  reporter: isCI ? [['github'], ['list'], ['html', { open: 'never' }]] : 'list',
  use: {
    baseURL: process.env.E2E_BASE_URL ?? 'http://localhost:8090',
    // A recording of every step, only for failed tests. Open it with: npx playwright show-trace
    trace: 'retain-on-failure',
  },
  projects: [{ name: 'chromium', use: { ...devices['Desktop Chrome'] } }],
})
