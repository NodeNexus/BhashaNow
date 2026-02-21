"""The languages BhashaNow knows, and the conversion between their scripts."""
import re
import warnings

from aksharamukha import transliterate

# key: (label, Aksharamukha script, EasyOCR code or None when pictures are not supported)
LANGUAGES = {
    "english": ("English letters", "RomanColloquial", "en"),
    "hindi": ("Hindi · हिन्दी", "Devanagari", "hi"),
    "marathi": ("Marathi · मराठी", "Devanagari", "hi"),
    "nepali": ("Nepali · नेपाली", "Devanagari", "hi"),
    "bengali": ("Bengali · বাংলা", "Bengali", "bn"),
    "assamese": ("Assamese · অসমীয়া", "Assamese", "bn"),
    "gujarati": ("Gujarati · ગુજરાતી", "Gujarati", None),
    "punjabi": ("Punjabi · ਪੰਜਾਬੀ", "Gurmukhi", None),
    "odia": ("Odia · ଓଡ଼ିଆ", "Oriya", None),
    "tamil": ("Tamil · தமிழ்", "Tamil", None),
    "telugu": ("Telugu · తెలుగు", "Telugu", "te"),
    "kannada": ("Kannada · ಕನ್ನಡ", "Kannada", "kn"),
    "malayalam": ("Malayalam · മലയാളം", "Malayalam", None),
    "urdu": ("Urdu · اردو", "Urdu", None),
}

# Everyday Urdu leaves out its short vowels, so it cannot be converted back reliably.
OUTPUT_ONLY = {"urdu"}

# These languages do not pronounce the "a" that ends most of their written words.
SILENT_FINAL_A = {"hindi", "marathi", "nepali", "bengali", "assamese", "gujarati", "punjabi"}

SCHOLARLY_LATIN = re.compile("[āīūṛṝḷṅñṭḍṇśṣṃḥ]", re.IGNORECASE)
TYPED_LATIN = [("aa", "ā"), ("ee", "ī"), ("ii", "ī"), ("oo", "ū"), ("uu", "ū"), ("chh", "Ch"), ("ch", "c"),
               ("Ch", "ch"), ("sh", "ś"), ("w", "v"), ("f", "ph"), ("q", "k"), ("x", "ks"), ("z", "j")]


# Tamil and its neighbours have a second n, r and l, and a short e and o. Northern scripts can write them only
# with signs that their readers do not know, so the plain letter is easier to read.
NORTHERN_BLOCKS = (0x0900, 0x0980, 0x0A00, 0x0A80, 0x0B00)  # Devanagari, Bengali, Gurmukhi, Gujarati, Odia
NA, RA, LLA, DOT_BELOW = 0x28, 0x30, 0x33, 0x3C             # the same place in each of these Unicode blocks
SIMPLER = {chr(block + letter) + chr(block + DOT_BELOW): chr(block + letter) for block in NORTHERN_BLOCKS for letter in (NA, RA, LLA)}
SIMPLER |= {"\u0929": "न", "\u0931": "र", "\u0934": "ळ", "ऎ": "ए", "ऒ": "ओ", "\u0946": "\u0947", "\u094a": "\u094b"}


class UnknownLanguage(ValueError):
    """The caller asked for a language that is not in LANGUAGES."""


def source_languages():
    return {key: label for key, (label, _, _) in LANGUAGES.items() if key not in OUTPUT_ONLY}


def read_typed_latin(text, target):
    """Turn casual typing such as "dhanyavaad" into the exact notation the library reads."""
    if SCHOLARLY_LATIN.search(text):
        return text
    text = text.lower()
    for typed, exact in TYPED_LATIN:
        text = text.replace(typed, exact)
    if target in SILENT_FINAL_A:
        text = re.sub(r"(?<=[bcdghjklmnprstvyś])\b", "a", text)
    return text


def convert(source, target, text, before=(), after=()):
    with warnings.catch_warnings():
        warnings.simplefilter("error", UserWarning)  # the library only warns when it skips the text
        return transliterate.process(source, target, text, pre_options=list(before), post_options=list(after))


def transliterate_text(text, source, target):
    """Rewrite text in the script of another language. The words stay the same."""
    if source not in LANGUAGES or source in OUTPUT_ONLY:
        raise UnknownLanguage(f"BhashaNow cannot read from: {source}")
    if target not in LANGUAGES:
        raise UnknownLanguage(f"BhashaNow cannot write: {target}")
    source_script, target_script = LANGUAGES[source][1], LANGUAGES[target][1]
    if source_script == target_script:
        return text
    if source == "english":
        text, source_script = read_typed_latin(text, target), "IAST"
    elif target in ("english", "urdu") and source in SILENT_FINAL_A:
        # The rule for dropping the silent "a" is written for Devanagari, so go through it.
        text, source_script = convert(source_script, "Devanagari", text), "Devanagari"
        return convert(source_script, target_script, text, ["RemoveSchwaHindi"], after_options(target))
    text = convert(source_script, target_script, text, after=after_options(target))
    for rare, plain in SIMPLER.items():
        text = text.replace(rare, plain)
    return text


def after_options(target):
    return {"tamil": ["TamilRemoveNumbers", "TamilRemoveApostrophe"], "urdu": ["UrduRemoveShortVowels"]}.get(target, [])
