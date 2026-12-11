import { expect, test } from "@playwright/test";
import { ADMIN, isoDate, login, registerAndVerify, shot } from "./helpers";

test.describe("Auth, booking, account, admin", () => {
  test("WEB-02 login with valid data opens the account", async ({ page }) => {
    await login(page);
    await expect(page).toHaveURL(/account/);
    await expect(page.getByTestId("account-name")).toBeVisible();
  });

  test("WEB-03 wrong password is rejected", async ({ page }) => {
    await page.goto("/login");
    await page.getByTestId("login-email").fill("aigerim@qonaqhub.kz");
    await page.getByTestId("login-password").fill("WrongPass123");
    await page.getByTestId("login-submit").click();
    await expect(page.getByTestId("login-error")).toBeVisible();
    await shot(page, "login_error");
  });

  test("WEB-04 empty e-mail triggers validation", async ({ page }) => {
    await page.goto("/login");
    await page.getByTestId("login-submit").click();
    await expect(page.getByTestId("login-error")).toBeVisible();
  });

  test("WEB-18 weak password is rejected on registration", async ({ page }) => {
    await page.goto("/register");
    await page.getByTestId("reg-name").fill("Weak");
    await page.getByTestId("reg-email").fill("weak@test.kz");
    await page.getByTestId("reg-password").fill("123");
    await page.getByTestId("register-submit").click();
    await expect(page.getByTestId("register-error")).toBeVisible();
  });

  test("WEB-09 protected page redirects guests to login", async ({ page }) => {
    await page.goto("/account");
    await expect(page).toHaveURL(/login/);
  });

  test("WEB-19 full booking: register → verify → book → pay → cancel", async ({ page }, info) => {
    await registerAndVerify(page);
    const offset = 280 + Math.floor(Math.random() * 60) + info.project.name.length;
    const hotelId = 1 + ((info.project.name.length * 3 + Math.floor(Math.random() * 30)) % 32);
    await page.goto(`/hotels/${hotelId}?check_in=${isoDate(offset)}&check_out=${isoDate(offset + 3)}&guests=1`);
    await page.locator("[data-testid^=book-room-]:enabled").first().click();
    await expect(page.getByTestId("total-amount")).toBeVisible();
    await page.getByTestId("promo-input").fill("NAURYZ15");
    await page.getByTestId("promo-apply").click();
    await expect(page.getByTestId("price-summary")).toContainText("15%");
    await shot(page, `booking_quote_${info.project.name}`);
    await page.getByTestId("confirm-booking").click();
    await expect(page.getByTestId("payment-box")).toBeVisible();
    await page.getByTestId("pay-success").click();
    await expect(page.getByTestId("booking-success")).toBeVisible();
    await shot(page, `booking_success_${info.project.name}`);
    await page.goto("/account");
    page.once("dialog", (d) => d.accept());
    await page.getByTestId("cancel-btn").first().click();
    await page.getByTestId("tab-history").click();
    await expect(page.locator("[data-status=cancelled]").first()).toBeVisible();
    await shot(page, `account_history_${info.project.name}`);
  });

  test("WEB-20 regular user cannot open admin panel", async ({ page }) => {
    await login(page);
    await page.goto("/admin");
    await expect(page).not.toHaveURL(/admin/);
  });

  test("WEB-21 admin dashboard shows KPIs, charts and audit log", async ({ page }) => {
    await login(page, ADMIN);
    await expect(page).toHaveURL(/admin/);
    await expect(page.getByTestId("kpi-bookings")).not.toHaveText("0");
    await expect(page.locator(".recharts-surface").first()).toBeVisible();
    await shot(page, "admin_dashboard");
    await page.getByTestId("admin-tab-bookings").click();
    await expect(page.getByTestId("admin-booking-row").first()).toBeVisible();
    await page.getByTestId("admin-tab-audit").click();
    await expect(page.getByTestId("audit-table")).toBeVisible();
    await shot(page, "admin_audit");
  });
});
