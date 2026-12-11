import { expect, type Page } from "@playwright/test";

export const ADMIN = { email: "admin@qonaqhub.kz", password: "QonaqAdmin2026!" };
export const USER = { email: "aigerim@qonaqhub.kz", password: "QonaqUser2026!" };
export const STRONG = "Qonaq2026Ui";

export function isoDate(offset: number): string {
  const d = new Date();
  d.setDate(d.getDate() + offset);
  return d.toISOString().slice(0, 10);
}

export async function login(page: Page, who = USER) {
  await page.goto("/login");
  await page.getByTestId("login-email").fill(who.email);
  await page.getByTestId("login-password").fill(who.password);
  await page.getByTestId("login-submit").click();
  await expect(page.getByTestId("logout-btn")).toBeVisible();
}

export async function registerAndVerify(page: Page): Promise<string> {
  const email = `ui.${Date.now()}.${Math.floor(Math.random() * 1e6)}@test.qonaqhub.kz`;
  await page.goto("/register");
  await page.getByTestId("reg-name").fill("UI Test User");
  await page.getByTestId("reg-email").fill(email);
  await page.getByTestId("reg-password").fill(STRONG);
  await page.getByTestId("register-submit").click();
  await page.getByTestId("verify-btn").click();
  await expect(page.getByTestId("verified-msg")).toBeVisible();
  return email;
}

export async function shot(page: Page, name: string) {
  await page.screenshot({ path: `../../screenshots/ui/${name}.png`, fullPage: true });
}
