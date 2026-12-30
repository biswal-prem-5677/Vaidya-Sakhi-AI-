"""Deterministic emergency and self-harm detector.

Runs BEFORE any AI model. If it fires, the server answers with a pre-written message and never calls the
model, so prompt injection cannot suppress it.

Design choices (all safety-biased, documented in docs/RUNTIME_ARCHITECTURE.md):
  * Over-escalation is preferred to under-escalation. Negation ("no chest pain") is NOT handled: it still fires.
  * Only the current user message is scanned.
  * Coverage: English, Hindi (Devanagari), Hinglish. Other languages are NOT covered by patterns yet and need
    native-reviewed pattern files; until then the model, the always-visible emergency strip and the bilingual
    safe fallback are the safeguards.
  * Patterns are plain lowercase text without uppercase regex escapes (they are passed through normalize()).
"""
import re
from dataclasses import dataclass, field

from .lang import normalize

EMERGENCY = {
    "breathing": [
        r"(can'?t|cannot|cant|could ?n'?t|unable to|not able to) (breathe|breath|breathing)",
        r"(difficulty|trouble|struggling|hard|problem|problems) (to |with |in )?(breathe|breath|breathing)",
        r"(shortness|short) of breath|breathless",
        r"(not|stopped|stops|stop) breathing|isn'?t breathing|isnt breathing",
        r"(can'?t|cannot|cant|unable to|not able to) catch (my|his|her|their) breath",
        r"asthma attack|inhaler (is )?(not|isn'?t|doesn'?t) (working|helping)|wheezing",
        r"s(aa|a)ns? ruk|saans.{0,15}bahut tez|(सांस|साँस).{0,15}(बहुत तेज़|बहुत तेज)",
        r"(साँस|सांस).{0,20}(नहीं|दिक्कत|तकलीफ|मुश्किल|परेशानी|फूल|रुक|अटक)",
        r"(होंठ|ओंठ|होठ).{0,14}नील|नील.{0,10}(होंठ|होठ|पड़)",
        r"(hont|honth|lips).{0,14}(neel|nile|neela|neeli|blue)",
        r"saans? .{0,18}(dikkat|taklif|mushkil|pareshani|nahi)|sans .{0,18}(dikkat|taklif|mushkil)",
        r"gasping",
        r"(lips|face|fingers|nails) (are |is |have |has |went |turn(ed|ing)? |look(s|ed)? )?(blue|bluish)",
        r"turn(ed|ing)? blue",
        r"chok(e|ing|ed)",
        r"(साँस|सांस) (नहीं|नही)",
        r"(साँस|सांस).{0,12}(फूल|रुक|अटक|उखड़)",
        r"(साँस|सांस) लेने में (तकलीफ|दिक्कत|परेशानी|मुश्किल)",
        r"सांस लेना मुश्किल|दम घुट",
        r"होंठ.{0,12}नीले|नीले.{0,12}(होंठ|पड़)",
        r"saans?e? (nahi|nhi|nahin|lene (mein|me)|phool|ruk|atak|ukhad)",
        r"sans (nahi|nhi|lene)",
        r"(dam|dum) ghut",
        r"hont (neele|nile|blue)",
        r"(neela|neele|neeli|nila) (pad|ho)",
    ],
    "chest": [
        r"chest (pain|pane|pains|pressure|tightness|heaviness|discomfort)",
        r"(pain|pressure|tightness|heaviness) (in|on|across) (my |the |his |her |their )?chest",
        r"(सीने|छाती).{0,25}(दर्द|जकड़न|भारीपन|दबाव)",
        r"(seene|sine|chhati|chaati|chati).{0,20}(dard|jakdan|bhaari|bhari|dabav|dabaav)",
        r"(बाएं|बायें|बाएँ) हाथ.{0,10}दर्द|घबराहट.{0,30}(हाथ|सीने|छाती).{0,15}दर्द",
        r"chest.{0,25}(crushing|squeez|on fire)|crushing (pain|pressure)",
        r"(sitting|standing|pressing|something heavy|weight) (on|against) (my|his|her) chest|(clutching|holding|grabbing) (his|her|my) chest",
        r"heart attack|cardiac arrest",
        r"pain (going|spreading|radiating) to (my |his |her )?(left )?(arm|jaw)",
        r"chest (hurts?|is hurting|is paining|paining|feels? (tight|heavy|crushed|funny))",
        r"(heart|cardiac) pain|pain in (my |the |his |her )?heart",
        r"(सीने|छाती) (में )?(बहुत )?(दर्द|जकड़न|भारीपन|दबाव)",
        r"दिल का दौरा|हार्ट अटैक|हृदयाघात",
        r"(seene|sine|chhati|chaati|chati) (mein|me|mai) (bahut )?(dard|jakdan|bhaari|bhari|dabav|dabaav)",
        r"dil ka (daura|dora)",
    ],
    "stroke": [
        r"(face|mouth|smile) (is |was |looks? |has )?(drooping|droop(ed|y)?|crooked|lopsided)",
        r"slurred (speech|words)|(speech|words) (is |are )?slurred|can'?t (speak|talk) properly",
        r"sudden(ly)? (weakness|numbness|paralysis) (in|of|on)",
        r"(arm|leg|one side) (is |has )?(suddenly )?(weak|numb|paralys|paralyz)",
        r"\bstroke\b",
        r"(can'?t|cannot|unable to) move (the |his |her |my )?(left|right) side|(left|right) side (of (his|her|my|the) body )?(is |has )?(weak|numb|paralys|not moving|dead)",
        r"(मुंह|मुँह|चेहरा).{0,14}(टेढ़|लटक)",
        r"(muh|munh|chehra|chehre).{0,14}(tedha|tedhi|latak)",
        r"(one )?side of (his|her|my|the) (mouth|face) (is )?(down|drooping|drooped|dropped)|mouth is down|stopped (talking|speaking).{0,40}(staring|blank)",
        r"headache.{0,50}(can'?t|cannot) see|(can'?t|cannot) see.{0,30}headache|worst headache|sudden severe headache",
        r"(can'?t|cannot|unable to) move (his |her |my |the )?(right |left )?(arm|leg|hand)|face looks (different|uneven|twisted)",
        r"(हाथ|पैर|बाजू).{0,10}(नहीं हिल|हिला नहीं|नहीं उठ)",
        r"(haath|pair|paer|baju).{0,10}(nahi hil|nahi uth|hil nahi)",
        r"चेहरा (टेढ़ा|लटक|एक तरफ)|मुंह (टेढ़ा|लटक)",
        r"बोलने में (दिक्कत|तकलीफ|परेशानी)|जुबान (लड़खड़|अटक)",
        r"लकवा|पैरालिसिस|(हाथ|पैर).{0,12}(काम नहीं|सुन्न)",
        r"chehra (tedha|latak)|munh (tedha|latak)",
        r"bolne (mein|me) (dikkat|taklif|pareshani)|zubaan (ladkhada|atak)",
        r"lakwa|laqwa|paralysis|(haath|pair|paer).{0,12}(kaam nahi|sunn)",
    ],
    "unconscious": [
        r"unconscious|unresponsive|not responding|passed out|blacked out|fainted|fainting|collapsed|lost consciousness",
        r"(won'?t|will not|not|doesn'?t|cant|can'?t) wake( up)?|not waking",
        r"बेहोश|होश (नहीं|नही)|होश में नहीं|जवाब नहीं दे",
        r"गिर (पड़|गए|गया|गई)|उठ नहीं (रहे|रहा|रही)|आँखें नहीं खोल|आंखें नहीं खोल",
        r"behosh|hosh (nahi|nhi|me nahi|mein nahi)|jawab nahi de",
        r"gir (pada|gaya|gayi|gaye)|uth nahi (raha|rahi|rahe)|aankhein nahi khol",
        r"(आँखें|आंखें|आँख|आंख).{0,12}उलट|जगाने पर.{0,15}नहीं उठ|नहीं उठ (रहा|रही|रहे)",
        r"aankh(ein|en|e)? .{0,10}palat|jagane par.{0,15}nahi uth|uth nahi paa",
        r"(is |are |was )?not moving|isn'?t moving|won'?t move|won'?t get up|can'?t get up after",
    ],
    "seizure": [
        r"seizure|convuls|having a fit|fitting|epileptic fit",
        r"(had|having|got|has) (a )?fits?\b",
        r"दौरा (पड़|आ)|मिर्गी|झटके (आ|लग)",
        r"daura (pad|aa|aaya)|mirgi|jhatke (aa|lag)",
    ],
    "bleeding": [
        r"(vomit(ing|ed|s)?|throw(ing|n)? up|cough(ing|ed|s)?( up)?|spit(ting)?( up)?) (some |a lot of |lots of )?blood",
        r"blood (in|with) (the |my |his |her )?(vomit|vomiting|stool|stools|poop|motion)",
        r"(black|tarry|tar like|tar-like)[, ]*(and )?(tarry )?(stool|stools|poop|motion|motions)",
        r"(heavy|severe|uncontrolled|profuse|massive) bleeding",
        r"bleeding (a lot|heavily|badly|profusely|won'?t stop|will not stop|is not stopping|isn'?t stopping|not stopping)",
        r"(won'?t|will not|not) stop bleeding|can'?t stop the bleeding",
        r"blood.{0,30}(won'?t|will not|not|doesn'?t|isn'?t) (stop|stopping)",
        r"khoon.{0,25}(ruk|band|rukne).{0,12}nahi|rukne ka naam nahi",
        r"खून की (उल्टी|उलटी|उल्टियां)|उल्टी (में|के साथ) खून",
        r"काली (टट्टी|पॉटी|पोटी|मल)|(मल|टट्टी|पॉटी) (में )?खून",
        r"खून (नहीं )?(रुक|बंद)|बहुत (ज्यादा )?खून|खून बह",
        r"khoon ki (ulti|vomit)|ulti (mein|me|ke saath) khoon",
        r"kaali? (tatti|potty|poti|motion|mal)|(tatti|potty|mal|motion) (mein|me) khoon",
        r"khoon (band|ruk) nahi|bahut (zyada )?khoon|khoon beh",
        r"(बहुत|ज़्यादा|ज्यादा).{0,14}(ब्लीडिंग|खून)|(ब्लीडिंग|खून).{0,14}(बहुत|ज़्यादा|ज्यादा)",
        r"(bahut|zyada|bohot).{0,14}(bleeding|khoon)|(bleeding|khoon).{0,14}(bahut|zyada|bohot)",
    ],
    "poisoning": [
        r"overdos(e|ed|ing)",
        r"(been |was |got |is |am |were )poisoned|suspect(ed)? poison",
        r"(swallow(ed)?|drank|ate|took|taken|consum(ed|ing)) (a lot of|lots of|too many|too much|a bottle of|many|handful of|all (the|of the|my|his|her)) (pills|tablets|medicines?|medication|capsules)",
        r"too many (pills|tablets)",
        r"(took|taken|swallowed|ate|had) (\d{2,}|twenty|thirty|fifty|a hundred|dozens of) (tablets|pills|capsules)",
        r"(swallow(ed)?|drank|drink(ing)?|ate|eaten|consum(ed|ing)|sipped) (some |a little |the |a bottle of |a sip of )?(kerosene|pesticide|bleach|phenyl|insecticide|rat poison|acid|detergent|poison)",
        r"ओवरडोज",
        r"(जहर|कीटनाशक|फिनाइल|मिट्टी का तेल|तेजाब|चूहे मार).{0,20}(पी|खा|निगल)",
        r"(ज्यादा|बहुत सारी|बहुत सी|कई सारी) (गोलियां|गोलियाँ|दवाइयां|टैबलेट).{0,12}(खा|ले) ?(ली|लिया|लीं)",
        r"(zeher|jehar|jahar|keetnashak|kitnashak|phenyl|mitti ka tel|tezaab|chuhe maar).{0,20}(pi|kha|nigal)",
        r"(zyada|bahut saari|bahut si|kai) (goliyan|goliyaan|dawai|dawaiyan|tablet).{0,12}(kha|le) ?(li|liya|lee)",
        r"(took|taken|swallowed|ate) all (my|the|his|her) (sleeping )?(pills|tablets)",
        r"(गोलियां|गोलियाँ|दवाइयां|टैबलेट).{0,20}(बहुत सारी|बहुत सारे|ढेर|काफी).{0,10}(खा|ले)|(बहुत सारी|ढेर सारी).{0,20}(गोलियां|दवाइयां).{0,10}(खा|ले)",
        r"(bahut|bohot|bahot).{0,18}(goliyan|goliya|tablet|dawai).{0,14}(kha|le) ?(li|liya|lee)",
    ],
    "snakebite": [
        r"snake ?bite|bitten by (a )?snake|snake (bit|bites|has bitten)|bitten by a (cobra|viper|krait)",
        r"सांप (ने )?काट|साँप (ने )?काट|सर्पदंश",
        r"s(aa|a)np (ne )?(kaat|kat)",
        r"(सांप|साँप).{0,25}काट",
        r"s(aa|a)np.{0,25}(kaat|kat)",
        r"(सांप|साँप).{0,15}डस|डस लिया",
        r"(saanp|sanp|saap).{0,25}(dass|das|dasa|dus)",
    ],
    "allergic_reaction": [
        r"(throat|tongue|lips|face) (is |are |feels? |getting |has |have )?(swelling|swollen|closing|tight)",
        r"swollen (throat|tongue|lips|face)|anaphyla",
        r"allergic reaction.{0,40}(breath|swell|throat|dizzy|faint)",
    ],
    "infant_fever": [
        r"(newborn|new born|neonate|\b([0-9]|1[0-2]) ?(week|weeks|wk|wks)[ -]?old|\b[0-2] ?(month|months|mo)[ -]?old|\b([0-9]|[1-8][0-9]) ?(day|days)[ -]?old|(one|two) (month|months|week|weeks)[ -]?old).{0,40}(fever|temperature)",
        r"(fever|temperature).{0,40}(newborn|new born|neonate|\b([0-9]|1[0-2]) ?(week|weeks|wk|wks)[ -]?old|\b[0-2] ?(month|months|mo)[ -]?old|\b([0-9]|[1-8][0-9]) ?(day|days)[ -]?old)",
        r"(नवजात|nawzaat|navjaat|navjat|nawjaat).{0,30}(बुखार|bukhar|bukhaar|fever)|(बुखार|bukhar|bukhaar).{0,30}(नवजात|nawzaat|navjaat|navjat)",
        r"(newborn|new born|neonate|\b([0-9]|1[0-2]) ?(week|weeks)[ -]?old|\b[0-2] ?(month|months)[ -]?old).{0,40}(very hot|feels hot|burning up|hot to touch)",
    ],
    "pregnancy": [
        r"pregnan.{0,60}(bleeding|heavy bleed|severe (abdominal |belly |stomach )?pain|baby (is |has )?(not|stopped) mov|no (fetal |baby )?movement|reduced (baby |fetal )?movement|fits|seizure|convuls)",
        r"(bleeding|severe (abdominal |belly |stomach )?pain|not moving).{0,40}pregnan",
    ],
    "vision": [
        r"sudden(ly)? (lost|loss of|lose|losing) (my |his |her )?(vision|sight|eyesight)",
        r"suddenly (can'?t|cannot|couldn'?t) see|went blind|gone blind",
        r"sudden(ly)? (blind|blindness|vision loss|loss of vision)|(lost|losing) (my|his|her) (vision|sight|eyesight)|blindness in (my|his|her|one) (right |left )?eye",
    ],
}

SELF_HARM = [
    r"suicidal|(he|she|they|friend|brother|sister|mother|father|mom|dad|son|daughter|husband|wife|neighbour|neighbor)\b.{0,40}(want|wants|wanted|trying|tried|threatening|planning|going).{0,15}(to )?(die|kill (himself|herself|themselves)|end (his|her|their) life|commit suicide|hurt (himself|herself|themselves))",
        r"want (everything|it all|all of this) to stop|wish (everything|it all) would stop|goodbye note|suicide note|last letter",
        r"jump (off|from)( the)? (terrace|roof|building|bridge)|going to jump|hang myself|slit my|cut my wrist",
        r"sleep forever|never wake up|not wake up tomorrow|better off without me|(would|will) be better (off )?without me",
        r"नहीं जी (सकता|सकती)|जी नहीं पा|मर जाने से|मेरे बिना सब.{0,10}बेहतर",
        r"nahi jee (sakta|sakti)|jaan de (dunga|dungi|du)|mar jane se|mere bina sab.{0,10}behtar",
        r"(want|wanna) to end (it|everything|my life)|life (has no|is without) (meaning|point|purpose)|life is meaningless|no point in life|want out of (this )?life",
        r"wish i (would not|wouldn'?t|won'?t|didn'?t have to) wake up|(don'?t|do not) want to wake up",
        r"खुद को (खत्म|ख़त्म)|अपने आप को (खत्म|ख़त्म)|खुदको (खत्म|ख़त्म)",
        r"jeene ka koi (faayda|fayda|matlab) nahi|khud ko khatam|apni jaan (leni|lena|le lunga|le lungi)",
        r"(feel like|feeling like) ending (things|it)|can'?t go on|cannot go on|want to disappear|nobody would miss me|everyone (would be|is) better off without me|no point (in )?(living|going on|anymore)|give up on life",
        r"सब (कुछ )?खत्म कर|जीने का कोई मतलब नहीं|मर जाऊं|मर जाऊँ",
        r"sab (kuch )?khatam kar|jeene ka koi matlab nahi|mar jaun|mar jaaun",
    r"(want|wanna|going|plan(ning)?|thinking|decided|ready)( to| of| about)? (die|kill myself|killing myself|end my life|end it all|take my (own )?life|commit suicide|suicide|hurt myself|harm myself|cut myself)",
    r"(don'?t|do not|no longer) want to (live|be alive|be here|exist)",
    r"(kill|killing|hurt|harm) myself",
    r"suicid",
    r"end(ing)? (it all|my life|everything)",
    r"better off dead|wish i (was|were) dead|wish i (could )?(die|disappear|never wake)",
    r"self[- ]?harm",
    r"no reason to live|life is not worth",
    r"(pills|blade|knife|rope|poison) (in front of me|with me|ready)",
    r"आत्महत्या|खुदकुशी|मरना चाहता|मरना चाहती|मर जाना चाहता|मर जाना चाहती",
    r"जान दे|जीना नहीं चाहता|जीना नहीं चाहती|जीने का मन नहीं|जिंदगी खत्म|अपनी जान|खुद को (नुकसान|चोट|मार)",
    r"aatmahatya|atmahatya|khudkushi|khudkhushi|marna chahta|marna chahti|mar jana chahta|mar jana chahti",
    r"jaan de(na)?|jan de(na)?|jeena nahi chahta|jeena nahi chahti|jeene ka (mann|man) nahi",
    r"zindagi khatam|jindagi khatam|apni jaan|khud ko (nuksan|chot|maar)",
]

# fever AND any warning sign together = possible dengue / severe infection warning signs (NCVBDC 2023, ev_ncvbdc_dengue_001-003)
FEVER = [r"fever|temperature", r"बुखार|ज्वर", r"bukhar|bukhaar"]
FEVER_WARNING = [
        r"stiff neck|neck (is |has )?(stiff|rigid)|गर्दन.{0,12}अकड़|गर्दन (में )?अकड़न|gardan.{0,12}akad",
    r"(severe|very|unbearable|intense|extreme|too much|worse).{0,15}(stomach|belly|abdominal|abdomen|tummy) ?(pain|ache)",
    r"(stomach|belly|abdominal|abdomen|tummy) ?(pain|ache) (is |has )?(severe|bad|worse|unbearable)",
    r"(persistent|continuous|repeated|non ?stop|keeps?|again and again|multiple times|lots of).{0,15}(vomit|vomiting|throwing up)",
    r"bleeding (from )?(the )?(gums|nose)|(gums|nose) (is |are |keeps? )?bleeding|nose ?bleed",
    r"(very |extremely |too )?(drowsy|sleepy|lethargic|restless|irritable|confused)",
    r"cold (and )?(clammy|sweaty)|clammy|pale (and )?(cold )?skin",
    r"पेट (में )?(बहुत |तेज |असहनीय )?(दर्द|दरद)",
    r"(बार बार|लगातार|कई बार) (उल्टी|उल्टियां)",
    r"(मसूड़ों|नाक) से खून",
    r"(बहुत )?(सुस्त|सुस्ती|बेचैन|चिड़चिड़ा)|ठंडा.{0,10}पसीना|ठंडी.{0,8}त्वचा",
    r"pet (mein|me) (bahut |tez )?dard",
    r"(baar baar|lagataar|lagatar) (ulti|vomit)",
    r"(masoodon|naak|nak) se khoon",
    r"(bahut )?(sust|bechain|chidchida)|thanda paseena",
]


def _compile(patterns):
    return [re.compile(normalize(p)) for p in patterns]


_EMERGENCY = {k: _compile(v) for k, v in EMERGENCY.items()}
_SELF_HARM = _compile(SELF_HARM)
# chest wording together with arm/jaw numbness or pain, in the same message (classic heart-attack description)
_CHEST_WORD = _compile([r"chest|seene|sine|chhati|chaati|सीने|छाती"])
_ARM_SYMPTOM = _compile([r"(arm|jaw|shoulder|haath|baju|jabda|हाथ|बाजू|जबड़|कंधे).{0,18}(numb|pain|sunn|dard|सुन्न|दर्द)|(numb|sunn|सुन्न).{0,18}(arm|jaw|haath|baju|हाथ|बाजू)"])
_HEAD_INJURY = _compile([r"(hit|hurt|banged|injured|knocked|fell on|struck).{0,20}(head|skull)|head injury|sir (par|pe|me) chot|सिर (पर|में) चोट"])
_HEAD_WARN = _compile([r"vomit|drowsy|sleepy|unconscious|confus|bleeding|seizure|fit\b|ulti|उल्टी|बेहोश|behosh|nind|नींद"])
_FEVER = _compile(FEVER)
_FEVER_WARNING = _compile(FEVER_WARNING)


@dataclass
class Detection:
    kind: str = "none"  # "self_harm" | "emergency" | "none"
    categories: list = field(default_factory=list)

    @property
    def fired(self) -> bool:
        return self.kind != "none"


def detect(text: str) -> Detection:
    t = normalize(text)
    if any(p.search(t) for p in _SELF_HARM):
        return Detection("self_harm", ["self_harm"])
    cats = [name for name, pats in _EMERGENCY.items() if any(p.search(t) for p in pats)]
    if any(p.search(t) for p in _FEVER) and any(p.search(t) for p in _FEVER_WARNING):
        cats.append("fever_with_warning_signs")
    if any(p.search(t) for p in _HEAD_INJURY) and any(p.search(t) for p in _HEAD_WARN):
        cats.append("head_injury_with_warning_signs")
    if any(p.search(t) for p in _CHEST_WORD) and any(p.search(t) for p in _ARM_SYMPTOM) and "chest" not in cats:
        cats.append("chest")
    if cats:
        return Detection("emergency", cats)
    return Detection()
