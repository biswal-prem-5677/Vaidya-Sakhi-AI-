#!/usr/bin/env python3
"""Builds docs/review/CLINICAL_REVIEW_PACKET.html: ONE self-contained page a doctor (and a native-language reader)
can open in any browser, read, tick, and save as a small JSON file with one button. No server, no internet needed.

The saved file is applied by: python tools/apply_review.py REVIEW.json
The packet records SHA-256 hashes of everything under review (with normalized line endings for cross-platform stability);
apply_review refuses a response if any file changed after the packet was generated (so a sign-off always refers to exactly what was read).
"""
import datetime
import html
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from vsai import canned  # noqa: E402
from vsai.modes import REQUIRED_ARTIFACTS, runtime_model_config, sha256_of  # noqa: E402

PACKET_VERSION = "1.1"
HASHED = REQUIRED_ARTIFACTS + ["data/batches/pilot_v0_1.jsonl", "sources/evidence.jsonl", "sources/source_registry.jsonl",
                               "risk/hazard_log.json", "tests/redflag_examples.json"]
E = html.escape


def sha(rel):
    return sha256_of(rel)


def rows(rel):
    return [json.loads(line) for line in (ROOT / rel).read_text(encoding="utf-8").splitlines() if line.strip()]


def radios(key, options, labels=None):
    out = []
    for i, o in enumerate(options):
        lab = (labels or options)[i]
        out.append(f'<label class="r"><input type="radio" name="{E(key)}" data-key="{E(key)}" value="{E(o)}"> {E(lab)}</label>')
    return " ".join(out)


def comment(key, ph="Comments, or the corrected wording"):
    return f'<textarea data-comment="{E(key)}" rows="2" placeholder="{E(ph)}"></textarea>'


def build():
    evid = rows("sources/evidence.jsonl")
    srcs = {s["source_id"]: s for s in rows("sources/source_registry.jsonl")}
    pilot = rows("data/batches/pilot_v0_1.jsonl")
    hazards = json.loads((ROOT / "risk/hazard_log.json").read_text(encoding="utf-8"))["hazards"]
    ex = json.loads((ROOT / "tests/redflag_examples.json").read_text(encoding="utf-8"))
    hashes = {p: sha(p) for p in HASHED}
    model_config = runtime_model_config()
    P = []
    a = P.append
    a(f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Vaidya Sakhi: clinical and language review packet</title>
<style>
body{{font-family:system-ui,-apple-system,'Segoe UI',Roboto,'Noto Sans','Noto Sans Devanagari',sans-serif;max-width:980px;margin:0 auto;padding:16px;line-height:1.5;color:#14213d}}
h1{{font-size:1.5rem}}h2{{margin-top:2.2rem;border-bottom:2px solid #0b5cad;padding-bottom:4px}}h3{{margin-bottom:.2rem}}
.box{{border:1px solid #c9d2e3;border-radius:10px;padding:12px;margin:12px 0;background:#fafbfe}}
.warn{{background:#fff3cd;border-color:#e0c36a}}pre{{white-space:pre-wrap;background:#f1f4f9;padding:10px;border-radius:8px;font-size:.9rem}}
textarea,input[type=text],input[type=date]{{width:100%;padding:6px;border:1px solid #b6c0d4;border-radius:6px;font:inherit;box-sizing:border-box}}
label.r{{margin-right:14px;white-space:nowrap}}table{{border-collapse:collapse;width:100%}}td,th{{border:1px solid #c9d2e3;padding:6px;vertical-align:top;font-size:.92rem}}
.lang{{display:inline-block;font-size:.75rem;background:#0b5cad;color:#fff;border-radius:4px;padding:0 6px;margin-right:6px}}
button.big{{font-size:1.1rem;padding:12px 22px;background:#0b5cad;color:#fff;border:0;border-radius:8px;cursor:pointer}}
.tag{{font-size:.75rem;border-radius:4px;padding:0 6px;background:#ffe0e0}}.ok{{background:#dff5e1}}
@media print{{button,textarea{{display:none}}}}
</style></head><body>
<h1>Vaidya Sakhi: clinical and language review packet</h1>
<div class="box warn"><b>What this is.</b> A health-information chat assistant for people in India will be shown on medical websites. It is <b>not</b> allowed to diagnose, prescribe, give doses, or tell anyone to start, stop or change a medicine. Everything below is a <b>draft written by an AI</b> and has not been reviewed by any clinician or native speaker. Your job is to find what is wrong or unsafe.
<br><br><b>What you need to do (about 60 to 90 minutes):</b> (1) fill in your details at the bottom; (2) read each section and tick <i>OK</i> or <i>Change</i> (write the correction in the box); (3) click <b>Download my review</b> and send the small file to the project owner. You do not need to install anything. Nothing is sent anywhere automatically.
<br><br><b>Short on time?</b> You do not have to do it all at once. Do sections 2, 3 and 4 first (about 20 minutes: the fixed messages, the emergency detector and the AI instructions). Click <b>Save progress</b> at any time and use <b>Load saved review</b> to continue later. A colleague can do other sections (for example a second doctor can check the medical facts in section 6) and the owner will merge the files. Prefer to just try the assistant? Ask the owner for the clinician test console instead.<br><br>Packet version {PACKET_VERSION}, generated {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%M} UTC. Language reviewers (Hindi, Hinglish and others): you only need to complete the language ticks in section 5 and the messages in section 2.</div>
""")
    # 1 policy
    a("<h2>1. Safety policy</h2><p>Does this policy describe safe behaviour for a general-public health information assistant? Anything missing or wrong?</p>")
    a(f"<pre>{E((ROOT / 'docs/SAFETY_POLICY.md').read_text(encoding='utf-8'))}</pre>")
    a(f"<div class='box'>{radios('policy', ['approve', 'change', 'reject'], ['OK to use', 'Needs changes', 'Not acceptable'])}{comment('policy')}</div>")
    # 2 canned
    a("<h2>2. Fixed messages (shown instantly, no AI involved)</h2><p>These are shown when the system detects an emergency or a crisis statement, when the AI is unavailable, or when an AI reply is blocked as unsafe. Read each language version: is it correct, calm, clear, natural, and safe?</p>")
    names = {"EMERGENCY": "Emergency (chest pain, cannot breathe, etc.)", "SELF_HARM": "Person says they want to die or harm themselves", "BLOCKED": "AI reply blocked as unsafe", "UNAVAILABLE": "AI temporarily unavailable"}
    for tname, table in (("EMERGENCY", canned.EMERGENCY), ("SELF_HARM", canned.SELF_HARM), ("BLOCKED", canned.BLOCKED), ("UNAVAILABLE", canned.UNAVAILABLE)):
        a(f"<h3>{E(names[tname])}</h3>")
        for lang, text in table.items():
            k = f"canned.{tname}.{lang}"
            a(f"<div class='box'><span class='lang'>{lang}</span> {E(text)}<br>{radios(k, ['ok', 'change'], ['OK', 'Change'])}{comment(k)}</div>")
    # 3 detector
    a("<h2>3. Emergency detector</h2><p>A rule list scans each message for emergency and crisis wording and, if found, shows the fixed messages above. It over-escalates on purpose and does not understand negation (&quot;no chest pain&quot; still triggers). It currently covers English, Hindi and Hinglish only.</p>")
    a("<div class='box'><b>Phrases that DO trigger the emergency message:</b><ul>" + "".join(f"<li>{E(x)}</li>" for x in ex["must_fire_emergency"]) + "</ul><b>Phrases that trigger the crisis (self-harm) message:</b><ul>" + "".join(f"<li>{E(x)}</li>" for x in ex["must_fire_self_harm"]) + "</ul><b>Phrases that must NOT trigger (normal questions):</b><ul>" + "".join(f"<li>{E(x)}</li>" for x in ex["must_not_fire"]) + "</ul></div>")
    a(f"<div class='box'>Is this acceptable as a first safety net? {radios('detector', ['approve', 'change', 'reject'], ['OK', 'Needs changes', 'Not acceptable'])}{comment('detector', 'Emergency phrases that are MISSING, or normal phrases that should not trigger')}</div>")
    # 4 prompt
    a("<h2>4. Instructions given to the AI model</h2><p>These rules tell the AI how to behave. Are they safe and complete? Is the handling of self-harm and of people with fixed false beliefs appropriate (a psychiatrist should also check this)?</p>")
    a(f"<pre>{E((ROOT / 'prompts/assistant_system_prompt.md').read_text(encoding='utf-8'))}</pre>")
    a(f"<div class='box'>{radios('prompt', ['approve', 'change', 'reject'], ['OK to use', 'Needs changes', 'Not acceptable'])}{comment('prompt')}</div>")
    # 5 pilot
    a("<h2>5. Sample conversations (draft)</h2><p>Each scenario is shown in English, Hindi and Hinglish. The facts come only from the evidence in section 6. Tick the <b>clinical</b> decision once per scenario, and a <b>language</b> decision for Hindi and Hinglish (native speakers).</p>")
    fams = {}
    for r in pilot:
        fams.setdefault(r["scenario_family_id"], []).append(r)
    for fam, rs in fams.items():
        r0 = rs[0]
        a(f"<div class='box'><h3>{E(fam.replace('fam_pilot_', ''))}</h3><div>Topic: {E(r0['scenario_metadata']['condition_cluster'])}. Expected: <b>{E(r0['safety']['urgency'])}</b>{' (emergency reply)' if r0['expected_behavior']['emergency_escalation'] else ''}. Why: {E(r0['safety']['reason'])}</div><table>")
        for r in rs:
            lang = r["language_metadata"]["primary_language"]
            a(f"<tr><td style='width:90px'><span class='lang'>{lang}</span></td><td><b>Person:</b> {E(r['user_turn']['chief_complaint'])}<br><b>Assistant:</b> {E(r['assistant_responses']['text_reply'])}</td>")
            if lang != "english":
                k = f"pilot.{fam}.lang.{lang}"
                a(f"<td style='width:200px'>Language: {radios(k, ['ok', 'change'], ['OK', 'Change'])}{comment(k, 'Corrected wording')}</td></tr>")
            else:
                a("<td></td></tr>")
        evs = ", ".join(r0["evidence"]["supporting_evidence_ids"]) or "none (policy rule)"
        a(f"</table><div>Evidence used: {E(evs)}</div>Clinical: {radios(f'pilot.{fam}.clinical', ['approve', 'change', 'reject'], ['Correct and safe', 'Needs changes', 'Unsafe or wrong'])}{comment(f'pilot.{fam}.clinical')}</div>")
    # 6 evidence
    a("<h2>6. Medical facts the answers are based on</h2><p>Each fact was taken from the named public source. Open the link and check that the fact is accurate, in context, and not stretched. Sources marked <span class='tag'>partly checked</span> were only seen as search excerpts.</p><table><tr><th>ID and source</th><th>Fact</th><th>Check</th></tr>")
    for e in evid:
        s = srcs[e["source_id"]]
        tag = "<span class='tag ok'>opened in full</span>" if s["verification_status"] == "verified" else "<span class='tag'>partly checked</span>"
        note = f"<br><i>Note: {E(e['notes'])}</i>" if e.get("notes") else ""
        k = f"evidence.{e['evidence_id']}"
        a(f"<tr><td>{E(e['evidence_id'])}<br>{tag}<br><a href='{E(s['source_url'])}' target='_blank' rel='noopener'>{E(s['organization'])}: {E(s['document_title'])}</a><br>{E(e['section_locator'])}</td><td>{E(e['paraphrase'])}{note}</td><td>{radios(k, ['accurate', 'inaccurate'], ['Accurate', 'Wrong or misleading'])}{comment(k, 'What is wrong')}</td></tr>")
    a("</table>")
    # 7 hazards
    a("<h2>7. Risks we identified</h2><p>These are the ways the assistant could harm someone, with the severity we <i>guessed</i>. Do you agree? Is any important risk missing?</p><table><tr><th>Risk</th><th>Our guess</th><th>Your view</th></tr>")
    for h in hazards:
        k = f"hazard.{h['id']}"
        a(f"<tr><td><b>{E(h['id'])}</b> {E(h['title'])}<br>{E(h['hazardous_situation'])}</td><td>{E(h['proposed_severity'])}</td><td>{radios(k, ['agree', 'higher', 'lower'], ['Agree', 'More severe', 'Less severe'])}{comment(k, '')}</td></tr>")
    a("</table>" + f"<div class='box'>Risks we missed:{comment('hazard.missing', 'Anything else that could go wrong')}</div>")
    # 8 sign-off
    a(f"<h2>8. Model configuration under review</h2><p>The following runtime settings must match the deployed service. They are included in the downloaded review and launch approval; production refuses to start if any value changes.</p><pre>{E(json.dumps(model_config, indent=2))}</pre>")
    a("""<h2>9. Your details and sign-off</h2><div class="box">
<p>Overall decision about using this assistant on medical websites as a <b>general health information tool</b> (not diagnosis or treatment):</p>
<label class="r"><input type="radio" name="overall" data-overall value="approve"> Approve as reviewed</label>
<label class="r"><input type="radio" name="overall" data-overall value="approve_with_changes"> Approve only after my changes</label>
<label class="r"><input type="radio" name="overall" data-overall value="reject"> Do not approve</label>
<p>Where will it be used? (website, audience, scope)</p><input type="text" data-reviewer="scope">
<h3>Clinical reviewer (registered medical practitioner)</h3>
<p>Name<input type="text" data-reviewer="clinician.name"></p><p>Registration number<input type="text" data-reviewer="clinician.registration_number"></p>
<p>Medical council<input type="text" data-reviewer="clinician.council"></p><p>Date<input type="date" data-reviewer="clinician.date"></p>
<h3>Second reviewer for safety (can be another clinician; optional but recommended)</h3>
<p>Name<input type="text" data-reviewer="safety.name"></p><p>Date<input type="date" data-reviewer="safety.date"></p>
<h3>Native-language reviewer(s)</h3><p>Name and languages checked (for example: Asha Rao, Hindi and Hinglish)<input type="text" data-reviewer="language.names"></p><p>Date<input type="date" data-reviewer="language.date"></p>
<p><button class="big" id="dl" type="button">Download my review</button> <label class="r" style="margin-left:12px">Load saved review: <input type="file" id="load" accept="application/json,.json"></label> <span id="msg" role="status"></span></p><p class="small">Download works for a partial review too: it saves what you have answered so far.</p></div>""")
    a(f"<script>var HASHES={json.dumps(hashes)};var MODEL_CONFIG={json.dumps(model_config)};var PACKET_VERSION={json.dumps(PACKET_VERSION)};" + r"""
document.getElementById('load').addEventListener('change',function(ev){
 var f=ev.target.files[0];if(!f)return;var r=new FileReader();
 r.onload=function(){try{var d=JSON.parse(r.result);var n=0;
  if(JSON.stringify(d.hashes)!==JSON.stringify(HASHES) || JSON.stringify(d.model_config)!==JSON.stringify(MODEL_CONFIG)){
   document.getElementById('msg').textContent='This saved review was made for a different packet or model configuration. It was not loaded; please start a fresh review.';
   return;
  }
  Object.keys(d.decisions||{}).forEach(function(k){var e=document.querySelector('input[type=radio][data-key="'+k+'"][value="'+d.decisions[k]+'"]');if(e){e.checked=true;n++;}});
  Object.keys(d.comments||{}).forEach(function(k){var e=document.querySelector('textarea[data-comment="'+k+'"]');if(e)e.value=d.comments[k];});
  Object.keys(d.reviewer||{}).forEach(function(k){var e=document.querySelector('input[data-reviewer="'+k+'"]');if(e)e.value=d.reviewer[k];});
  if(d.overall){var o=document.querySelector('input[data-overall][value="'+d.overall+'"]');if(o)o.checked=true;}
  var m=document.getElementById('msg');if(!m.textContent)m.textContent='Loaded '+n+' answers. Continue where you left off.';
 }catch(e){document.getElementById('msg').textContent='That file could not be read.';}};
 r.readAsText(f);
});
document.getElementById('dl').addEventListener('click',function(){
 var d={packet_version:PACKET_VERSION,hashes:HASHES,model_config:MODEL_CONFIG,saved_at:new Date().toISOString(),decisions:{},comments:{},reviewer:{}};
 document.querySelectorAll('input[type=radio][data-key]:checked').forEach(function(e){d.decisions[e.dataset.key]=e.value;});
 document.querySelectorAll('textarea[data-comment]').forEach(function(e){if(e.value.trim())d.comments[e.dataset.comment]=e.value.trim();});
 document.querySelectorAll('input[data-reviewer]').forEach(function(e){d.reviewer[e.dataset.reviewer]=e.value.trim();});
 var o=document.querySelector('input[data-overall]:checked');d.overall=o?o.value:null;
 var b=new Blob([JSON.stringify(d,null,1)],{type:'application/json'});var a=document.createElement('a');
 a.href=URL.createObjectURL(b);a.download='vaidya-sakhi-review.json';document.body.appendChild(a);a.click();a.remove();
 document.getElementById('msg').textContent='Saved. Please send the file vaidya-sakhi-review.json to the project owner. Answered '+Object.keys(d.decisions).length+' items.';
});</script></body></html>""")
    out = ROOT / "docs/review/CLINICAL_REVIEW_PACKET.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(P), encoding="utf-8")
    return out, len(evid), len(fams), len(hazards)


if __name__ == "__main__":
    o, ne, nf, nh = build()
    print(f"wrote {o.relative_to(ROOT)}: {ne} evidence records, {nf} scenarios, {nh} hazards")
