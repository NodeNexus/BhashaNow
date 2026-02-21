# BhashaNow

Reads Indian signs and texts to you in the letters you know.

**[Try it in your browser](https://nodenexus.github.io/BhashaNow/)**

[![BhashaNow, shown in its browser demo](https://nodenexus.github.io/BhashaNow/preview.png)](https://nodenexus.github.io/BhashaNow/)

## What it does

- Changes the letters and keeps the words, so that a sign in Tamil can be read aloud by someone who knows only Hindi or English letters.
- Handles 14 languages, from Hindi, Bengali and Tamil to Urdu, plus English letters.
- Reads signs from a photo for eight of them, right from the camera of your phone.
- Drops the silent "a" at the end of Hindi or Bengali words, so that the reading sounds right.
- Keeps a map of the places where you scanned something, for your own account only.

## Run it

1. Get the code:
   ```bash
   git clone https://github.com/NodeNexus/BhashaNow.git
   cd BhashaNow
   pip install -r requirements.txt
   python app.py
   ```
2. Open <http://127.0.0.1:5000>.
3. To read photos, also run `pip install -r requirements-ocr.txt`. That is a large download, because it brings PyTorch.

## Settings

Environment variables:

| Setting | Default | What it does |
|---|---|---|
| `SECRET_KEY` | new at every start | Set your own, or everyone is signed out after a restart. |
| `BHASHANOW_DB` | database.db | Where the database is. |
| `COOKIE_SECURE` | off | 1 when the site runs on https. |
| `HOST`, `PORT` | 127.0.0.1, 5000 | Where it listens. |

## How it works

All Indian scripts share the same order of sounds, so a letter can be replaced by its partner in another script. [Aksharamukha](https://github.com/virtualvinodh/aksharamukha) does that part. BhashaNow adds what a traveller needs around it: casual typing such as "dhanyavaad", silent letters, photos and accounts.

For other programs there is `POST /api/transliterate` with `text`, `source` and `target`.

## Tested

68 tests for the scripts, the accounts and the pages. The tests replace the picture reader by a stand-in, so reading real photos was not tested since the rewrite.

```bash
pytest
```

## Good to know

- It does not translate. It helps you to read a name or a word aloud, not to understand it.
- Urdu can be written but not read, because everyday Urdu leaves out the short vowels.
- Photos of Gujarati, Punjabi, Odia, Tamil, Malayalam and Urdu are not supported yet.

## Licence

[MIT](LICENSE)
