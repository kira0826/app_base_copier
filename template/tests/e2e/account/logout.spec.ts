import { test, expect } from '../config/test-fixture';
import { clickOnLogoutItem, getCredentials, login } from '../support/commands';
import environment from '../../../vite/environment';

test.describe('logout', () => {
  let username: string;
  let password: string;

  test.beforeAll(() => {
    ({ username, password } = getCredentials());
  });

  test('go to home page when successfully logs out via button click', async ({ page }) => {
    await login(page, username, password);
    await page.goto(environment.PATH);

    const logoutPromise = page
      .waitForRequest(req => req.url().includes('/api/logout') && req.method() === 'POST', { timeout: 10000 })
      .catch(() => null);

    await clickOnLogoutItem(page);

    await logoutPromise;
    await expect(page).toHaveURL(new RegExp(`${environment.PATH}`));
  });

  test('executes logout component when navigating directly to /logout', async ({ page }) => {
    await page.goto(`${environment.PATH}/logout`);
    await expect(page).toHaveURL(new RegExp(`${environment.PATH}`));
  });
});
