import { expect, test } from "@playwright/test";
import { shot } from "./helpers";

test("WEB-07 catalog adapts to mobile/tablet without horizontal scroll @responsive", async ({ page }, info) => {
  await page.goto("/hotels");
  await expect(page.getByTestId("hotel-card").first()).toBeVisible();
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  expect(overflow).toBeLessThanOrEqual(1);
  await shot(page, `catalog_${info.project.name}`);
});
