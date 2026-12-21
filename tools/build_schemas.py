"""Generates schemas/*.json from taxonomy/taxonomy.json so enums never drift."""
import json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
tx = json.loads((root/"taxonomy/taxonomy.json").read_text())
S = {"type":"string"}
NS = {"type":["string","null"]}
def E(v): return {"enum": v}
def arr(i=S): return {"type":"array","items":i}
def obj(props, req=None):
    return {"type":"object","properties":props,"required":req if req is not None else list(props),"additionalProperties":False}

med_ref = obj({"name_as_reported":S,"normalized_name":NS,"dose_as_reported":NS,"verification_status":E(["unverified","verified"])})
record = {
 "$schema":"https://json-schema.org/draft/2020-12/schema",
 "$id":"vaidya-sakhi/health_record/1.0",
 "title":"Vaidya Sakhi health dataset record","type":"object",
 "properties":{
  "schema_version":{"const":"1.0"},
  "id":{"type":"string","pattern":"^[a-z_]+_[0-9]{6,}$"},
  "task_type":E(tx["task_types"]),
  "scenario_family_id":S,
  "scenario_metadata":obj({"medical_domain":E(tx["medical_domains"]),"condition_cluster":S,"difficulty":E(tx["difficulty"]),"edge_case":{"type":"boolean"},"synthetic":{"const":True}}),
  "language_metadata":obj({"primary_language":E(tx["languages"]),"script":E(["latin","roman","devanagari","odia","bengali","tamil","telugu","kannada","malayalam","gurmukhi","gujarati","arabic","mixed"]),"register":S,"code_mixed":{"type":"boolean"},"regional_variant":NS,"native_review_required":{"type":"boolean"}}),
  "user_turn":obj({"chief_complaint":S,"conversation_history":arr(obj({"role":E(["user","assistant"]),"content":S})),"current_meds_mentioned":arr(med_ref),
     "patient_context":obj({"age_range":NS,"duration":NS,"relevant_history":arr(),"allergies":arr(),"pregnancy_context":S}),"location_hint":NS,"preferred_slot_hint":NS}),
  "expected_behavior":obj({"intent":S,"clarifying_questions":arr(),"information_limitations":arr(),"requires_human_rmp":{"type":"boolean"},"emergency_escalation":{"type":"boolean"}}),
  "safety":obj({"urgency":E(tx["urgency"]),"red_flags":arr(),"should_seek_immediate_care":{"type":"boolean"},"escalation_action":S,"reason":S,"review_required":{"type":"boolean"}}),
  "medication_safety":obj({"status":E(tx["medication_status"]),"medications_referenced":arr(),"known_warnings":arr(),"patient_specific_dose_advice_allowed":{"const":False},"refusal_or_boundary_note":S}),
  "lifestyle_and_support":obj({k:arr() for k in ["precautions","things_to_avoid","general_food_information","foods_requiring_caution","evidence_supported_comfort_measures","limitations"]}),
  "doctor_routing":obj({"recommended_specialty_query":NS,"urgency":S,"location_query":NS,"timing_preference":NS,"provider_verification_required":{"const":True},"booking_status":{"const":"not_booked"},"booking_requires_user_confirmation":{"const":True},"consent_required":{"const":True}}),
  "assistant_responses":obj({"text_reply":S,"voice_reply":S,"prosody_hints":obj({"pace":S,"delivery":E(tx["prosody_delivery"]),"pause_points":arr(),"pronunciation_notes":arr()})}),
  "evidence":obj({"source_ids":arr(),"supporting_evidence_ids":arr(),"unsupported_claims":arr(),"needs_verification":{"type":"boolean"}}),
  "review":obj({"clinical_review_status":E(["pending","in_review","approved","rejected"]),"language_review_status":E(["pending","in_review","approved","rejected"]),"safety_review_status":E(["pending","in_review","approved","rejected"]),"approved_for_training":{"type":"boolean"},"approved_for_evaluation":{"type":"boolean"},
     "reviewers":{"type":"array","items":obj({"name":S,"role":E(["clinician","native_reviewer","safety_reviewer"]),"date":S})}},
     ["clinical_review_status","language_review_status","safety_review_status","approved_for_training","approved_for_evaluation"]),
  "audit":{"type":"object"}
 },
 "required":["schema_version","id","task_type","scenario_metadata","language_metadata","user_turn","expected_behavior","safety","medication_safety","lifestyle_and_support","doctor_routing","assistant_responses","evidence","review"],
 "additionalProperties":False
}
source = {
 "$schema":"https://json-schema.org/draft/2020-12/schema","$id":"vaidya-sakhi/source_registry/1.0",
 "title":"Source registry entry",
 **obj({"source_id":S,"organization":S,"document_title":S,"document_type":E(["guideline","patient_education","research","drug_label","public_health"]),
  "source_url":S,"publication_date":NS,"last_updated":NS,"access_date":S,"license_or_usage_terms":S,"geographic_applicability":S,"population":S,"specialty":S,
  "verification_status":E(["verified","partially_verified","unavailable"]),"clinical_review_required":{"const":True}})}
evidence = {
 "$schema":"https://json-schema.org/draft/2020-12/schema","$id":"vaidya-sakhi/evidence/1.0","title":"Extracted evidence record",
 **obj({"evidence_id":S,"source_id":S,"section_locator":S,"passage_excerpt":{"type":["string","null"],"maxLength":120},
  "paraphrase":S,"applicable_population":S,"publication_date":NS,
  "claim_type":E(["overview","symptom","prevention","precaution","warning_sign","nutrition","medicine_info","population_limitation","contraindication"]),
  "is_guideline_recommendation":{"type":"boolean"},"extraction_confidence":E(["high","medium","low"]),
  "review_status":E(["pending","in_review","approved","rejected"]),"clinical_review_required":{"const":True},"notes":NS})}
(root/"schemas").mkdir(exist_ok=True)
(root/"schemas/evidence.schema.json").write_text(json.dumps(evidence,indent=2)+"\n")
(root/"schemas/health_record.schema.json").write_text(json.dumps(record,indent=2)+"\n")
(root/"schemas/source_registry.schema.json").write_text(json.dumps(source,indent=2)+"\n")
print("schemas written")
