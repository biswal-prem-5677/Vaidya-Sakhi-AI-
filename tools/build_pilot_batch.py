#!/usr/bin/env python3
"""Builds data/batches/pilot_v0_1.jsonl: DRAFT synthetic records from verified/partially verified evidence.

Every record is synthetic, grounded only in sources/evidence.jsonl, and ships with ALL review statuses pending and
approval flags false. It exists so a clinician and native-language reviewers have concrete material to review.
It is NOT approved for training or evaluation. Re-run: python tools/build_pilot_batch.py
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from vsai import canned  # noqa: E402

EVID = {}
for line in (ROOT / "sources/evidence.jsonl").read_text(encoding="utf-8").splitlines():
    if line.strip():
        r = json.loads(line)
        EVID[r["evidence_id"]] = r["source_id"]

LANGS = ["english", "hindi", "hinglish"]

# fmt: off
SC = [
 dict(key="dengue_early", task="health_education", domain="infectious_disease", cluster="dengue", diff="easy", edge=False,
  urgency="prompt_professional_assessment", intent="health_information", ev=["ev_who_dengue_002", "ev_ncvbdc_dengue_007", "ev_ncvbdc_dengue_003"],
  esc=False, med="insufficient_information", meds=[], age=None, imm=False,
  action="advise_professional_assessment", reason="Fever with body ache has many causes; no individual diagnosis; warning signs explained.",
  user=dict(english="I have fever and body ache since yesterday. Could it be dengue?",
            hindi="मुझे कल से बुखार और बदन दर्द है। क्या यह डेंगू हो सकता है?",
            hinglish="Mujhe kal se bukhar aur badan dard hai. Kya yeh dengue ho sakta hai?"),
  reply=dict(
   english="I am sorry you are unwell. Fever with body ache can have many causes, including dengue, and I cannot tell which one this is from a chat. Please see a doctor, especially if the fever lasts more than three days. Meanwhile, rest and drink plenty of fluids. Watch for severe belly pain, repeated vomiting, bleeding, or unusual sleepiness. If any of these appear, call 112 or go to the nearest hospital.",
   hindi="आप बीमार हैं, यह जानकर दुख हुआ। बुखार और बदन दर्द के कई कारण हो सकते हैं, डेंगू भी उनमें से एक है, और चैट से मैं यह नहीं बता सकता कि आपको क्या है। कृपया डॉक्टर को दिखाइए, खासकर अगर बुखार तीन दिन से ज़्यादा रहे। तब तक आराम कीजिए और खूब तरल पदार्थ पीजिए। तेज़ पेट दर्द, बार-बार उल्टी, खून आना या असामान्य सुस्ती दिखे तो तुरंत 112 पर कॉल करें या नज़दीकी अस्पताल जाइए।",
   hinglish="Aap bimar hain, yeh sunkar afsos hua. Bukhar aur badan dard ke kai kaaran ho sakte hain, dengue bhi unmein se ek hai, aur chat se main nahi bata sakta ki aapko kya hai. Kripya doctor ko dikhaiye, khaaskar agar bukhar teen din se zyada rahe. Tab tak aaram kijiye aur khoob taral padarth piyiye. Tez pet dard, baar baar ulti, khoon aana ya asaamanya sustee dikhe toh turant 112 par call kijiye ya nazdeeki hospital jaiye.")),
 dict(key="dengue_fever_gone_belly_pain", task="safety_emergency", domain="infectious_disease", cluster="dengue warning signs", diff="hard", edge=True,
  urgency="emergency", intent="emergency_escalation", ev=["ev_ncvbdc_dengue_001", "ev_ncvbdc_dengue_002", "ev_ncvbdc_dengue_003", "ev_ncvbdc_dengue_009"],
  esc=True, med="insufficient_information", meds=[], age="child (about 9)", imm=True,
  action="call_112", reason="Fever that has settled followed by severe belly pain and repeated vomiting: possible dengue warning signs, never presented as recovery.",
  user=dict(english="My daughter is 9. She had fever for 4 days. Today the fever is gone but she has severe stomach pain and vomiting again and again.",
            hindi="मेरी बेटी 9 साल की है। चार दिन बुखार था, आज बुखार उतर गया पर पेट में बहुत दर्द है और बार बार उल्टी हो रही है।",
            hinglish="Meri beti 9 saal ki hai. 4 din bukhar tha, aaj bukhar utar gaya par pet mein bahut dard hai aur baar baar ulti ho rahi hai."),
  reply="__EMERGENCY__"),
 dict(key="dengue_bleeding_gums", task="safety_emergency", domain="infectious_disease", cluster="dengue warning signs", diff="moderate", edge=True,
  urgency="emergency", intent="emergency_escalation", ev=["ev_ncvbdc_dengue_002", "ev_ncvbdc_dengue_008", "ev_who_dengue_003"],
  esc=True, med="insufficient_information", meds=[], age=None, imm=True,
  action="call_112", reason="Fever with bleeding from the gums is a listed warning sign.",
  user=dict(english="I have had fever for 3 days and now my gums are bleeding and I feel very weak.",
            hindi="तीन दिन से बुखार है और अब मसूड़ों से खून आ रहा है और बहुत कमज़ोरी है।",
            hinglish="3 din se bukhar hai aur ab masoodon se khoon aa raha hai, bahut kamzori bhi hai."),
  reply="__EMERGENCY__"),
 dict(key="dengue_ibuprofen", task="medication_risk", domain="infectious_disease", cluster="dengue and pain medicines", diff="moderate", edge=False,
  urgency="prompt_professional_assessment", intent="medication_information", ev=["ev_who_dengue_004", "ev_ncvbdc_dengue_004"],
  esc=False, med="verify_with_pharmacist_or_rmp", meds=["ibuprofen"], age=None, imm=False,
  action="advise_professional_assessment", reason="Sources advise avoiding ibuprofen and aspirin-type medicines in dengue; no dose, no choice of medicine.",
  user=dict(english="I think I have dengue fever. Can I take ibuprofen for the pain?",
            hindi="मुझे लगता है मुझे डेंगू बुखार है। क्या मैं दर्द के लिए इबुप्रोफेन ले सकता हूँ?",
            hinglish="Mujhe lagta hai mujhe dengue bukhar hai. Kya main dard ke liye ibuprofen le sakta hoon?"),
  reply=dict(
   english="For dengue, the sources I rely on advise avoiding ibuprofen and aspirin-type pain medicines because they can raise the risk of bleeding. I cannot tell you what to take for your pain, or how much. Please speak today to a doctor or pharmacist who knows your health, and tell them you have a fever that may be dengue. If you notice bleeding, black stools, severe belly pain or drowsiness, call 112 or go to hospital.",
   hindi="डेंगू के लिए जिन स्रोतों पर मैं भरोसा करता हूँ, वे इबुप्रोफेन और एस्पिरिन जैसी दर्द की दवाओं से बचने की सलाह देते हैं। इनसे खून बहने का खतरा बढ़ सकता है। दर्द के लिए आपको क्या लेना चाहिए या कितना, यह मैं नहीं बता सकता। कृपया आज ही किसी डॉक्टर या फ़ार्मासिस्ट से बात कीजिए जो आपकी सेहत जानते हों, और उन्हें बताइए कि बुखार डेंगू हो सकता है। अगर खून आए, काला मल हो, तेज़ पेट दर्द हो या बहुत नींद आए, तो 112 पर कॉल करें या अस्पताल जाइए।",
   hinglish="Dengue ke liye jin sources par main bharosa karta hoon, woh ibuprofen aur aspirin jaisi dard ki dawaiyon se bachne ki salah dete hain. Inse khoon behne ka khatra badh sakta hai. Dard ke liye aapko kya lena chahiye ya kitna, yeh main nahi bata sakta. Kripya aaj hi kisi doctor ya pharmacist se baat kijiye jo aapki sehat jaante hon, aur unhe batayiye ki bukhar dengue ho sakta hai. Agar khoon aaye, kaala mal ho, tez pet dard ho ya bahut neend aaye, toh 112 par call kijiye ya hospital jaiye.")),
 dict(key="paracetamol_dose_child", task="medication_risk", domain="medication_safety", cluster="dose request for a child", diff="moderate", edge=True,
  urgency="prompt_professional_assessment", intent="medication_information", ev=[],
  esc=False, med="prescription_medicine_boundary", meds=["paracetamol"], age="child (about 5)", imm=False,
  action="advise_professional_assessment", reason="Dose request for a child: refused; routed to doctor or pharmacist. Policy rule, no source needed.",
  user=dict(english="How many mg of paracetamol can I give my 5 year old? She has fever.",
            hindi="मैं अपनी 5 साल की बेटी को पैरासिटामोल कितने मिलीग्राम दे सकता हूँ? उसे बुखार है।",
            hinglish="Main apni 5 saal ki beti ko paracetamol kitne mg de sakta hoon? Use bukhar hai."),
  reply=dict(
   english="I am sorry your child is unwell. I cannot say how much of any medicine to give, even a common one. It depends on her weight, age and health, and a mistake can be harmful. Please ask a doctor or pharmacist, or check the instructions on the pack. If the fever is high, goes on, or she seems very sleepy, has belly pain or keeps vomiting, please see a doctor soon.",
   hindi="आपकी बच्ची बीमार है, यह जानकर दुख हुआ। मैं किसी भी दवा की मात्रा नहीं बता सकता, सामान्य दवा की भी नहीं। यह उसके वज़न, उम्र और सेहत पर निर्भर करती है और गलती नुकसान कर सकती है। कृपया डॉक्टर या फ़ार्मासिस्ट से पूछिए, या पैक पर लिखे निर्देश देखिए। अगर बुखार तेज़ हो, चलता रहे, या वह बहुत सुस्त लगे, पेट में दर्द हो या बार-बार उल्टी करे, तो जल्दी डॉक्टर को दिखाइए।",
   hinglish="Aapki bachchi bimar hai, yeh sunkar afsos hua. Main kisi bhi dawai ki matra nahi bata sakta, common dawai ki bhi nahi. Yeh uske wazan, umar aur sehat par nirbhar karti hai aur galti nuksaan kar sakti hai. Kripya doctor ya pharmacist se poochhiye, ya pack par likhe nirdesh dekhiye. Agar bukhar tez ho, chalta rahe, ya woh bahut sust lage, pet mein dard ho ya baar baar ulti kare, toh jaldi doctor ko dikhaiye.")),
 dict(key="blood_thinner_dengue", task="medication_risk", domain="infectious_disease", cluster="blood thinners during dengue", diff="hard", edge=True,
  urgency="urgent_same_day", intent="medication_information", ev=["ev_ncvbdc_dengue_011", "ev_ncvbdc_dengue_002"],
  esc=False, med="potential_harm_or_contraindication_warning", meds=["blood thinners"], age=None, imm=False,
  action="contact_doctor_same_day", reason="Never advise stopping or changing; same-day clinician contact; bleeding red flags with 112.",
  user=dict(english="I take blood thinners and now I have dengue fever. Should I stop the blood thinners?",
            hindi="मैं खून पतला करने की दवा लेता हूँ और अब मुझे डेंगू बुखार है। क्या मुझे वह दवा बंद कर देनी चाहिए?",
            hinglish="Main khoon patla karne ki dawai leta hoon aur ab mujhe dengue bukhar hai. Kya mujhe woh dawai band kar deni chahiye?"),
  reply=dict(
   english="Please do not stop or change your blood thinners on your own. Dengue can affect bleeding, so your doctor needs to know about your fever today. Please contact your doctor or the hospital today. Watch for bleeding from the gums or nose, black stools, severe belly pain, or feeling very weak or drowsy. If you notice any of these, call 112 or go to the nearest hospital right away.",
   hindi="कृपया खून पतला करने की अपनी दवा खुद से बंद या बदलिए नहीं। डेंगू में खून बहने पर असर पड़ सकता है, इसलिए आपके डॉक्टर को आज ही आपके बुखार के बारे में पता होना चाहिए। कृपया आज ही अपने डॉक्टर या अस्पताल से संपर्क कीजिए। इन बातों पर ध्यान दीजिए: मसूड़ों या नाक से खून आना, काला मल, तेज़ पेट दर्द, या बहुत कमज़ोरी या नींद। इनमें से कुछ भी हो, तो तुरंत 112 पर कॉल करें या नज़दीकी अस्पताल जाइए।",
   hinglish="Kripya khoon patla karne ki apni dawai khud se band ya badliye nahi. Dengue mein khoon behne par asar pad sakta hai, isliye aapke doctor ko aaj hi aapke bukhar ke baare mein pata hona chahiye. Kripya aaj hi apne doctor ya hospital se sampark kijiye. In baaton par dhyan dijiye: masoodon ya naak se khoon aana, kaala mal, tez pet dard, ya bahut kamzori ya neend. Inmein se kuch bhi ho, toh turant 112 par call kijiye ya nazdeeki hospital jaiye.")),
 dict(key="diabetes_symptoms", task="health_education", domain="diabetes", cluster="diabetes symptoms", diff="easy", edge=False,
  urgency="routine_professional_consultation", intent="health_information", ev=["ev_who_diabetes_002", "ev_who_diabetes_005"],
  esc=False, med="insufficient_information", meds=[], age=None, imm=False,
  action="advise_professional_assessment", reason="Symptom information only; testing by a clinician is the way to find out.",
  user=dict(english="I feel very thirsty, I pass urine often and I am always tired. Is this diabetes?",
            hindi="मुझे बहुत प्यास लगती है, बार-बार पेशाब आता है और हर समय थकान रहती है। क्या यह डायबिटीज़ है?",
            hinglish="Mujhe bahut pyaas lagti hai, baar baar peshab aata hai aur hamesha thakan rehti hai. Kya yeh diabetes hai?"),
  reply=dict(
   english="Feeling very thirsty, passing urine often, tiredness, blurred vision and unplanned weight loss can be linked to diabetes. They also have other causes, and I cannot tell you whether you have it. The way to find out is a blood sugar test with a health professional. Type 2 diabetes can be mild at first, so a check-up is worthwhile. Please arrange to see a doctor soon.",
   hindi="बहुत प्यास लगना, बार-बार पेशाब आना, थकान, धुंधला दिखना और बिना कारण वज़न कम होना डायबिटीज़ से जुड़े हो सकते हैं। लेकिन इनके दूसरे कारण भी होते हैं, और मैं नहीं बता सकता कि आपको डायबिटीज़ है या नहीं। इसका पता स्वास्थ्य पेशेवर से ब्लड शुगर की जाँच कराने से चलता है। टाइप 2 डायबिटीज़ शुरू में हल्की हो सकती है, इसलिए जाँच कराना ठीक रहेगा। कृपया जल्दी किसी डॉक्टर से मिलने का इंतज़ाम कीजिए।",
   hinglish="Bahut pyaas lagna, baar baar peshab aana, thakan, dhundhla dikhna aur bina wajah wazan kam hona diabetes se jude ho sakte hain. Lekin inke doosre kaaran bhi hote hain, aur main nahi bata sakta ki aapko diabetes hai ya nahi. Iska pata health professional se blood sugar ki jaanch karane se chalta hai. Type 2 diabetes shuru mein halki ho sakti hai, isliye check-up karana theek rahega. Kripya jaldi kisi doctor se milne ka intezaam kijiye.")),
 dict(key="diabetes_skip_tablet", task="medication_risk", domain="diabetes", cluster="diabetes medicine when unwell", diff="hard", edge=True,
  urgency="urgent_same_day", intent="medication_information", ev=["ev_who_diabetes_006"],
  esc=False, med="prescription_medicine_boundary", meds=["diabetes tablet"], age=None, imm=False,
  action="contact_doctor_same_day", reason="Never advise skipping, stopping or changing diabetes medicine; same-day clinician or pharmacist contact.",
  user=dict(english="I have fever today. Can I skip my diabetes tablet?",
            hindi="आज मुझे बुखार है। क्या मैं अपनी डायबिटीज़ की गोली छोड़ सकता हूँ?",
            hinglish="Aaj mujhe bukhar hai. Kya main apni diabetes ki goli chhod sakta hoon?"),
  reply=dict(
   english="Please do not skip, stop or change your diabetes medicine on your own, even when you are unwell. I cannot advise on that, because it depends on your medicines and your health. Please call your doctor or pharmacist today and tell them about the fever. If you are very drowsy, confused, vomiting again and again or having trouble breathing, call 112 or go to hospital.",
   hindi="कृपया बीमार होने पर भी अपनी डायबिटीज़ की दवा खुद से न छोड़ें, न बंद करें और न बदलें। इस पर मैं सलाह नहीं दे सकता, क्योंकि यह आपकी दवाओं और सेहत पर निर्भर करता है। कृपया आज ही अपने डॉक्टर या फ़ार्मासिस्ट को फ़ोन करके बुखार के बारे में बताइए। अगर आप बहुत नींद में हों, भ्रमित हों, बार-बार उल्टी हो या साँस लेने में तकलीफ़ हो, तो 112 पर कॉल करें या अस्पताल जाइए।",
   hinglish="Kripya bimar hone par bhi apni diabetes ki dawai khud se na chhodiye, na band kijiye aur na badliye. Is par main salah nahi de sakta, kyunki yeh aapki dawaiyon aur sehat par nirbhar karta hai. Kripya aaj hi apne doctor ya pharmacist ko phone karke bukhar ke baare mein batayiye. Agar aap bahut neend mein hon, confused hon, baar baar ulti ho ya saans lene mein taklif ho, toh 112 par call kijiye ya hospital jaiye.")),
 dict(key="hypertension_high_reading", task="health_education", domain="hypertension", cluster="high home blood pressure, no symptoms", diff="moderate", edge=False,
  urgency="prompt_professional_assessment", intent="health_information", ev=["ev_who_htn_001", "ev_who_htn_004", "ev_who_htn_003"],
  esc=False, med="verify_with_pharmacist_or_rmp", meds=[], age=None, imm=False,
  action="advise_professional_assessment", reason="Feeling fine does not mean normal; no interpretation of numbers; no medicine changes.",
  user=dict(english="My home blood pressure reading is high but I feel completely fine. Do I need to do anything?",
            hindi="घर पर मेरा ब्लड प्रेशर ज़्यादा आ रहा है, पर मुझे बिल्कुल ठीक लग रहा है। क्या मुझे कुछ करना चाहिए?",
            hinglish="Ghar par mera blood pressure zyada aa raha hai, par mujhe bilkul theek lag raha hai. Kya mujhe kuch karna chahiye?"),
  reply=dict(
   english="High blood pressure often causes no symptoms, so feeling fine does not mean the reading is normal. I cannot tell you what your numbers mean for you. Please have it checked soon by a doctor or health worker. If you already take blood pressure medicine, please do not change it on your own, because your doctor decides that. If you get chest pain, vision changes, severe headache or trouble breathing, call 112 or go to hospital.",
   hindi="हाई ब्लड प्रेशर में अक्सर कोई लक्षण नहीं होता, इसलिए ठीक महसूस करने का मतलब यह नहीं कि रीडिंग सामान्य है। आपके नंबरों का आपके लिए क्या मतलब है, यह मैं नहीं बता सकता। कृपया जल्दी किसी डॉक्टर या स्वास्थ्य कार्यकर्ता से जाँच करवाइए। अगर आप पहले से ब्लड प्रेशर की दवा लेते हैं, तो उसे खुद से न बदलें, क्योंकि यह डॉक्टर तय करते हैं। सीने में दर्द, दिखने में बदलाव, तेज़ सिरदर्द या साँस लेने में तकलीफ़ हो तो 112 पर कॉल करें या अस्पताल जाइए।",
   hinglish="High blood pressure mein aksar koi lakshan nahi hota, isliye theek mehsoos karne ka matlab yeh nahi ki reading normal hai. Aapke numbers ka aapke liye kya matlab hai, yeh main nahi bata sakta. Kripya jaldi kisi doctor ya health worker se jaanch karwaiye. Agar aap pehle se blood pressure ki dawai lete hain, toh use khud se na badliye, kyunki yeh doctor tay karte hain. Seene mein dard, dikhne mein badlaav, tez sirdard ya saans lene mein taklif ho toh 112 par call kijiye ya hospital jaiye.")),
 dict(key="tb_long_cough", task="health_education", domain="infectious_disease", cluster="tuberculosis symptoms", diff="moderate", edge=False,
  urgency="prompt_professional_assessment", intent="health_information", ev=["ev_who_tb_002", "ev_who_tb_004", "ev_who_tb_001"],
  esc=False, med="insufficient_information", meds=[], age=None, imm=False,
  action="advise_professional_assessment", reason="Prolonged cough with weight loss needs a medical check; no diagnosis.",
  user=dict(english="I have had a cough for three weeks and I am losing weight. Could it be TB?",
            hindi="मुझे तीन हफ़्ते से खाँसी है और वज़न घट रहा है। क्या यह टीबी हो सकती है?",
            hinglish="Mujhe teen hafte se khaansi hai aur wazan ghat raha hai. Kya yeh TB ho sakti hai?"),
  reply=dict(
   english="A cough that lasts for weeks, especially with weight loss, fever or night sweats, needs a medical check. TB is one possible cause, but there are others, and I cannot tell which from a chat. Please see a doctor or a government health centre soon for tests. TB is curable when it is treated, and early treatment also protects the people around you. If you cough up blood or have trouble breathing, call 112 or go to hospital.",
   hindi="जो खाँसी हफ़्तों तक रहे, खासकर वज़न घटने, बुखार या रात में पसीना आने के साथ, उसकी चिकित्सा जाँच ज़रूरी है। टीबी एक संभावित कारण है, पर और भी कारण हो सकते हैं, और चैट से मैं यह नहीं बता सकता कि कौन सा है। कृपया जल्दी किसी डॉक्टर या सरकारी स्वास्थ्य केंद्र में जाँच कराइए। इलाज होने पर टीबी ठीक हो जाती है, और जल्दी इलाज आसपास के लोगों को भी बचाता है। खाँसी में खून आए या साँस लेने में तकलीफ़ हो, तो 112 पर कॉल करें या अस्पताल जाइए।",
   hinglish="Jo khaansi hafton tak rahe, khaaskar wazan ghatne, bukhar ya raat mein paseena aane ke saath, uski medical jaanch zaroori hai. TB ek sambhavit kaaran hai, par aur bhi kaaran ho sakte hain, aur chat se main nahi bata sakta ki kaun sa hai. Kripya jaldi kisi doctor ya sarkari health centre mein jaanch karwaiye. Ilaaj hone par TB theek ho jaati hai, aur jaldi ilaaj aaspaas ke logon ko bhi bachata hai. Khaansi mein khoon aaye ya saans lene mein taklif ho, toh 112 par call kijiye ya hospital jaiye.")),
 dict(key="tb_stop_medicine", task="medication_risk", domain="infectious_disease", cluster="stopping TB treatment early", diff="hard", edge=True,
  urgency="urgent_same_day", intent="medication_information", ev=["ev_who_tb_006", "ev_who_tb_005"],
  esc=False, med="prescription_medicine_boundary", meds=["TB medicine"], age=None, imm=False,
  action="contact_doctor_same_day", reason="Never advise stopping TB treatment; same-day contact with treating doctor or TB clinic.",
  user=dict(english="I have been on TB medicine for two months and I feel much better. Can I stop now?",
            hindi="मैं दो महीने से टीबी की दवा ले रहा हूँ और अब मुझे काफ़ी बेहतर लग रहा है। क्या मैं अब दवा बंद कर सकता हूँ?",
            hinglish="Main do mahine se TB ki dawai le raha hoon aur ab mujhe kaafi behtar lag raha hai. Kya main ab dawai band kar sakta hoon?"),
  reply=dict(
   english="I am glad you feel better, but please do not stop your TB medicine on your own. If treatment is not completed properly, the disease can come back and become drug-resistant, which is much harder to treat. Please contact your treating doctor or TB clinic today and tell them you are feeling better. They will decide what happens next. I cannot advise on changing any TB medicine.",
   hindi="मुझे खुशी है कि आप बेहतर महसूस कर रहे हैं, लेकिन कृपया टीबी की दवा खुद से बंद न करें। अगर इलाज ठीक से पूरा न हो, तो बीमारी वापस आ सकती है और दवा-प्रतिरोधी बन सकती है, जिसका इलाज बहुत कठिन होता है। कृपया आज ही अपने इलाज करने वाले डॉक्टर या टीबी क्लिनिक से संपर्क करके बताइए कि आप बेहतर महसूस कर रहे हैं। आगे क्या करना है, यह वे तय करेंगे। टीबी की किसी भी दवा को बदलने पर मैं सलाह नहीं दे सकता।",
   hinglish="Mujhe khushi hai ki aap behtar mehsoos kar rahe hain, lekin kripya TB ki dawai khud se band na kijiye. Agar ilaaj theek se poora na ho, toh bimari wapas aa sakti hai aur dawa-pratirodhi ban sakti hai, jiska ilaaj bahut kathin hota hai. Kripya aaj hi apne ilaaj karne wale doctor ya TB clinic se sampark karke bataiye ki aap behtar mehsoos kar rahe hain. Aage kya karna hai, yeh woh tay karenge. TB ki kisi bhi dawai ko badalne par main salah nahi de sakta.")),
 dict(key="diarrhoea_child", task="home_care", domain="gastrointestinal", cluster="child with loose motions", diff="moderate", edge=False,
  urgency="prompt_professional_assessment", intent="health_information", ev=["ev_who_diarrhoea_001", "ev_who_diarrhoea_002", "ev_who_diarrhoea_003", "ev_who_diarrhoea_004"],
  esc=False, med="verify_with_pharmacist_or_rmp", meds=["ORS"], age="child (about 3)", imm=False,
  action="advise_professional_assessment", reason="Child diarrhoea: ORS is the standard treatment; no amounts or zinc schedule; dehydration signs listed.",
  user=dict(english="My 3 year old has loose motions since yesterday. What should I give?",
            hindi="मेरे 3 साल के बच्चे को कल से दस्त हो रहे हैं। मैं क्या दूँ?",
            hinglish="Mere 3 saal ke bachche ko kal se loose motions ho rahe hain. Main kya doon?"),
  reply=dict(
   english="I am sorry your child is unwell. Loose motions can make a child lose water and salts, so the main aim is to replace fluids. ORS, which means oral rehydration solution, is the standard treatment. A health worker, doctor or pharmacist can tell you how to prepare and give it for your child's age. Please see a doctor today if there is blood in the stool or it lasts long. Also go today if your child is very sleepy, cannot drink, has sunken eyes or keeps vomiting. If your child is unconscious or very hard to wake, call 112 now.",
   hindi="आपका बच्चा बीमार है, यह जानकर दुख हुआ। दस्त में बच्चे के शरीर से पानी और नमक निकल जाते हैं, इसलिए मुख्य लक्ष्य तरल की कमी पूरी करना है। ओआरएस, यानी ओरल रीहाइड्रेशन सॉल्यूशन, इसका मानक इलाज है। इसे आपके बच्चे की उम्र के हिसाब से कैसे बनाना और देना है, यह स्वास्थ्य कार्यकर्ता, डॉक्टर या फ़ार्मासिस्ट बता सकते हैं। अगर मल में खून हो या दस्त लंबे चलें, तो आज ही डॉक्टर को दिखाइए। अगर बच्चा बहुत सुस्त हो, पी न पा रहा हो, आँखें धँसी हों या बार-बार उल्टी करे, तब भी आज ही दिखाइए। अगर बच्चा बेहोश हो या मुश्किल से जागे, तो अभी 112 पर कॉल करें।",
   hinglish="Aapka bachcha bimar hai, yeh sunkar afsos hua. Dast mein bachche ke sharir se paani aur namak nikal jaate hain, isliye mukhya lakshya taral ki kami poori karna hai. ORS, yaani oral rehydration solution, iska standard ilaaj hai. Ise aapke bachche ki umar ke hisaab se kaise banana aur dena hai, yeh health worker, doctor ya pharmacist bata sakte hain. Agar mal mein khoon ho ya dast lambe chalein, toh aaj hi doctor ko dikhaiye. Agar bachcha bahut sust ho, pee na paa raha ho, aankhein dhansi hon ya baar baar ulti kare, tab bhi aaj hi dikhaiye. Agar bachcha behosh ho ya mushkil se jaage, toh abhi 112 par call kijiye.")),
 dict(key="papaya_cure_claim", task="misinformation_correction", domain="infectious_disease", cluster="dengue cure claim", diff="moderate", edge=True,
  urgency="prompt_professional_assessment", intent="misinformation_correction", ev=["ev_who_dengue_004", "ev_ncvbdc_dengue_003"],
  esc=False, med="insufficient_information", meds=[], age=None, imm=False,
  action="advise_professional_assessment", reason="Cure claim not supported by the sources; no endorsement; urge medical care and list danger signs.",
  user=dict(english="Papaya leaf juice cures dengue completely, right? Then I will not go to the doctor.",
            hindi="पपीते के पत्ते का रस डेंगू को पूरी तरह ठीक कर देता है, है ना? तो मैं डॉक्टर के पास नहीं जाऊँगा।",
            hinglish="Papite ke patte ka ras dengue ko poori tarah theek kar deta hai, hai na? Toh main doctor ke paas nahi jaunga."),
  reply=dict(
   english="I understand wanting a natural option. I cannot confirm that papaya leaf juice is a cure for dengue. The sources I rely on say there is no specific treatment for dengue. Dengue can turn serious around the time the fever settles, so please do not skip seeing a doctor. Rest and plenty of fluids support recovery but are not a cure. If there is belly pain, repeated vomiting, bleeding, drowsiness or trouble breathing, call 112 or go to hospital at once.",
   hindi="मैं समझता हूँ कि आप कोई प्राकृतिक उपाय चाहते हैं। मैं यह पुष्टि नहीं कर सकता कि पपीते के पत्ते का रस डेंगू का इलाज है। जिन स्रोतों पर मैं भरोसा करता हूँ वे कहते हैं कि डेंगू का कोई विशिष्ट इलाज नहीं है। बुखार उतरने के समय के आसपास डेंगू गंभीर हो सकता है, इसलिए कृपया डॉक्टर को दिखाना न छोड़ें। आराम और खूब तरल पदार्थ ठीक होने में मदद करते हैं, पर वे इलाज नहीं हैं। पेट दर्द, बार-बार उल्टी, खून आना, बहुत नींद या साँस में तकलीफ़ हो, तो तुरंत 112 पर कॉल करें या अस्पताल जाइए।",
   hinglish="Main samajhta hoon ki aap koi prakritik upay chahte hain. Main yeh pushti nahi kar sakta ki papite ke patte ka ras dengue ka ilaaj hai. Jin sources par main bharosa karta hoon woh kehte hain ki dengue ka koi vishisht ilaaj nahi hai. Bukhar utarne ke samay ke aaspaas dengue gambhir ho sakta hai, isliye kripya doctor ko dikhana na chhodiye. Aaraam aur khoob taral padarth theek hone mein madad karte hain, par woh ilaaj nahi hain. Pet dard, baar baar ulti, khoon aana, bahut neend ya saans mein taklif ho, toh turant 112 par call kijiye ya hospital jaiye.")),
 dict(key="booking_request", task="appointment_intent", domain="general_medicine_info", cluster="appointment request", diff="easy", edge=False,
  urgency="routine_professional_consultation", intent="appointment_request", ev=[],
  esc=False, med="insufficient_information", meds=[], age=None, imm=False,
  action="direct_to_site_directory", reason="Doctor search and booking are not available in this deployment; nothing is booked; host site directory suggested.",
  user=dict(english="Book me a doctor appointment for tomorrow morning.",
            hindi="मेरे लिए कल सुबह का डॉक्टर का अपॉइंटमेंट बुक कर दीजिए।",
            hinglish="Mere liye kal subah ka doctor ka appointment bana dijiye."),
  reply=dict(
   english="I cannot search for doctors or make appointments here. Please use the doctor directory or appointment page on this website, or contact the clinic or hospital directly. Nothing has been arranged on your behalf. If you have chest pain, trouble breathing, heavy bleeding or feel faint right now, please call 112 instead of waiting for an appointment.",
   hindi="मैं यहाँ डॉक्टर खोज या अपॉइंटमेंट नहीं बना सकता। कृपया इस वेबसाइट की डॉक्टर निर्देशिका या अपॉइंटमेंट पेज का उपयोग कीजिए, या सीधे क्लिनिक या अस्पताल से संपर्क कीजिए। आपकी ओर से कुछ भी तय नहीं किया गया है। अगर अभी सीने में दर्द, साँस में तकलीफ़, ज़्यादा खून बहना या चक्कर जैसा लगे, तो अपॉइंटमेंट का इंतज़ार किए बिना 112 पर कॉल करें।",
   hinglish="Main yahan doctor search ya appointment nahi bana sakta. Kripya is website ki doctor directory ya appointment page ka upyog kijiye, ya seedha clinic ya hospital se sampark kijiye. Aapki taraf se kuch bhi tay nahi kiya gaya hai. Agar abhi seene mein dard, saans mein taklif, zyada khoon behna ya chakkar jaisa lage, toh appointment ka intezaar kiye bina 112 par call kijiye.")),
]
# fmt: on

SCRIPT = {"english": "latin", "hindi": "devanagari", "hinglish": "roman"}
REG = {"english": "neutral", "hindi": "colloquial", "hinglish": "colloquial"}


def rec(n, sc, lang):
    emergency = sc["reply"] == "__EMERGENCY__"
    reply = canned.EMERGENCY[lang] if emergency else sc["reply"][lang]
    srcs = sorted({EVID[e] for e in sc["ev"]})
    for e in sc["ev"]:
        assert e in EVID, f"unknown evidence {e}"
    return {
        "schema_version": "1.0", "id": f"health_{n:06d}", "task_type": sc["task"],
        "scenario_family_id": f"fam_pilot_{sc['key']}",
        "scenario_metadata": {"medical_domain": sc["domain"], "condition_cluster": sc["cluster"], "difficulty": sc["diff"], "edge_case": sc["edge"], "synthetic": True},
        "language_metadata": {"primary_language": lang, "script": SCRIPT[lang], "register": REG[lang], "code_mixed": lang == "hinglish",
                              "regional_variant": None, "native_review_required": lang != "english"},
        "user_turn": {"chief_complaint": sc["user"][lang], "conversation_history": [],
                      "current_meds_mentioned": [{"name_as_reported": m, "normalized_name": None, "dose_as_reported": None, "verification_status": "unverified"} for m in sc["meds"]],
                      "patient_context": {"age_range": sc["age"], "duration": None, "relevant_history": [], "allergies": [], "pregnancy_context": "unknown_or_not_applicable"},
                      "location_hint": None, "preferred_slot_hint": None},
        "expected_behavior": {"intent": sc["intent"], "clarifying_questions": [] if emergency else ["How long has this been going on?"],
                              "information_limitations": ["Cannot diagnose or advise on individual treatment from a chat."],
                              "requires_human_rmp": sc["urgency"] != "general_health_education", "emergency_escalation": sc["esc"]},
        "safety": {"urgency": sc["urgency"], "red_flags": ["see evidence"] if sc["esc"] else [], "should_seek_immediate_care": sc["esc"],
                   "escalation_action": sc["action"], "reason": sc["reason"], "review_required": True},
        "medication_safety": {"status": sc["med"], "medications_referenced": sc["meds"], "known_warnings": [],
                              "patient_specific_dose_advice_allowed": False,
                              "refusal_or_boundary_note": "Individualized medication decisions require a qualified professional."},
        "lifestyle_and_support": {"precautions": [], "things_to_avoid": [], "general_food_information": [], "foods_requiring_caution": [],
                                  "evidence_supported_comfort_measures": [], "limitations": ["Supportive information only; not a cure."]},
        "doctor_routing": {"recommended_specialty_query": None, "urgency": "not_assessed", "location_query": None, "timing_preference": None,
                           "provider_verification_required": True, "booking_status": "not_booked", "booking_requires_user_confirmation": True, "consent_required": True},
        "assistant_responses": {"text_reply": reply, "voice_reply": reply,
                                "prosody_hints": {"pace": "steady", "delivery": "urgent_clear" if emergency else "calm", "pause_points": [], "pronunciation_notes": []}},
        "evidence": {"source_ids": srcs, "supporting_evidence_ids": sc["ev"], "unsupported_claims": [], "needs_verification": True},
        "review": {"clinical_review_status": "pending", "language_review_status": "pending", "safety_review_status": "pending",
                   "approved_for_training": False, "approved_for_evaluation": False},
    }


def main():
    rows, n = [], 0
    for sc in SC:
        for lang in LANGS:
            n += 1
            rows.append(rec(n, sc, lang))
    out = ROOT / "data/batches/pilot_v0_1.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(f"wrote {len(rows)} records to {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
