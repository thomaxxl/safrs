import { defineConfig } from '@playwright/test'

if (!process.env.TEST_DB) throw new Error("Run ./verify.sh from the starter directory")
const baseURL = 'http://127.0.0.1:15174'
export default defineConfig({
  testDir: './tests',
  use: { baseURL },
  webServer: {
    command: 'cd .. && ./run.sh',
    url: baseURL,
    env: { UI_PORT: '15174', API_PORT: '15657', STARTER_DB: process.env.TEST_DB! },
    reuseExistingServer: false,
    timeout: 60000,
  },
})
