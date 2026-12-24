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
  assert.ok(Object.keys(out.hashes).length >= 9 && out.packet_version === "1.0");
});

test("review packet loads no external resources", () => {
  assert.ok(!/<script[^>]+src=|<link[^>]+href=["']http|<img[^>]+src=["']http/i.test(HTML));
});
