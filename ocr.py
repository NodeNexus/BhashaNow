"""Reads the text in a picture with EasyOCR.

EasyOCR needs PyTorch, which is a large download, so it is optional. Without it
the app still runs and the camera page explains what is missing.
"""
import importlib.util
import io
import threading

from scripts import LANGUAGES

_readers = {}
_lock = threading.Lock()


class BadImage(ValueError):
    """The upload is not a picture we can open."""


def available():
    return importlib.util.find_spec("easyocr") is not None


def supported_languages():
    return [key for key, (_, _, code) in LANGUAGES.items() if code]


def _reader(code):
    """Loading a model takes seconds, so keep each one after its first use."""
    import easyocr

    with _lock:
        if code not in _readers:
            _readers[code] = easyocr.Reader(["en"] if code == "en" else [code, "en"], gpu=False)
        return _readers[code]


def read_text(image_bytes, language):
    import numpy as np
    from PIL import Image, ImageOps, UnidentifiedImageError

    try:
        picture = Image.open(io.BytesIO(image_bytes))
        picture = ImageOps.exif_transpose(picture).convert("RGB")
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as error:
        raise BadImage("That file is not a picture BhashaNow can open.") from error
    picture.thumbnail((2000, 2000))
    lines = _reader(LANGUAGES[language][2]).readtext(np.array(picture), detail=0, paragraph=True)
    return "\n".join(lines).strip()
