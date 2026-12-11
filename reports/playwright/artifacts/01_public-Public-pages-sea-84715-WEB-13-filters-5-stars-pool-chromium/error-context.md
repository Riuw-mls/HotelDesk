# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 01_public.spec.ts >> Public pages, search, filters, sorting >> WEB-13 filters: 5 stars + pool
- Location: specs/01_public.spec.ts:41:3

# Error details

```
Error: locator.check: Clicking the checkbox did not change its state
Call log:
  - waiting for getByTestId('filter-pool')
    - locator resolved to <input type="checkbox" data-testid="filter-pool"/>
  - attempting click action
    - waiting for element to be visible, enabled and stable
    - element is visible, enabled and stable
    - scrolling into view if needed
    - done scrolling
    - performing click action
    - click action done
    - waiting for scheduled navigations to finish
    - navigations have finished

```

# Page snapshot

```yaml
- generic [ref=e3]:
  - banner [ref=e4]:
    - generic [ref=e5]:
      - link "QonaqHub" [ref=e6] [cursor=pointer]:
        - /url: /
      - navigation [ref=e12]:
        - link "Қонақүйлер" [ref=e13] [cursor=pointer]:
          - /url: /hotels
        - link "Бағыттар" [ref=e14] [cursor=pointer]:
          - /url: /#destinations
        - link "Ұсыныстар" [ref=e15] [cursor=pointer]:
          - /url: /#offers
      - generic [ref=e16]:
        - combobox "language" [ref=e17]:
          - option "ҚАЗ" [selected]
          - option "РУС"
          - option "ENG"
        - link "Кіру" [ref=e18] [cursor=pointer]:
          - /url: /login
        - link "Тіркелу" [ref=e19] [cursor=pointer]:
          - /url: /register
  - main [ref=e20]:
    - generic [ref=e21]:
      - generic [ref=e22]:
        - generic [ref=e23]:
          - generic [ref=e24]: Қала
          - combobox "Қала" [ref=e25]:
            - option "Кез келген қала" [selected]
            - option "Астана"
            - option "Алматы"
            - option "Шымкент"
            - option "Ақтау"
            - option "Түркістан"
            - option "Қарағанды"
            - option "Көкшетау"
            - option "Бурабай"
        - generic [ref=e26]:
          - generic [ref=e27]: Кіру күні
          - textbox "Кіру күні" [ref=e28]: 2026-12-25
        - generic [ref=e29]:
          - generic [ref=e30]: Шығу күні
          - textbox "Шығу күні" [ref=e31]: 2026-12-27
        - generic [ref=e32]:
          - generic [ref=e33]: Қонақтар
          - spinbutton "Қонақтар" [ref=e34]: "2"
        - button "Іздеу" [ref=e35] [cursor=pointer]
      - generic [ref=e36]:
        - complementary [ref=e37]:
          - generic [ref=e38]:
            - heading "Сүзгілер" [level=3] [ref=e39]
            - button "Тазалау" [ref=e40] [cursor=pointer]
          - generic [ref=e41]:
            - text: Қала
            - combobox "Қала" [ref=e42]:
              - option "Кез келген қала" [selected]
              - option "Астана"
              - option "Алматы"
              - option "Шымкент"
              - option "Ақтау"
              - option "Түркістан"
              - option "Қарағанды"
              - option "Көкшетау"
              - option "Бурабай"
          - generic [ref=e43]:
            - generic [ref=e44]:
              - text: Баға, ₸ мин
              - spinbutton "Баға, ₸ мин" [ref=e45]
            - generic [ref=e46]:
              - text: макс
              - spinbutton "макс" [ref=e47]
          - group "Жұлдыздар" [ref=e48]:
            - generic [ref=e50]:
              - button "2★" [ref=e51] [cursor=pointer]
              - button "3★" [ref=e52] [cursor=pointer]
              - button "4★" [ref=e53] [cursor=pointer]
              - button "5★" [ref=e54] [cursor=pointer]
          - generic [ref=e55]:
            - text: Рейтинг кемінде
            - combobox "Рейтинг кемінде" [ref=e56]:
              - option "Кез келген" [selected]
              - option "7+"
              - option "8+"
              - option "8.5+"
              - option "9+"
          - generic [ref=e57]:
            - text: Нөмір түрі
            - combobox "Нөмір түрі" [ref=e58]:
              - option "Кез келген" [selected]
              - option "Стандарт"
              - option "Делюкс"
              - option "Отбасылық"
              - option "Люкс"
          - generic [ref=e59]:
            - checkbox "Таңғы ас кіреді" [ref=e60]
            - text: Таңғы ас кіреді
          - generic [ref=e61]:
            - checkbox "Wi-Fi" [ref=e62]
            - text: Wi-Fi
          - generic [ref=e63]:
            - checkbox "Тұрақ" [ref=e64]
            - text: Тұрақ
          - generic [ref=e65]:
            - checkbox "Бассейн" [checked] [active] [ref=e66]
            - text: Бассейн
          - generic [ref=e67]:
            - checkbox "Тек бос нөмірлер" [ref=e68]
            - text: Тек бос нөмірлер
        - generic [ref=e69]:
          - generic [ref=e70]:
            - paragraph [ref=e71]: "Табылды: 6"
            - generic [ref=e72]:
              - text: Сұрыптау
              - combobox "Сұрыптау" [ref=e73]:
                - option "Танымалдығы" [selected]
                - option "Арзаннан қымбатқа"
                - option "Қымбаттан арзанға"
                - option "Рейтинг"
          - generic [ref=e74]:
            - article [ref=e75]:
              - link "Alatau Peaks Hotel" [ref=e76] [cursor=pointer]:
                - /url: /hotels/5
                - img "Alatau Peaks Hotel" [ref=e77]
                - generic [ref=e116]: ☕ Таңғы ас кіреді
              - generic [ref=e117]:
                - generic [ref=e118]:
                  - generic "5 stars" [ref=e119]: ★★★★★
                  - generic [ref=e120]: "7.8"
                - heading [level=3] [ref=e121]:
                  - link "Alatau Peaks Hotel" [ref=e122] [cursor=pointer]:
                    - /url: /hotels/5
                - paragraph [ref=e123]: Алматы · 9 пікір
                - generic [ref=e124]:
                  - generic [ref=e125]: Wi-Fi
                  - generic [ref=e126]: Тұрақ
                  - generic [ref=e127]: Бассейн
                  - generic [ref=e128]: SPA
                - generic [ref=e130]:
                  - generic [ref=e131]: бастап
                  - strong [ref=e132]: 68 000 ₸
                  - generic [ref=e133]: / түн
            - article [ref=e134]:
              - link "Burabay Pine Resort" [ref=e135] [cursor=pointer]:
                - /url: /hotels/29
                - img "Burabay Pine Resort" [ref=e136]
                - generic [ref=e182]: ☕ Таңғы ас кіреді
              - generic [ref=e183]:
                - generic [ref=e184]:
                  - generic "5 stars" [ref=e185]: ★★★★★
                  - generic [ref=e186]: "9.0"
                - heading [level=3] [ref=e187]:
                  - link "Burabay Pine Resort" [ref=e188] [cursor=pointer]:
                    - /url: /hotels/29
                - paragraph [ref=e189]: Бурабай · 3 пікір
                - generic [ref=e190]:
                  - generic [ref=e191]: Wi-Fi
                  - generic [ref=e192]: Тұрақ
                  - generic [ref=e193]: Бассейн
                  - generic [ref=e194]: SPA
                - generic [ref=e196]:
                  - generic [ref=e197]: бастап
                  - strong [ref=e198]: 72 000 ₸
                  - generic [ref=e199]: / түн
            - article [ref=e200]:
              - link "Caspian Pearl Resort" [ref=e201] [cursor=pointer]:
                - /url: /hotels/13
                - img "Caspian Pearl Resort" [ref=e202]
                - generic [ref=e246]: ☕ Таңғы ас кіреді
              - generic [ref=e247]:
                - generic [ref=e248]:
                  - generic "5 stars" [ref=e249]: ★★★★★
                  - generic [ref=e250]: "8.6"
                - heading [level=3] [ref=e251]:
                  - link "Caspian Pearl Resort" [ref=e252] [cursor=pointer]:
                    - /url: /hotels/13
                - paragraph [ref=e253]: Ақтау · 5 пікір
                - generic [ref=e254]:
                  - generic [ref=e255]: Wi-Fi
                  - generic [ref=e256]: Тұрақ
                  - generic [ref=e257]: Бассейн
                  - generic [ref=e258]: SPA
                - generic [ref=e260]:
                  - generic [ref=e261]: бастап
                  - strong [ref=e262]: 64 000 ₸
                  - generic [ref=e263]: / түн
            - article [ref=e264]:
              - link "Yasawi Heritage Hotel" [ref=e265] [cursor=pointer]:
                - /url: /hotels/17
                - img "Yasawi Heritage Hotel" [ref=e266]
                - generic [ref=e318]: ☕ Таңғы ас кіреді
              - generic [ref=e319]:
                - generic [ref=e320]:
                  - generic "5 stars" [ref=e321]: ★★★★★
                  - generic [ref=e322]: "7.6"
                - heading [level=3] [ref=e323]:
                  - link "Yasawi Heritage Hotel" [ref=e324] [cursor=pointer]:
                    - /url: /hotels/17
                - paragraph [ref=e325]: Түркістан · 5 пікір
                - generic [ref=e326]:
                  - generic [ref=e327]: Wi-Fi
                  - generic [ref=e328]: Тұрақ
                  - generic [ref=e329]: Бассейн
                  - generic [ref=e330]: Мейрамхана
                - generic [ref=e332]:
                  - generic [ref=e333]: бастап
                  - strong [ref=e334]: 55 000 ₸
                  - generic [ref=e335]: / түн
            - article [ref=e336]:
              - link "Shymkent Silk Palace" [ref=e337] [cursor=pointer]:
                - /url: /hotels/9
                - img "Shymkent Silk Palace" [ref=e338]
                - generic [ref=e388]: ☕ Таңғы ас кіреді
              - generic [ref=e389]:
                - generic [ref=e390]:
                  - generic "5 stars" [ref=e391]: ★★★★★
                  - generic [ref=e392]: "8.3"
                - heading [level=3] [ref=e393]:
                  - link "Shymkent Silk Palace" [ref=e394] [cursor=pointer]:
                    - /url: /hotels/9
                - paragraph [ref=e395]: Шымкент · 6 пікір
                - generic [ref=e396]:
                  - generic [ref=e397]: Wi-Fi
                  - generic [ref=e398]: Тұрақ
                  - generic [ref=e399]: Бассейн
                  - generic [ref=e400]: Мейрамхана
                - generic [ref=e402]:
                  - generic [ref=e403]: бастап
                  - strong [ref=e404]: 52 000 ₸
                  - generic [ref=e405]: / түн
            - article [ref=e406]:
              - link "Esil Crown Residence" [ref=e407] [cursor=pointer]:
                - /url: /hotels/1
                - img "Esil Crown Residence" [ref=e408]
                - generic [ref=e469]: ☕ Таңғы ас кіреді
              - generic [ref=e470]:
                - generic [ref=e471]:
                  - generic "5 stars" [ref=e472]: ★★★★★
                  - generic [ref=e473]: "8.1"
                - heading [level=3] [ref=e474]:
                  - link "Esil Crown Residence" [ref=e475] [cursor=pointer]:
                    - /url: /hotels/1
                - paragraph [ref=e476]: Астана · 7 пікір
                - generic [ref=e477]:
                  - generic [ref=e478]: Wi-Fi
                  - generic [ref=e479]: Тұрақ
                  - generic [ref=e480]: Бассейн
                  - generic [ref=e481]: SPA
                - generic [ref=e483]:
                  - generic [ref=e484]: бастап
                  - strong [ref=e485]: 62 000 ₸
                  - generic [ref=e486]: / түн
  - contentinfo [ref=e487]:
    - generic [ref=e488]:
      - generic [ref=e489]:
        - generic [ref=e490]: QonaqHub
        - paragraph [ref=e492]: Барлық қонақүйлер, бағалар және рейтингтер — оқу жобасының демо-деректері.
      - generic [ref=e493]: © 2026 QonaqHub · Мелс Фариза, АЖ-43Астана · Алматы · Шымкент · Ақтау · Түркістан · Қарағанды · Көкшетау · Бурабай
```

# Test source

```ts
  1   | import { expect, test } from "@playwright/test";
  2   | import { isoDate, shot } from "./helpers";
  3   | 
  4   | test.describe("Public pages, search, filters, sorting", () => {
  5   |   test("WEB-01 home page loads with destinations, featured hotels and offers @responsive", async ({ page }, info) => {
  6   |     await page.goto("/");
  7   |     await expect(page.getByTestId("hero-title")).toBeVisible();
  8   |     await expect(page.getByTestId("destination")).toHaveCount(8);
  9   |     await expect(page.getByTestId("hotel-card").first()).toBeVisible();
  10  |     await expect(page.getByTestId("offer").first()).toBeVisible();
  11  |     await shot(page, `home_${info.project.name}`);
  12  |   });
  13  | 
  14  |   test("WEB-05 search by city and dates shows matching hotels", async ({ page }) => {
  15  |     await page.goto("/");
  16  |     await page.getByTestId("search-city").selectOption("almaty");
  17  |     await page.getByTestId("search-checkin").fill(isoDate(200));
  18  |     await page.getByTestId("search-checkout").fill(isoDate(203));
  19  |     await page.getByTestId("search-submit").click();
  20  |     await expect(page).toHaveURL(/city=almaty/);
  21  |     await expect(page.getByTestId("hotel-card")).toHaveCount(4);
  22  |     await shot(page, "search_almaty");
  23  |   });
  24  | 
  25  |   test("WEB-11 search form validates check-out before check-in", async ({ page }) => {
  26  |     await page.goto("/");
  27  |     await page.getByTestId("search-checkin").fill(isoDate(20));
  28  |     await page.getByTestId("search-checkout").fill(isoDate(18));
  29  |     await page.getByTestId("search-submit").click();
  30  |     await expect(page.getByTestId("search-error")).toBeVisible();
  31  |   });
  32  | 
  33  |   test("WEB-12 BVA: 31 nights is rejected by the search form", async ({ page }) => {
  34  |     await page.goto("/");
  35  |     await page.getByTestId("search-checkin").fill(isoDate(20));
  36  |     await page.getByTestId("search-checkout").fill(isoDate(51));
  37  |     await page.getByTestId("search-submit").click();
  38  |     await expect(page.getByTestId("search-error")).toContainText("30");
  39  |   });
  40  | 
  41  |   test("WEB-13 filters: 5 stars + pool", async ({ page }) => {
  42  |     await page.goto("/hotels");
  43  |     await page.getByTestId("filter-stars-5").click();
> 44  |     await page.getByTestId("filter-pool").check();
      |                                           ^ Error: locator.check: Clicking the checkbox did not change its state
  45  |     await expect(page).toHaveURL(/stars=5/);
  46  |     const count = await page.getByTestId("hotel-card").count();
  47  |     expect(count).toBeGreaterThan(0);
  48  |     for (const stars of await page.locator(".stars").allTextContents()) expect(stars.startsWith("★★★★★")).toBeTruthy();
  49  |     await shot(page, "filters_5stars_pool");
  50  |   });
  51  | 
  52  |   test("WEB-14 sort by price ascending", async ({ page }) => {
  53  |     await page.goto("/hotels?page_size=50");
  54  |     await page.getByTestId("sort-select").selectOption("price_asc");
  55  |     await expect(page).toHaveURL(/sort=price_asc/);
  56  |     await page.waitForTimeout(400);
  57  |     const prices = (await page.getByTestId("hotel-price").evaluateAll((els) => els.map((e) => Number(e.getAttribute("data-price")))));
  58  |     expect(prices).toEqual([...prices].sort((a, b) => a - b));
  59  |   });
  60  | 
  61  |   test("WEB-06 no results shows a friendly message", async ({ page }) => {
  62  |     await page.goto("/hotels?min_price=9000000");
  63  |     await expect(page.getByTestId("no-results")).toBeVisible();
  64  |   });
  65  | 
  66  |   test("WEB-15 hotel page shows rooms, rules, reviews and availability", async ({ page }) => {
  67  |     await page.goto(`/hotels/1?check_in=${isoDate(250)}&check_out=${isoDate(252)}&guests=2`);
  68  |     await expect(page.getByTestId("hotel-title")).toBeVisible();
  69  |     await expect(page.getByTestId("room-row").first()).toBeVisible();
  70  |     await expect(page.getByTestId("house-rules")).toContainText("Check-in");
  71  |     await shot(page, "hotel_page");
  72  |   });
  73  | 
  74  |   test("WEB-16 language switch kk → ru → en", async ({ page }) => {
  75  |     await page.goto("/");
  76  |     await page.getByTestId("lang-select").selectOption("ru");
  77  |     await expect(page.getByTestId("nav-hotels")).toHaveText("Отели");
  78  |     await page.getByTestId("lang-select").selectOption("en");
  79  |     await expect(page.getByTestId("nav-hotels")).toHaveText("Hotels");
  80  |   });
  81  | 
  82  |   test("WEB-17 unknown route shows 404 page", async ({ page }) => {
  83  |     await page.goto("/does-not-exist");
  84  |     await expect(page.getByTestId("not-found")).toBeVisible();
  85  |   });
  86  | 
  87  |   test("WEB-10 network error is handled gracefully", async ({ page }) => {
  88  |     await page.route("**/api/hotels?**", (route) => route.abort());
  89  |     await page.goto("/hotels");
  90  |     await expect(page.getByTestId("catalog-error")).toBeVisible();
  91  |     await shot(page, "network_error");
  92  |   });
  93  | 
  94  |   test("WEB-08 keyboard navigation reaches the search button", async ({ page }) => {
  95  |     await page.goto("/");
  96  |     for (let i = 0; i < 25; i++) {
  97  |       await page.keyboard.press("Tab");
  98  |       if (await page.getByTestId("search-submit").evaluate((el) => el === document.activeElement)) return;
  99  |     }
  100 |     throw new Error("Search button not reachable by keyboard");
  101 |   });
  102 | });
  103 | 
```