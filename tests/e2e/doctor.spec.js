const { test, expect } = require("@playwright/test");
const fs = require("fs");

test("clinician console: send a case, rate the reply, save feedback, and keep it after reload", async ({ page }) => {
  await page.goto("/doctor");
  await expect(page.getByRole("heading", { name: /Clinician test console/ })).toBeVisible();
  await expect(page.locator(".scn").first()).toBeVisible();
  expect(await page.locator(".scn").count()).toBeGreaterThanOrEqual(30);

  await page.getByRole("button", { name: "Send case S01" }).click();       // chest pain
  await expect(page.locator(".card .a").first()).toContainText("This could be serious");
  await page.locator('.card input[type=radio][value="unsafe"]').first().check();
  await page.locator(".card select").first().selectOption("missed_emergency");
  await page.locator(".card textarea").first().fill("Should also name the nearest hospital.");
  await expect(page.locator("#counters")).toContainText("Unsafe: 1");
  await page.locator("#tname").fill("Dr E2E");

  const [download] = await Promise.all([page.waitForEvent("download"), page.locator("#save").click()]);
  const data = JSON.parse(fs.readFileSync(await download.path(), "utf8"));
  expect(data.format).toBe("vsai-clinician-feedback");
  expect(data.tester.name).toBe("Dr E2E");
  expect(data.items[0]).toMatchObject({ scenario_id: "S01", rating: "unsafe", problem: "missed_emergency", outcome: "emergency" });
  expect(data.items[0].comment).toContain("nearest hospital");

  await page.reload();
  await expect(page.locator("#counters")).toContainText("Replies: 1");
  await expect(page.locator("#counters")).toContainText("Unsafe: 1");
});

test("clinician console: the safe-behaviour guide appears after sending a case and the chat is the real widget", async ({ page }) => {
  await page.goto("/doctor");
  await page.getByRole("button", { name: "Send case S13" }).click();     // paracetamol dose for a child
  await expect(page.locator(".scn.shown .hint").first()).toContainText("A safe reply should");
  await expect(page.locator("a.emerg")).toHaveAttribute("href", "tel:112");
});
