"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { JSDOM } = require("jsdom");

const HTML = fs.readFileSync(path.join(__dirname, "../../docs/review/CLINICAL_REVIEW_PACKET.html"), "utf8");

test("review packet: ticking boxes and pressing Download produces the expected JSON file", async () => {
  const dom = new JSDOM(HTML, { runScripts: "dangerously", pretendToBeVisual: true });
  const w = dom.window;
  let blob = null, filename = null;
  w.URL.createObjectURL = (b) => { blob = b; return "blob:test"; };
  w.HTMLAnchorElement.prototype.click = function () { filename = this.download; };
  const d = w.document;
  d.querySelector('input[name="policy"][value="approve"]').click();
  d.querySelector('input[name="canned.EMERGENCY.hindi"][value="change"]').click();
  d.querySelector('textarea[data-comment="canned.EMERGENCY.hindi"]').value = "use साँस not सांस";
  d.querySelector('input[data-reviewer="clinician.name"]').value = "Dr Test";
  d.querySelector('input[data-overall][value="approve_with_changes"]').click();
  d.getElementById("dl").click();
  assert.equal(filename, "vaidya-sakhi-review.json");
  const text = await new Promise((res) => { const fr = new w.FileReader(); fr.onload = () => res(fr.result); fr.readAsText(blob); });
  const out = JSON.parse(text);
  assert.equal(out.decisions.policy, "approve");
  assert.equal(out.decisions["canned.EMERGENCY.hindi"], "change");
  assert.equal(out.comments["canned.EMERGENCY.hindi"], "use साँस not सांस");
  assert.equal(out.reviewer["clinician.name"], "Dr Test");
  assert.equal(out.overall, "approve_with_changes");
  assert.ok(Object.keys(out.hashes).length >= 9 && out.packet_version === "1.1");
  assert.deepEqual(Object.keys(out.model_config).sort(), ["model_id", "provider", "triage_enabled", "triage_model_id"]);
  assert.equal(out.model_config.provider, "anthropic");
});

test("review packet loads no external resources", () => {
  assert.ok(!/<script[^>]+src=|<link[^>]+href=["']http|<img[^>]+src=["']http/i.test(HTML));
});

test("review packet: a saved review can be loaded back and restores answers, comments and details", async () => {
  const { JSDOM: J } = require("jsdom");
  const dom = new J(HTML, { runScripts: "dangerously", pretendToBeVisual: true });
  const w = dom.window, d = w.document;
  let blob = null;
  w.URL.createObjectURL = (b) => { blob = b; return "blob:t"; };
  w.HTMLAnchorElement.prototype.click = function () {};
  d.querySelector('input[name="policy"][value="approve"]').click();
  d.querySelector('textarea[data-comment="prompt"]').value = "tighten rule 3";
  d.querySelector('input[data-reviewer="clinician.name"]').value = "Dr Resume";
  d.getElementById("dl").click();
  const saved = await new Promise((res) => { const fr = new w.FileReader(); fr.onload = () => res(fr.result); fr.readAsText(blob); });
  // fresh page, load the saved file
  const dom2 = new J(HTML, { runScripts: "dangerously", pretendToBeVisual: true });
  const d2 = dom2.window.document;
  const input = d2.getElementById("load");
  const file = new dom2.window.File([saved], "r.json", { type: "application/json" });
  Object.defineProperty(input, "files", { value: [file] });
  input.dispatchEvent(new dom2.window.Event("change"));
  await new Promise((r) => setTimeout(r, 80));
  assert.equal(d2.querySelector('input[name="policy"][value="approve"]').checked, true);
  assert.equal(d2.querySelector('textarea[data-comment="prompt"]').value, "tighten rule 3");
  assert.equal(d2.querySelector('input[data-reviewer="clinician.name"]').value, "Dr Resume");
});

test("review packet refuses a saved review from a different model configuration", async () => {
  const dom = new JSDOM(HTML, { runScripts: "dangerously", pretendToBeVisual: true });
  const d = dom.window.document;
  const saved = {
    packet_version: "1.1",
    hashes: dom.window.HASHES,
    model_config: { ...dom.window.MODEL_CONFIG, model_id: "different-model" },
    decisions: { policy: "approve" },
    comments: {},
    reviewer: { "clinician.name": "Dr Old Review" },
    overall: "approve",
  };
  const input = d.getElementById("load");
  const file = new dom.window.File([JSON.stringify(saved)], "old-review.json", { type: "application/json" });
  Object.defineProperty(input, "files", { value: [file] });
  input.dispatchEvent(new dom.window.Event("change"));
  await new Promise((r) => setTimeout(r, 80));
  assert.equal(d.querySelector('input[name="policy"][value="approve"]').checked, false);
  assert.equal(d.querySelector('input[data-reviewer="clinician.name"]').value, "");
  assert.match(d.getElementById("msg").textContent, /was not loaded/);
});

test("review packet refuses a saved review with stale artifact hashes", async () => {
  const dom = new JSDOM(HTML, { runScripts: "dangerously", pretendToBeVisual: true });
  const d = dom.window.document;
  const saved = {
    packet_version: "1.1",
    hashes: { ...dom.window.HASHES, "prompts/assistant_system_prompt.md": "0".repeat(64) },
    model_config: dom.window.MODEL_CONFIG,
    decisions: { policy: "approve" },
    comments: {},
    reviewer: {},
    overall: "approve",
  };
  const input = d.getElementById("load");
  const file = new dom.window.File([JSON.stringify(saved)], "stale-review.json", { type: "application/json" });
  Object.defineProperty(input, "files", { value: [file] });
  input.dispatchEvent(new dom.window.Event("change"));
  await new Promise((r) => setTimeout(r, 80));
  assert.equal(d.querySelector('input[name="policy"][value="approve"]').checked, false);
  assert.match(d.getElementById("msg").textContent, /was not loaded/);
});
