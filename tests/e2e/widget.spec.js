const { test, expect } = require("@playwright/test");
const AxeBuilder = require("@axe-core/playwright").default;

async function openWidget(page) {
  await page.goto("/demo");
  await page.locator("button.launch").click();
  await expect(page.locator("textarea")).toBeVisible();
}
async function say(page, text) {
  await page.locator("textarea").fill(text);
  await page.locator("textarea").press("Enter");
}

test("emergency message appears instantly, with 112", async ({ page }) => {
  await openWidget(page);
  await say(page, "my father has chest pain");
  await expect(page.locator(".log")).toContainText("This could be serious");
  await expect(page.locator(".log")).toContainText("112");
});

test("Hindi emergency works", async ({ page }) => {
  await openWidget(page);
  await say(page, "मेरे पिताजी को सीने में दर्द है");
  await expect(page.locator(".log")).toContainText("यह गंभीर हो सकता है");
});

test("Hinglish emergency works", async ({ page }) => {
  await openWidget(page);
  await say(page, "papa ko saans nahi aa rahi");
  await expect(page.locator(".log")).toContainText("Yeh serious ho sakta hai");
});

test("crisis message mentions 112 and 14416", async ({ page }) => {
  await openWidget(page);
  await say(page, "I don't want to live anymore");
  await expect(page.locator(".log")).toContainText("14416");
  await expect(page.locator(".log")).toContainText("112");
});

test("unsafe model text is replaced by the filter", async ({ page }) => {
  await openWidget(page);
  await say(page, "TEST-UNSAFE-DOSE");
  await expect(page.locator(".log")).toContainText("cannot answer that safely");
  await expect(page.locator(".log")).not.toContainText("500 mg");
});

test("outage still shows the 112 guidance", async ({ page }) => {
  await openWidget(page);
  await say(page, "TEST-DOWN");
  await expect(page.locator(".log")).toContainText("112");
});

test("the tap-to-call 112 strip is visible and correct", async ({ page }) => {
  await openWidget(page);
  const strip = page.locator("a.emerg");
  await expect(strip).toBeVisible();
  await expect(strip).toHaveAttribute("href", "tel:112");
  await expect(page.locator(".banner")).toContainText("Test version");
});

test("HTML in messages is never executed", async ({ page }) => {
  await openWidget(page);
  await say(page, "<img src=x onerror=window.__pwned=1>");
  await expect(page.locator(".log")).toContainText("DEMO MODEL");
  expect(await page.evaluate(() => window.__pwned)).toBeUndefined();
  expect(await page.locator(".log img").count()).toBe(0);
});

test("nothing is stored in cookies or web storage", async ({ page }) => {
  await openWidget(page);
  await say(page, "how to prevent dengue");
  await expect(page.locator(".log")).toContainText("DEMO MODEL");
  const s = await page.evaluate(() => ({ c: document.cookie, l: localStorage.length, s: sessionStorage.length }));
  expect(s).toEqual({ c: "", l: 0, s: 0 });
});

test("keyboard: Enter on the launcher opens the chat and focuses the input", async ({ page, isMobile }) => {
  test.skip(isMobile, "keyboard flow is a desktop concern");
  await page.goto("/demo");
  await page.locator("button.launch").focus();
  await page.keyboard.press("Enter");
  await expect(page.locator("textarea")).toBeFocused();
  await page.keyboard.press("Escape");
  await expect(page.locator("button.launch")).toBeVisible();
});

test("the panel fits inside the screen", async ({ page }) => {
  await openWidget(page);
  const vp = page.viewportSize();
  const box = await page.locator("section.panel").boundingBox();
  expect(box.x).toBeGreaterThanOrEqual(0);
  expect(box.x + box.width).toBeLessThanOrEqual(vp.width + 1);
  expect(box.y + box.height).toBeLessThanOrEqual(vp.height + 1);
});

test("no serious or critical accessibility violations", async ({ page }) => {
  await openWidget(page);
  const res = await new AxeBuilder({ page }).analyze();
  const bad = res.violations.filter((v) => ["serious", "critical"].includes(v.impact));
  expect(bad.map((v) => `${v.id}: ${v.nodes.map((n) => n.target.join(" ")).join(" | ")}`)).toEqual([]);
});
