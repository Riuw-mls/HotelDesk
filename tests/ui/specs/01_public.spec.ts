import { expect, test } from "@playwright/test";
import { isoDate, shot } from "./helpers";

test.describe("Public pages, search, filters, sorting", () => {
  test("WEB-01 home page loads with destinations, featured hotels and offers @responsive", async ({ page }, info) => {
    await page.goto("/");
    await expect(page.getByTestId("hero-title")).toBeVisible();
    await expect(page.getByTestId("destination")).toHaveCount(8);
    await expect(page.getByTestId("hotel-card").first()).toBeVisible();
    await expect(page.getByTestId("offer").first()).toBeVisible();
    await shot(page, `home_${info.project.name}`);
  });

  test("WEB-05 search by city and dates shows matching hotels", async ({ page }) => {
    await page.goto("/");
    await page.getByTestId("search-city").selectOption("almaty");
    await page.getByTestId("search-checkin").fill(isoDate(200));
    await page.getByTestId("search-checkout").fill(isoDate(203));
    await page.getByTestId("search-submit").click();
    await expect(page).toHaveURL(/city=almaty/);
    await expect(page.getByTestId("hotel-card")).toHaveCount(4);
    await shot(page, "search_almaty");
  });

  test("WEB-11 search form validates check-out before check-in", async ({ page }) => {
    await page.goto("/");
    await page.getByTestId("search-checkin").fill(isoDate(20));
    await page.getByTestId("search-checkout").fill(isoDate(18));
    await page.getByTestId("search-submit").click();
    await expect(page.getByTestId("search-error")).toBeVisible();
  });

  test("WEB-12 BVA: 31 nights is rejected by the search form", async ({ page }) => {
    await page.goto("/");
    await page.getByTestId("search-checkin").fill(isoDate(20));
    await page.getByTestId("search-checkout").fill(isoDate(51));
    await page.getByTestId("search-submit").click();
    await expect(page.getByTestId("search-error")).toContainText("30");
  });

  test("WEB-13 filters: 5 stars + pool", async ({ page }) => {
    await page.goto("/hotels");
    await page.getByTestId("filter-stars-5").click();
    // TS-002: the checkbox is controlled by the URL, React Router 7 updates it in a transition, so
    // locator.check() (which verifies the state synchronously) failed although the final state was correct.
    await page.getByTestId("filter-pool").click();
    await expect(page.getByTestId("filter-pool")).toBeChecked();
    await expect(page).toHaveURL(/stars=5.*pool=true|pool=true.*stars=5/);
    const count = await page.getByTestId("hotel-card").count();
    expect(count).toBeGreaterThan(0);
    for (const stars of await page.locator(".stars").allTextContents()) expect(stars.startsWith("★★★★★")).toBeTruthy();
    await shot(page, "filters_5stars_pool");
  });

  test("WEB-14 sort by price ascending", async ({ page }) => {
    await page.goto("/hotels?page_size=50");
    await page.getByTestId("sort-select").selectOption("price_asc");
    await expect(page).toHaveURL(/sort=price_asc/);
    // poll until the DOM is sorted (no fixed sleep); BUG-007 made this fail even after 10 s
    const readPrices = () =>
      page.getByTestId("hotel-price").evaluateAll((els) => els.map((e) => Number(e.getAttribute("data-price"))));
    await expect
      .poll(async () => {
        const prices = await readPrices();
        return prices.length > 1 && prices.every((p, i) => i === 0 || prices[i - 1] <= p);
      }, { timeout: 10_000 })
      .toBe(true);
  });

  test("WEB-24 slower outdated response does not overwrite the sorted list (BUG-007)", async ({ page }) => {
    // Delay every unsorted /api/hotels response so it arrives AFTER the price_asc one (worst-case network order)
    await page.route(/\/api\/hotels\?(?!.*sort=)/, async (route) => {
      const response = await route.fetch();
      await new Promise((r) => setTimeout(r, 1500));
      await route.fulfill({ response }).catch(() => undefined); // aborted by the page after the fix
    });
    await page.goto("/hotels?page_size=50");
    await page.getByTestId("sort-select").selectOption("price_asc");
    await expect(page).toHaveURL(/sort=price_asc/);
    await page.waitForTimeout(2500); // let the delayed stale response arrive
    const prices = await page.getByTestId("hotel-price").evaluateAll((els) => els.map((e) => Number(e.getAttribute("data-price"))));
    expect(prices.length).toBeGreaterThan(1);
    expect(prices).toEqual([...prices].sort((a, b) => a - b));
  });

  test("WEB-06 no results shows a friendly message", async ({ page }) => {
    await page.goto("/hotels?min_price=9000000");
    await expect(page.getByTestId("no-results")).toBeVisible();
  });

  test("WEB-15 hotel page shows rooms, rules, reviews and availability", async ({ page }) => {
    await page.goto(`/hotels/1?check_in=${isoDate(250)}&check_out=${isoDate(252)}&guests=2`);
    await expect(page.getByTestId("hotel-title")).toBeVisible();
    await expect(page.getByTestId("room-row").first()).toBeVisible();
    await expect(page.getByTestId("house-rules")).toContainText("Check-in");
    await shot(page, "hotel_page");
  });

  test("WEB-16 language switch kk → ru → en", async ({ page }) => {
    await page.goto("/");
    await page.getByTestId("lang-select").selectOption("ru");
    await expect(page.getByTestId("nav-hotels")).toHaveText("Отели");
    await page.getByTestId("lang-select").selectOption("en");
    await expect(page.getByTestId("nav-hotels")).toHaveText("Hotels");
  });

  test("WEB-17 unknown route shows 404 page", async ({ page }) => {
    await page.goto("/does-not-exist");
    await expect(page.getByTestId("not-found")).toBeVisible();
  });

  test("WEB-10 network error is handled gracefully", async ({ page }) => {
    await page.route("**/api/hotels?**", (route) => route.abort());
    await page.goto("/hotels");
    await expect(page.getByTestId("catalog-error")).toBeVisible();
    await shot(page, "network_error");
  });

  test("WEB-08 keyboard navigation reaches the search button", async ({ page, browserName }) => {
    await page.goto("/");
    // TS-004: Safari/WebKit on macOS moves focus only between form fields on Tab by default;
    // links and buttons are reached with Option+Tab (system setting "Keyboard navigation").
    const key = browserName === "webkit" && process.platform === "darwin" ? "Alt+Tab" : "Tab";
    for (let i = 0; i < 25; i++) {
      await page.keyboard.press(key);
      if (await page.getByTestId("search-submit").evaluate((el) => el === document.activeElement)) return;
    }
    throw new Error("Search button not reachable by keyboard");
  });
});
