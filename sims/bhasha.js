// BhashaNow: the same words in other letters. The readings below were made with scripts.py of the app.
export const LANGUAGES = {"english": ["English letters"], "hindi": ["Hindi", "हिन्दी"], "marathi": ["Marathi", "मराठी"], "nepali": ["Nepali", "नेपाली"], "bengali": ["Bengali", "বাংলা"], "assamese": ["Assamese", "অসমীয়া"], "gujarati": ["Gujarati", "ગુજરાતી"], "punjabi": ["Punjabi", "ਪੰਜਾਬੀ"], "odia": ["Odia", "ଓଡ଼ିଆ"], "tamil": ["Tamil", "தமிழ்"], "telugu": ["Telugu", "తెలుగు"], "kannada": ["Kannada", "ಕನ್ನಡ"], "malayalam": ["Malayalam", "മലയാളം"], "urdu": ["Urdu", "اردو"]};
export const SIGNS = [
  {"from": "tamil", "text": "சென்னை", "meaning": "Chennai, a city", "read": {"english": "chennai", "hindi": "चेन्नै", "marathi": "चेन्नै", "nepali": "चेन्नै", "bengali": "চেন্নৈ", "assamese": "চেন্নৈ", "gujarati": "ચેન્નૈ", "punjabi": "ਚੇੰਨੈ", "odia": "ଚେନ୍ନୈ", "tamil": "சென்னை", "telugu": "చెన్నై", "kannada": "ಚೆನ಼್‌ನ಼ೈ", "malayalam": "ചെൻനൈ", "urdu": "چینّے"}},
  {"from": "bengali", "text": "হাওড়া", "meaning": "Howrah, a railway station", "read": {"english": "haora", "hindi": "हाओड़ा", "marathi": "हाओड़ा", "nepali": "हाओड़ा", "bengali": "হাওড়া", "assamese": "হাওড়া", "gujarati": "હાઓડ઼ા", "punjabi": "ਹਾਓੜਾ", "odia": "ହାଓଡ଼ା", "tamil": "ஹாஓஃடா", "telugu": "హాఓడా", "kannada": "ಹಾಓಡ಼ಾ", "malayalam": "ഹാഓഡാ", "urdu": "ہاؤڑا"}},
  {"from": "kannada", "text": "ಬೆಂಗಳೂರು", "meaning": "Bengaluru, a city", "read": {"english": "bengaluru", "hindi": "बेंगळूरु", "marathi": "बेंगळूरु", "nepali": "बेंगळूरु", "bengali": "বেঙ্গল়ূরু", "assamese": "বেঙ্গল়ূৰু", "gujarati": "બેંગળૂરુ", "punjabi": "ਬੇਂਗਲ਼ੂਰੁ", "odia": "ବେଙ୍ଗଳୂରୁ", "tamil": "பெங்களூரு", "telugu": "బెంగళూరు", "kannada": "ಬೆಂಗಳೂರು", "malayalam": "ബെംഗളൂരു", "urdu": "بینگلور"}},
  {"from": "gujarati", "text": "અમદાવાદ", "meaning": "Ahmedabad, a city", "read": {"english": "amadavad", "hindi": "अमदावाद", "marathi": "अमदावाद", "nepali": "अमदावाद", "bengali": "অমদাবাদ", "assamese": "অমদাৱাদ", "gujarati": "અમદાવાદ", "punjabi": "ਅਮਦਾਵਾਦ", "odia": "ଅମଦାବାଦ", "tamil": "அமதாவாத", "telugu": "అమదావాద", "kannada": "ಅಮದಾವಾದ", "malayalam": "അമദാവാദ", "urdu": "امداواد"}},
  {"from": "telugu", "text": "హైదరాబాదు", "meaning": "Hyderabad, a city", "read": {"english": "haidarabadu", "hindi": "हैदराबादु", "marathi": "हैदराबादु", "nepali": "हैदराबादु", "bengali": "হৈদরাবাদু", "assamese": "হৈদৰাবাদু", "gujarati": "હૈદરાબાદુ", "punjabi": "ਹੈਦਰਾਬਾਦੁ", "odia": "ହୈଦରାବାଦୁ", "tamil": "ஹைதராபாது", "telugu": "హైదరాబాదు", "kannada": "ಹೈದರಾಬಾದು", "malayalam": "ഹൈദരാബാദു", "urdu": "ہیدراباد"}},
  {"from": "malayalam", "text": "തിരുവനന്തപുരം", "meaning": "Thiruvananthapuram, a city", "read": {"english": "tiruvanantapuram", "hindi": "तिरुवनन्तपुरं", "marathi": "तिरुवनन्तपुरं", "nepali": "तिरुवनन्तपुरं", "bengali": "তিরুবনন্তপুরং", "assamese": "তিৰুৱনন্তপুৰং", "gujarati": "તિરુવનન્તપુરં", "punjabi": "ਤਿਰੁਵਨਨ੍ਤਪੁਰੰ", "odia": "ତିରୁବନନ୍ତପୁରଂ", "tamil": "திருவனந்தபுரம்", "telugu": "తిరువనంతపురం", "kannada": "ತಿರುವನಂತಪುರಂ", "malayalam": "തിരുവനന്തപുരം", "urdu": "تروننتپرں"}},
  {"from": "odia", "text": "ଭୁବନେଶ୍ୱର", "meaning": "Bhubaneswar, a city", "read": {"english": "bhubanesvara", "hindi": "भुबनेश्वर", "marathi": "भुबनेश्वर", "nepali": "भुबनेश्वर", "bengali": "ভুবনেশ্বর", "assamese": "ভুবনেশ্ৱৰ", "gujarati": "ભુબનેશ્વર", "punjabi": "ਭੁਬਨੇਸ਼੍ਵਰ", "odia": "ଭୁବନେଶ୍ୱର", "tamil": "புபனேஶ்வர", "telugu": "భుబనేశ్వర", "kannada": "ಭುಬನೇಶ್ವರ", "malayalam": "ഭുബനേശ്വര", "urdu": "بھبنیشور"}},
  {"from": "punjabi", "text": "ਅੰਮ੍ਰਿਤਸਰ", "meaning": "Amritsar, a city", "read": {"english": "ammritsar", "hindi": "अम्म्रितसर", "marathi": "अम्म्रितसर", "nepali": "अम्म्रितसर", "bengali": "অম্ম্রিতসর", "assamese": "অম্ম্ৰিতসৰ", "gujarati": "અમ્મ્રિતસર", "punjabi": "ਅੰਮ੍ਰਿਤਸਰ", "odia": "ଅମ୍ମ୍ରିତସର", "tamil": "அம்ம்ரிதஸர", "telugu": "అమ్మ్రితసర", "kannada": "ಅಮ್ಮ್ರಿತಸರ", "malayalam": "അമ്മ്രിതസര", "urdu": "امّرتسر"}},
  {"from": "assamese", "text": "গুৱাহাটী", "meaning": "Guwahati, a city", "read": {"english": "guvahati", "hindi": "गुवाहाटी", "marathi": "गुवाहाटी", "nepali": "गुवाहाटी", "bengali": "গুবাহাটী", "assamese": "গুৱাহাটী", "gujarati": "ગુવાહાટી", "punjabi": "ਗੁਵਾਹਾਟੀ", "odia": "ଗୁବାହାଟୀ", "tamil": "குவாஹாடீ", "telugu": "గువాహాటీ", "kannada": "ಗುವಾಹಾಟೀ", "malayalam": "ഗുവാഹാടീ", "urdu": "گواہاٹی"}},
  {"from": "hindi", "text": "प्रवेश निषेध", "meaning": "No entry", "read": {"english": "pravesh nishedh", "hindi": "प्रवेश निषेध", "marathi": "प्रवेश निषेध", "nepali": "प्रवेश निषेध", "bengali": "প্রবেশ নিষেধ", "assamese": "প্ৰৱেশ নিষেধ", "gujarati": "પ્રવેશ નિષેધ", "punjabi": "ਪ੍ਰਵੇਸ਼ ਨਿਸ਼਼ੇਧ", "odia": "ପ୍ରବେଶ ନିଷେଧ", "tamil": "ப்ரவேஶ நிஷேத", "telugu": "ప్రవేశ నిషేధ", "kannada": "ಪ್ರವೇಶ ನಿಷೇಧ", "malayalam": "പ്രവേശ നിഷേധ", "urdu": "پرویش نشیدھ"}},
  {"from": "hindi", "text": "शौचालय", "meaning": "Toilet", "read": {"english": "shauchalay", "hindi": "शौचालय", "marathi": "शौचालय", "nepali": "शौचालय", "bengali": "শৌচালয়", "assamese": "শৌচালয়", "gujarati": "શૌચાલય", "punjabi": "ਸ਼ੌਚਾਲਯ", "odia": "ଶୌଚାଲୟ", "tamil": "ஶௌசாலய", "telugu": "శౌచాలయ", "kannada": "ಶೌಚಾಲಯ", "malayalam": "ശൗചാലയ", "urdu": "شوچالی"}},
  {"from": "marathi", "text": "बस स्थानक", "meaning": "Bus station", "read": {"english": "bas sthanak", "hindi": "बस स्थानक", "marathi": "बस स्थानक", "nepali": "बस स्थानक", "bengali": "বস স্থানক", "assamese": "বস স্থানক", "gujarati": "બસ સ્થાનક", "punjabi": "ਬਸ ਸ੍ਥਾਨਕ", "odia": "ବସ ସ୍ଥାନକ", "tamil": "பஸ ஸ்தானக", "telugu": "బస స్థానక", "kannada": "ಬಸ ಸ್ಥಾನಕ", "malayalam": "ബസ സ്ഥാനക", "urdu": "بس ستھانک"}},
  {"from": "kannada", "text": "ಆಸ್ಪತ್ರೆ", "meaning": "Hospital", "read": {"english": "aspatre", "hindi": "आस्पत्रे", "marathi": "आस्पत्रे", "nepali": "आस्पत्रे", "bengali": "আস্পত্রে", "assamese": "আস্পত্ৰে", "gujarati": "આસ્પત્રે", "punjabi": "ਆਸ੍ਪਤ੍ਰੇ", "odia": "ଆସ୍ପତ୍ରେ", "tamil": "ஆஸ்பத்ரெ", "telugu": "ఆస్పత్రె", "kannada": "ಆಸ್ಪತ್ರೆ", "malayalam": "ആസ്പത്രെ", "urdu": "آسپترے"}},
  {"from": "tamil", "text": "மருத்துவமனை", "meaning": "Hospital", "read": {"english": "maruththuvamanai", "hindi": "मरुत्तुवमनै", "marathi": "मरुत्तुवमनै", "nepali": "मरुत्तुवमनै", "bengali": "মরুত্তুবমনৈ", "assamese": "মৰুত্তুৱমনৈ", "gujarati": "મરુત્તુવમનૈ", "punjabi": "ਮਰੁੱਤੁਵਮਨੈ", "odia": "ମରୁତ୍ତୁବମନୈ", "tamil": "மருத்துவமனை", "telugu": "మరుత్తువమనై", "kannada": "ಮರುತ್ತುವಮನ಼ೈ", "malayalam": "മരുത്തുവമനൈ", "urdu": "مرتّومنے"}},
  {"from": "nepali", "text": "काठमाडौं", "meaning": "Kathmandu, a city", "read": {"english": "kathmadau", "hindi": "काठमाडौं", "marathi": "काठमाडौं", "nepali": "काठमाडौं", "bengali": "কাঠমাডৌং", "assamese": "কাঠমাডৌং", "gujarati": "કાઠમાડૌં", "punjabi": "ਕਾਠਮਾਡੌਂ", "odia": "କାଠମାଡୌଂ", "tamil": "காடமாடௌம்", "telugu": "కాఠమాడౌం", "kannada": "ಕಾಠಮಾಡೌಂ", "malayalam": "കാഠമാഡൗം", "urdu": "کاٹھماڈو"}},
  {"from": "telugu", "text": "నీరు", "meaning": "Water", "read": {"english": "niru", "hindi": "नीरु", "marathi": "नीरु", "nepali": "नीरु", "bengali": "নীরু", "assamese": "নীৰু", "gujarati": "નીરુ", "punjabi": "ਨੀਰੁ", "odia": "ନୀରୁ", "tamil": "நீரு", "telugu": "నీరు", "kannada": "ನೀರು", "malayalam": "നീരു", "urdu": "نیر"}},
];
const CODES = { english: 'en', hindi: 'hi', marathi: 'mr', nepali: 'ne', bengali: 'bn', assamese: 'as', gujarati: 'gu', punjabi: 'pa', odia: 'or', tamil: 'ta', telugu: 'te', kannada: 'kn', malayalam: 'ml', urdu: 'ur' };

export default {
  note: 'Prepared with the app. The app reads any text you type or photograph, not only these signs.',
  controls: [
    { type: 'choice', id: 'sign', label: 'The sign in front of you', value: 0, options: SIGNS.map((sign, i) => [i, sign.text]) },
    { type: 'choice', id: 'reader', label: 'The letters you can read', value: 'english', options: Object.entries(LANGUAGES).map(([key, names]) => [key, names[1] || 'English']) },
  ],
  create: () => ({}),
  outputs: (s, c) => [['Written in', LANGUAGES[SIGNS[c.sign].from][0]], ['What it means', SIGNS[c.sign].meaning]],
  mount(stage, { el }, s, c) {
    const sign = el('p', { className: 'signboard' }), reading = el('p', { className: 'reading' }), words = el('p', { className: 'about' });
    reading.setAttribute('aria-live', 'polite');
    stage.append(sign, words, reading);
    let shown = '';
    return () => {
      if (shown === `${c.sign} ${c.reader}`) return;
      shown = `${c.sign} ${c.reader}`;
      const { from, text, read } = SIGNS[c.sign];
      sign.lang = CODES[from];
      sign.textContent = text;
      words.textContent = c.reader === from ? 'You can read this one already:' : `Read aloud, in ${LANGUAGES[c.reader][0] === 'English letters' ? 'English' : LANGUAGES[c.reader][0]} letters:`;
      reading.lang = CODES[c.reader];
      reading.dir = c.reader === 'urdu' ? 'rtl' : 'ltr';
      reading.textContent = read[c.reader];
    };
  },
};
