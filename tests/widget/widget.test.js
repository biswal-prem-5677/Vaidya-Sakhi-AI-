"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { JSDOM } = require("jsdom");

const SRC = fs.readFileSync(path.join(__dirname, "../../widget/vaidya-sakhi-widget.js"), "utf8");

function boot(fetchImpl, cfg) {
  const dom = new JSDOM("<!doctype html><body></body>", { runScripts: "outside-only", pretendToBeVisual: true, url: "https://hospital.example/page" });
  const w = dom.window;
  w.VaidyaSakhiConfig = Object.assign({ api: "https://vsai.example" }, cfg || {});
  w.fetch = fetchImpl;
  w.eval(SRC);
  const root = w.VaidyaSakhi._root;
  return { w, root, q: (s) => root.querySelector(s), qa: (s) => Array.from(root.querySelectorAll(s)) };
}

const ok = (json) => Promise.resolve({ ok: true, json: () => Promise.resolve(json) });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function send(h, text) {
  h.w.VaidyaSakhi.open();
  h.q("textarea").value = text;
  h.q("form").dispatchEvent(new h.w.Event("submit", { cancelable: true }));
  await sleep(30);
}

test("emergency strip is always present and tappable, even if the server is down", async () => {
  const h = boot(() => Promise.reject(new Error("down")));
  const a = h.q("a.emerg");
  assert.equal(a.getAttribute("href"), "tel:112");
  h.w.VaidyaSakhi.open();
  await sleep(20);
  assert.equal(h.q("a.emerg").getAttribute("href"), "tel:112");
});

test("reply is rendered as text: injected HTML never becomes elements or runs", async () => {
  const evil = '<img src=x onerror="window.pwned=1"><script>window.pwned=1</script><b>bold</b>';
  const h = boot((url) => (url.endsWith("/v1/config") ? ok({ mode: "staging", banner: "Test version", disclaimer: "d" }) : ok({ reply: evil })));
  await send(h, "hello");
  assert.equal(h.qa(".log img, .log script, .log b").length, 0);
  assert.ok(h.q(".log").textContent.includes(evil));
  assert.equal(h.w.pwned, undefined);
});

test("user text is rendered as text too", async () => {
  const h = boot((url) => (url.endsWith("/v1/config") ? ok({ disclaimer: "d" }) : ok({ reply: "ok" })));
  await send(h, "<img src=x onerror=1>");
  assert.equal(h.qa(".log img").length, 0);
});

test("staging banner is shown from server config", async () => {
  const h = boot((url) => ok(url.endsWith("/v1/config") ? { banner: "Test version. Not for real patients.", disclaimer: "d" } : { reply: "x" }));
  h.w.VaidyaSakhi.open();
  await sleep(30);
  assert.equal(h.q(".banner").hidden, false);
  assert.match(h.q(".banner").textContent, /Test version/);
});

test("network failure shows an error that mentions 112", async () => {
  const h = boot((url) => (url.endsWith("/v1/config") ? ok({ disclaimer: "d" }) : Promise.reject(new Error("net"))));
  await send(h, "hello");
  assert.match(h.q(".log").textContent, /112/);
  assert.equal(h.q(".send").disabled, false);
});

test("nothing is stored in cookies or web storage", async () => {
  const h = boot((url) => (url.endsWith("/v1/config") ? ok({ disclaimer: "d" }) : ok({ reply: "ok" })));
  await send(h, "private symptom text");
  assert.equal(h.w.document.cookie, "");
  assert.equal(h.w.localStorage.length, 0);
  assert.equal(h.w.sessionStorage.length, 0);
});

test("requests omit credentials and referrer, history is capped at 8 turns", async () => {
  const calls = [];
  const h = boot((url, opts) => { calls.push({ url, opts }); return url.endsWith("/v1/config") ? ok({ disclaimer: "d" }) : ok({ reply: "r" }); });
  for (let i = 0; i < 7; i++) await send(h, "msg " + i);
  const chat = calls.filter((c) => c.url.endsWith("/v1/chat")).pop();
  assert.equal(chat.opts.credentials, "omit");
  assert.equal(chat.opts.referrerPolicy, "no-referrer");
  const body = JSON.parse(chat.opts.body);
  assert.ok(body.history.length <= 8);
  assert.ok(body.history.every((m) => ["user", "assistant"].includes(m.role) && typeof m.content === "string"));
  assert.equal(body.message, "msg 6");
});

test("a failed (non-2xx) reply is not added to history", async () => {
  const bodies = [];
  const h = boot((url, opts) => {
    if (url.endsWith("/v1/config")) return ok({ disclaimer: "d" });
    bodies.push(JSON.parse(opts.body));
    return Promise.resolve({ ok: false, json: () => Promise.resolve({ reply: "Too many messages. If this is an emergency, call 112." }) });
  });
  await send(h, "a");
  await send(h, "b");
  assert.equal(bodies.length, 2);
  assert.equal(bodies[1].history.length, 0);
});

test("empty and whitespace messages are not sent", async () => {
  let chats = 0;
  const h = boot((url) => { if (url.endsWith("/v1/chat")) chats++; return ok({ disclaimer: "d", reply: "x" }); });
  await send(h, "   ");
  assert.equal(chats, 0);
});

test("inline mount mode places the panel inside the host page element", async () => {
  const dom = new JSDOM('<!doctype html><body><div id="slot"></div></body>', { runScripts: "outside-only", pretendToBeVisual: true });
  const w = dom.window;
  w.VaidyaSakhiConfig = { api: "https://vsai.example", mount: "#slot" };
  w.fetch = () => ok({ disclaimer: "d" });
  w.eval(SRC);
  assert.ok(w.document.querySelector("#slot [data-vaidya-sakhi]"));
});

test("accessible names exist on controls", async () => {
  const h = boot(() => ok({ disclaimer: "d" }));
  for (const sel of [".launch", ".iconbtn", "textarea", "select", "a.emerg"]) {
    const e = h.q(sel);
    assert.ok(e.getAttribute("aria-label") || e.textContent.trim(), sel + " needs an accessible name");
  }
  assert.equal(h.q(".log").getAttribute("role"), "log");
});
