import { Page } from '@playwright/test';
import environment from '../../../vite/environment';

export const navbarSelector = '[data-cy="navbar"]';
export const sideMenuSelector = '[data-cy="sideMenu"]';
export const adminMenuSelector = '[data-cy="adminMenu"]';
export const accountMenuSelector = '[data-cy="accountMenu"]';
export const registerItemSelector = '[data-cy="register"]';
export const settingsItemSelector = '[data-cy="settings"]';
export const passwordItemSelector = '[data-cy="passwordItem"]';
export const loginItemSelector = '[data-cy="login"]';
export const logoutItemSelector = '[data-cy="logout"]';
export const entityItemSelector = '[data-cy="entity"]';

export const userManagementPageHeadingSelector = '[data-cy="userManagementPageHeading"]';
export const swaggerPageSelector = '[class="swagger-ui"]';
export const metricsPageHeadingSelector = '[data-cy="metricsPageHeading"]';
export const healthPageHeadingSelector = '[data-cy="healthPageHeading"]';
export const logsPageHeadingSelector = '[data-cy="logsPageHeading"]';
export const configurationPageHeadingSelector = '[data-cy="configurationPageHeading"]';

import fs from 'fs';
import path from 'path';

export interface Credentials {
  username: string;
  password: string;
}

export function getCredentials(customUsernameEnv?: string, customPasswordEnv?: string): Credentials {
  const usernameEnv = customUsernameEnv ?? 'E2E_USERNAME';
  const passwordEnv = customPasswordEnv ?? 'E2E_PASSWORD';

  let fileEnv: Record<string, string> = {};
  try {
    const e2eEnvPath = path.join(process.cwd(), 'e2e.env.json');
    const cypressEnvPath = path.join(process.cwd(), 'cypress.env.json');
    if (fs.existsSync(e2eEnvPath)) {
      fileEnv = JSON.parse(fs.readFileSync(e2eEnvPath, 'utf-8'));
    } else if (fs.existsSync(cypressEnvPath)) {
      fileEnv = JSON.parse(fs.readFileSync(cypressEnvPath, 'utf-8'));
    }
  } catch {
    // Ignore error
  }

  const username = process.env[usernameEnv] || fileEnv[usernameEnv] || 'admin';
  const password = process.env[passwordEnv] || fileEnv[passwordEnv] || 'admin';

  return { username, password };
}

export async function login(page: Page, username?: string, password?: string) {
  const creds = getCredentials();
  const user = username ?? creds.username;
  const pass = password ?? creds.password;

  await page.goto(`${environment.PATH}/oauth2/authorization/oidc`);
  await page.waitForLoadState('load');

  const userInput = page
    .locator('input[name="usernameUserInput"], input[name="username"], input[name="usernameTenant"], input#username, input[type="text"]')
    .first();
  const passInput = page.locator('input[name="password"], input#password, input[type="password"]').first();

  if (await userInput.isVisible({ timeout: 5000 }).catch(() => false)) {
    await userInput.fill(user);
    await passInput.fill(pass);
    const submitBtn = page
      .locator('button#kc-login, input#kc-login, button[type="submit"], input[type="submit"], button#login-button, .btn-primary')
      .first();
    await submitBtn.click();
    await page.waitForURL(`**${environment.PATH}**`, { timeout: 15000 }).catch(() => null);
  }
}

export async function hoverSideMenu(page: Page) {
  const sideMenu = page.locator('.side-menu, [data-cy="sideMenu"]').first();
  await sideMenu.waitFor({ state: 'visible', timeout: 10000 });
  const paper = sideMenu.locator('.MuiDrawer-paper').first();
  const target = (await paper.count()) > 0 ? paper : sideMenu;
  await target.hover();
}

export async function clickOnLogoutItem(page: Page) {
  await hoverSideMenu(page);
  const accountMenu = page.locator(accountMenuSelector).first();
  if (await accountMenu.isVisible().catch(() => false)) {
    await accountMenu.click().catch(() => null);
  }
  const logoutBtn = page.locator(logoutItemSelector).first();
  await logoutBtn.waitFor({ state: 'visible', timeout: 10000 });
  await logoutBtn.click();
}

export async function clickOnAdminMenuItem(page: Page, item: string) {
  const targetItem = page.locator(`[data-cy="${item}"]`).first();
  const adminMenu = page.locator(adminMenuSelector).first();

  await hoverSideMenu(page);

  if (await targetItem.isVisible().catch(() => false)) {
    await targetItem.click();
    return;
  }

  if (await adminMenu.isVisible().catch(() => false)) {
    await adminMenu.click();
  }

  await hoverSideMenu(page);

  try {
    await targetItem.waitFor({ state: 'visible', timeout: 5000 });
  } catch {
    await hoverSideMenu(page);
    if (await adminMenu.isVisible().catch(() => false)) {
      await adminMenu.click();
    }
    await hoverSideMenu(page);
    await targetItem.waitFor({ state: 'visible', timeout: 5000 });
  }

  await targetItem.click();
}

export async function getManagementInfo(page: Page) {
  const response = await page.request.get(`${environment.PATH}/management/info`);
  return (await response.json()) as { activeProfiles: string[] };
}
