import { test as baseTest, expect } from '@playwright/test';
import fs from 'fs';
import path from 'path';

type CustomFixtures = {
  autoCoverage: void;
};

const outputDir = path.join(process.cwd(), 'build', 'test-results', '.v8_coverage');

export const test = baseTest.extend<CustomFixtures>({
  autoCoverage: [
    async ({ page }, use) => {
      try {
        await page.coverage.startJSCoverage({ resetOnNavigation: false });
      } catch {
        // Ignore if page context does not support JSCoverage
      }

      await use();

      try {
        const coverage = await page.coverage.stopJSCoverage();
        if (coverage && coverage.length > 0) {
          if (!fs.existsSync(outputDir)) {
            fs.mkdirSync(outputDir, { recursive: true });
          }
          const file = path.join(outputDir, `v8_cov_${process.pid}_${Date.now()}_${Math.random().toString(36).substring(2, 7)}.json`);
          fs.writeFileSync(file, JSON.stringify(coverage));
        }
      } catch {
        // Ignore if browser context closed before stopping coverage
      }
    },
    { scope: 'test', auto: true },
  ],
});

export { expect };
