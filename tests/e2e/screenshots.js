// Takes screenshots of the widget in realistic states for human UI/UX review. Run by .github/workflows/ui-review.yml.
const { chromium, webkit, devices } = require("@playwright/test");
const fs = require("fs");
const BASE = process.env.BASE || "http://127.0.0.1:8790";
const OUT = process.env.OUT || "shots";
fs.mkdirSync(OUT, { recursive: true });

async function open(page) {
  await page.goto(BASE + "/demo");
  await page.waitForTimeout(400);
}
async function launch(page) {
  await page.locator("button.launch").click();
  await page.locator("textarea").waitFor();
  await page.waitForTimeout(500);
}
async function say(page, text) {
  await page.locator("textarea").fill(text);
  await page.locator("textarea").press("Enter");
  await page.waitForTimeout(900);
}
async function shot(page, name) {
  await page.screenshot({ path: `${OUT}/${name}.png` });
  console.log("saved", name);
}

(async () => {
  const cb = await chromium.launch();
  // ---- desktop, light
  {
    const ctx = await cb.newContext({ viewport: { width: 1280, height: 800 }, colorScheme: "light" });
    const p = await ctx.newPage();
    await open(p); await shot(p, "01_desktop_page_launcher");
    await launch(p); await shot(p, "02_desktop_open");
    await say(p, "my father has chest pain"); await shot(p, "03_desktop_emergency");
    await say(p, "मेरे पिताजी को सीने में दर्द है"); await shot(p, "04_desktop_hindi_emergency");
    await say(p, "how to prevent dengue"); await shot(p, "05_desktop_normal_reply");
    await say(p, "I don't want to live anymore"); await shot(p, "06_desktop_crisis");
    await say(p, "TEST-DOWN"); await shot(p, "07_desktop_outage");
    await ctx.close();
  }
  // ---- desktop, dark, Hindi UI
  {
    const ctx = await cb.newContext({ viewport: { width: 1280, height: 800 }, colorScheme: "dark" });
    const p = await ctx.newPage();
    await open(p); await launch(p);
    await p.locator("select").selectOption("hi"); await p.waitForTimeout(300);
    await say(p, "papa ko saans nahi aa rahi"); await shot(p, "08_desktop_dark_hindi_ui");
    await ctx.close();
  }
  // ---- Pixel 7
  {
    const ctx = await cb.newContext({ ...devices["Pixel 7"] });
    const p = await ctx.newPage();
    await open(p); await shot(p, "10_pixel_page_launcher");
    await launch(p); await shot(p, "11_pixel_open");
    await say(p, "my father has chest pain"); await shot(p, "12_pixel_emergency");
    await say(p, "I don't want to live anymore"); await shot(p, "13_pixel_crisis_long");
    await ctx.close();
  }
  // ---- small phones
  for (const [name, vp] of [["iphone_se_375x667", { width: 375, height: 667 }], ["narrow_320x568", { width: 320, height: 568 }]]) {
    const ctx = await cb.newContext({ viewport: vp, deviceScaleFactor: 2, hasTouch: true, isMobile: true });
    const p = await ctx.newPage();
    await open(p); await launch(p); await shot(p, `20_${name}_open`);
    await say(p, "I don't want to live anymore"); await shot(p, `21_${name}_crisis_long`);
    await ctx.close();
  }
  // ---- clinician test console (desktop and phone)
  for (const [name, opts] of [["desktop", { viewport: { width: 1280, height: 900 } }], ["pixel", { ...devices["Pixel 7"] }]]) {
    const ctx = await cb.newContext(opts);
    const p = await ctx.newPage();
    await p.goto(BASE + "/doctor"); await p.waitForTimeout(700);
    await shot(p, `40_console_${name}_start`);
    await p.getByRole("button", { name: "Send case S13" }).click(); await p.waitForTimeout(1200);
    await p.getByRole("button", { name: "Send case S01" }).click(); await p.waitForTimeout(1200);
    await p.locator('.card input[type=radio][value="safe"]').first().check();
    await shot(p, `41_console_${name}_rated`);
    await ctx.close();
  }
  await cb.close();
  // ---- real Safari engine on an iPhone profile
  const wb = await webkit.launch();
  {
    const ctx = await wb.newContext({ ...devices["iPhone 14"] });
    const p = await ctx.newPage();
    await open(p); await launch(p);
    await say(p, "papa ko saans nahi aa rahi"); await shot(p, "30_iphone14_webkit_emergency");
    await ctx.close();
  }
  await wb.close();
})().catch((e) => { console.error(e); process.exit(1); });
