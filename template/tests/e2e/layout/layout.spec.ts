import { test, expect } from '../config/test-fixture';
import { getCredentials, hoverSideMenu, login } from '../support/commands';
import environment from '../../../vite/environment';

test.describe('Layout and Navigation', () => {
  let username: string;
  let password: string;

  test.beforeAll(() => {
    ({ username, password } = getCredentials());
  });

  test.beforeEach(async ({ page }) => {
    await login(page, username, password);
  });

  test('should display 404 page for unknown routes', async ({ page }) => {
    await page.goto(`${environment.PATH}/non-existent-path-12345`);
    const notFoundImg = page.locator('img[alt="Page not found"]').first();
    await expect(notFoundImg).toBeVisible();
  });

  test('should allow interacting with side menu and layout items', async ({ page }) => {
    await page.goto(environment.PATH);
    const sideMenu = page.locator('.side-menu, [data-cy="sideMenu"]').first();
    await expect(sideMenu).toBeVisible();
    await hoverSideMenu(page);
    const headerLogo = page.locator(`a[href*="${environment.PATH}"], [data-cy="navbar"]`).first();
    await expect(headerLogo).toBeVisible();
  });
});
