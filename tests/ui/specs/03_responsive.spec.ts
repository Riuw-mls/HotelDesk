import { expect, test } from "@playwright/test";
import { ADMIN, login, shot } from "./helpers";

test("WEB-07 catalog adapts to mobile/tablet without horizontal scroll @responsive", async ({ page }, info) => {
  await page.goto("/hotels");
  await expect(page.getByTestId("hotel-card").first()).toBeVisible();
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  expect(overflow).toBeLessThanOrEqual(1);
  await shot(page, `catalog_${info.project.name}`);
});

// BUG-005 regression: the signed-in admin header (5 links + language + logout) overflowed at 721–1000 px and at 375 px.
for (const width of [375, 768, 1024]) {
  test(`WEB-23 signed-in admin header fits at ${width}px (BUG-005)`, async ({ page }, info) => {
    test.skip(info.project.name !== "chromium", "viewport is set explicitly; one engine is enough");
    await page.setViewportSize({ width, height: 900 });
    await login(page, ADMIN);
    for (const path of ["/", "/hotels", "/account", "/admin"]) {
      await page.goto(path);
      await page.waitForLoadState("networkidle");
      const [client, scroll] = await page.evaluate(() => [document.documentElement.clientWidth, document.documentElement.scrollWidth]);
      expect(scroll, `${path} at ${width}px`).toBeLessThanOrEqual(client);
    }
    await shot(page, `bug005_admin_header_${width}`);
  });
}
