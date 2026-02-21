import pytest

from scripts import LANGUAGES, OUTPUT_ONLY, UnknownLanguage, transliterate_text


@pytest.mark.parametrize("text, source, target, expected", [
    ("नई दिल्ली", "hindi", "gujarati", "નઈ દિલ્લી"),
    ("नई दिल्ली", "hindi", "bengali", "নঈ দিল্লী"),
    ("नई दिल्ली", "hindi", "english", "nai dilli"),
    ("नई दिल्ली", "hindi", "urdu", "نئی دلّی"),
    ("भारत", "hindi", "english", "bharat"),
    ("भारत", "hindi", "assamese", "ভাৰত"),
    ("भारत", "hindi", "telugu", "భారత"),
    ("भारत", "hindi", "tamil", "பாரத"),
    ("ঢাকা", "bengali", "english", "dhaka"),
    ("চট্টগ্রাম", "bengali", "english", "chattagram"),
    ("ਪੰਜਾਬ", "punjabi", "hindi", "पंजाब"),
    ("ಬೆಂಗಳೂರು", "kannada", "english", "bengaluru"),
    ("ಬೆಂಗಳೂರು", "kannada", "telugu", "బెంగళూరు"),
    ("namaste", "english", "hindi", "नमस्ते"),
    ("dhanyavaad", "english", "hindi", "धन्यवाद"),
    ("shukriyaa", "english", "marathi", "शुक्रिया"),
    ("मराठी", "marathi", "hindi", "मराठी"),
    ("சென்னை", "tamil", "english", "chennai"),
    ("சென்னை", "tamil", "hindi", "चेन्नै"),
    ("சென்னை", "tamil", "gujarati", "ચેન્નૈ"),
    ("ಆಸ್ಪತ್ರೆ", "kannada", "marathi", "आस्पत्रे"),
    ("হাওড়া", "bengali", "hindi", "हाओ\u095cा"),
    ("തിരുവനന്തപുരം", "malayalam", "tamil", "திருவனந்தபுரம்"),
])
def test_known_spellings(text, source, target, expected):
    assert transliterate_text(text, source, target) == expected


@pytest.mark.parametrize("target", LANGUAGES)
def test_every_target_script_is_real(target):
    """The library returns the text unchanged for a script it does not know. That must never pass."""
    result = transliterate_text("नमस्ते", "hindi", target)
    same_script = LANGUAGES[target][1] == "Devanagari"
    assert (result == "नमस्ते") is same_script


@pytest.mark.parametrize("source, target", [("klingon", "hindi"), ("hindi", "klingon"), *((s, "hindi") for s in OUTPUT_ONLY)])
def test_unknown_languages_are_refused(source, target):
    with pytest.raises(UnknownLanguage):
        transliterate_text("नमस्ते", source, target)
