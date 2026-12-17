import { defineConfig, devices } from '@playwright/test';
import environment from './vite/environment';

export default defineConfig({
  testDir: './tests/e2e',
  timeout: 45000,
  expect: {
    timeout: 15000,
  },
  fullyParallel: false,
  workers: 1,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  reporter: [['html', { outputFolder: 'build/playwright-report', open: 'never' }], ['list']],
  outputDir: 'build/test-results/playwright-output',
  use: {
    baseURL: `http://localhost:${process.env.npm_package_config_backend_port ?? 8080}${environment.PATH}`,
    trace: 'on-first-retry',
  },
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
  ],
  globalTeardown: './tests/e2e/global-teardown.ts',
});
