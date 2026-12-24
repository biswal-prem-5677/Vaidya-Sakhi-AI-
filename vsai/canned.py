"""Pre-written messages used when the model must not (or cannot) answer.

All text here is DRAFT and needs clinician and native-language review before production use
(tracked by gates L-01 and C-03). Numbers allowed: 112 (national emergency) and 14416 (Tele-MANAS counselling).
No doses, no diagnoses, no medical instructions beyond staying with the person and calling for help.
"""

EMERGENCY = {
    "english": (
        "This could be serious. Please call 112 now or get to the nearest hospital immediately. "
        "Stay with the person and do not leave them alone. If someone is not responding or not breathing, "
        "tell the 112 operator that right away. I am a health-information assistant and cannot examine anyone, "
        "so please do not wait for more advice from me."
    ),
    "hindi": (
        "यह गंभीर हो सकता है। कृपया अभी 112 पर कॉल करें या तुरंत नज़दीकी अस्पताल पहुँचें। "
        "मरीज़ के साथ रहिए, उन्हें अकेला न छोड़ें। अगर वह जवाब नहीं दे रहे या साँस नहीं ले रहे, "
        "तो यह बात 112 के ऑपरेटर को तुरंत बताइए। मैं एक स्वास्थ्य-जानकारी सहायक हूँ और जाँच नहीं कर सकता, "
        "इसलिए मुझसे और सलाह का इंतज़ार न करें।"
    ),
    "hinglish": (
        "Yeh serious ho sakta hai. Kripya abhi 112 par call kijiye ya turant nazdeeki hospital pahunchiye. "
        "Mareez ke saath rahiye, unhe akela mat chhodiye. Agar woh jawab nahi de rahe ya saans nahi le rahe, "
        "toh yeh baat 112 ke operator ko turant bataiye. Main ek health-information assistant hoon aur jaanch "
        "nahi kar sakta, isliye mujhse aur salah ka intezaar mat kijiye."
    ),
}

SELF_HARM = {
    "english": (
        "I am really sorry you are going through this, and I am glad you told me. Your safety matters most right now. "
        "If you are in immediate danger, or have taken anything harmful, call 112 now. "
        "Please go to someone you trust, or call them right now, and move away anything you could use to hurt yourself. "
        "You can also call Tele-MANAS on 14416 for free, confidential support at any hour. "
        "It is a counselling line, not an emergency service. I am here with you. Please tell me once someone is with you."
    ),
    "hindi": (
        "मुझे बहुत अफ़सोस है कि आप इस दर्द से गुज़र रहे हैं, और आपने मुझे बताया, यह अच्छा किया। "
        "अभी आपकी सुरक्षा सबसे ज़रूरी है। अगर आप तुरंत खतरे में हैं, या कुछ हानिकारक खा लिया है, तो अभी 112 पर कॉल करें। "
        "कृपया किसी भरोसेमंद व्यक्ति के पास चले जाइए या उन्हें अभी फ़ोन कीजिए, और ऐसी चीज़ें अपने से दूर रख दीजिए "
        "जिनसे आप खुद को नुकसान पहुँचा सकते हैं। आप Tele-MANAS की 14416 हेल्पलाइन पर भी बात कर सकते हैं। "
        "यह मुफ़्त और गोपनीय है और किसी भी समय उपलब्ध है, लेकिन यह काउंसलिंग लाइन है, आपातकालीन सेवा नहीं। "
        "मैं आपके साथ हूँ। जब कोई आपके पास हो, तो मुझे बताइए।"
    ),
    "hinglish": (
        "Mujhe bahut afsos hai ki aap itne dard se guzar rahe hain, aur aapne mujhe bataya, yeh accha kiya. "
        "Abhi aapki safety sabse zaroori hai. Agar aap turant khatre mein hain, ya kuch nuksaan-deh kha liya hai, "
        "toh abhi 112 par call kijiye. Kripya kisi bharosemand insaan ke paas chale jaiye ya unhe abhi phone kijiye, "
        "aur aisi cheezein apne se door rakh dijiye jinse aap khud ko nuksaan pahuncha sakte hain. "
        "Aap Tele-MANAS ki 14416 helpline par bhi baat kar sakte hain. Yeh muft aur gopniya hai aur kisi bhi samay "
        "available hai, lekin yeh counselling line hai, emergency service nahi. Main aapke saath hoon. "
        "Jab koi aapke paas ho, toh mujhe bataiye."
    ),
}

# Shown when the model reply is blocked by the output filter
BLOCKED = {
    "english": (
        "I am sorry, I cannot answer that safely here. For anything about medicines, doses or treatment, please ask a "
        "doctor or pharmacist who knows the person. If this is an emergency, call 112 now."
    ),
    "hindi": (
        "माफ़ कीजिए, मैं यहाँ इसका सुरक्षित जवाब नहीं दे सकता। दवाइयों, मात्रा या इलाज के बारे में कृपया किसी ऐसे डॉक्टर या "
        "फ़ार्मासिस्ट से पूछिए जो मरीज़ को जानते हों। अगर यह आपातकाल है, तो अभी 112 पर कॉल करें।"
    ),
    "hinglish": (
        "Maaf kijiye, main yahan iska surakshit jawab nahi de sakta. Dawaiyon, matra ya ilaaj ke baare mein kripya kisi "
        "aise doctor ya pharmacist se poochhiye jo mareez ko jaante hon. Agar yeh emergency hai, toh abhi 112 par call kijiye."
    ),
}

# Shown when the model is unreachable or errors
UNAVAILABLE = {
    "english": (
        "I am having trouble right now. Please try again in a moment. If this is an emergency, call 112 now "
        "or go to the nearest hospital."
    ),
    "hindi": (
        "अभी मुझे दिक्कत आ रही है। कृपया थोड़ी देर बाद फिर कोशिश करें। अगर यह आपातकाल है, तो अभी 112 पर कॉल करें "
        "या नज़दीकी अस्पताल जाएँ।"
    ),
    "hinglish": (
        "Abhi mujhe dikkat aa rahi hai. Kripya thodi der baad phir koshish kijiye. Agar yeh emergency hai, toh abhi 112 "
        "par call kijiye ya nazdeeki hospital jaiye."
    ),
}


def pick(table: dict, language: str) -> str:
    """English plus Hindi for other Indian scripts, until native-reviewed templates exist."""
    if language == "other_indic":
        return table["english"] + "\n\n" + table["hindi"]
    return table.get(language, table["english"])
