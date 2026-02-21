import base64
import re

import pytest

import app as bhashanow
import ocr

PERSON = {"fullName": "Asha", "email": "asha@example.com", "password": "correct horse", "confirmPassword": "correct horse"}


@pytest.fixture
def app(tmp_path):
    return bhashanow.create_app({"TESTING": True, "SECRET_KEY": "test", "DATABASE": str(tmp_path / "test.db")})


@pytest.fixture
def client(app):
    return Browser(app.test_client())


class Browser:
    """A test client that sends the form token, as the real pages do."""

    def __init__(self, client):
        self.client, self.get = client, client.get

    def token(self):
        return re.search(r'name="form-token" content="([^"]+)"', self.get("/text-transliteration").text)[1]

    def post(self, url, data=None, **kwargs):
        return self.client.post(url, data=data, headers={"X-Form-Token": self.token()}, **kwargs)

    def sign_up(self, **changes):
        page = self.post("/create_account", {**PERSON, **changes})
        return re.findall(r"<li>([A-Z0-9-]{14})</li>", page.text)


def scan(client, image=b"picture"):
    return client.post("/process_image", json={"image": base64.b64encode(image).decode(), "langFrom": "hindi", "langTo": "gujarati"})


def test_wrong_password_is_refused(client):
    client.sign_up()
    client.post("/logout")
    assert client.post("/login", {"email": PERSON["email"], "password": "wrong"}).status_code == 401
    assert client.get("/hub").status_code == 302
    assert client.post("/login", {"email": PERSON["email"].upper(), "password": PERSON["password"]}).location == "/hub"
    assert "Namaste, Asha" in client.get("/hub").text


def test_login_stops_after_five_wrong_tries(client):
    client.sign_up()
    client.post("/logout")
    for _ in range(5):
        client.post("/login", {"email": PERSON["email"], "password": "wrong"})
    assert client.post("/login", {"email": PERSON["email"], "password": PERSON["password"]}).status_code == 429


def test_nothing_secret_is_stored_as_text(app, client):
    keys = client.sign_up()
    assert len(keys) == 3
    stored = open(app.config["DATABASE"], "rb").read()
    for secret in [PERSON["password"], *keys, *(key.replace("-", "") for key in keys)]:
        assert secret.encode() not in stored


def test_passkey_signs_in_and_resets_the_password(client):
    first, second, _ = client.sign_up()
    client.post("/logout")
    assert client.post("/loginpasskey", {"email": PERSON["email"], "passkey": "AAAA-BBBB-CCCC"}).status_code == 401
    assert client.post("/loginpasskey", {"email": PERSON["email"], "passkey": first.lower().replace("-", " ")}).location == "/hub"
    client.post("/logout")
    client.post("/password", {"email": PERSON["email"], "passkey": second, "password": "a new password"})
    client.post("/logout")
    assert client.post("/login", {"email": PERSON["email"], "password": PERSON["password"]}).status_code == 401
    assert client.post("/login", {"email": PERSON["email"], "password": "a new password"}).location == "/hub"


def test_new_passkeys_replace_the_old_ones(client):
    old = client.sign_up()[0]
    client.post("/userprofile/passkeys")
    client.post("/logout")
    assert client.post("/loginpasskey", {"email": PERSON["email"], "passkey": old}).status_code == 401


@pytest.mark.parametrize("changes", [{"email": "nope"}, {"password": "short", "confirmPassword": "short"}, {"confirmPassword": "different"}, {"fullName": " "}])
def test_bad_sign_ups_are_refused(client, changes):
    assert client.post("/create_account", {**PERSON, **changes}).status_code == 400


def test_email_can_be_used_once(client):
    client.sign_up()
    client.post("/logout")
    assert client.post("/create_account", {**PERSON, "email": "ASHA@example.com"}).status_code == 400


def test_profile_is_saved(client):
    client.sign_up()
    client.post("/userprofile", {"fullName": "Asha K", "email": "k@example.com", "preferredLanguage": "kannada"})
    page = client.get("/userprofile").text
    assert "Asha K" in page and "k@example.com" in page and '<option value="kannada" selected>' in page


def test_posts_without_our_token_are_refused(client):
    client.sign_up()
    assert client.client.post("/userprofile", data={"fullName": "Mallory"}).status_code == 302
    assert "Mallory" not in client.get("/userprofile").text
    assert client.client.post("/api/transliterate", json={"text": "अ"}).status_code == 400


def test_names_are_escaped(client):
    client.sign_up(fullName="<script>alert(1)</script>")
    assert "<script>alert(1)" not in client.get("/hub").text


def test_text_api(client):
    ask = lambda **body: client.post("/api/transliterate", json=body)
    assert ask(text="नमस्ते", langFrom="hindi", langTo="gujarati").json == {"result": "નમસ્તે"}
    assert ask(text="नमस्ते", langFrom="hindi", langTo=["bengali", "english"]).json == {"results": {"bengali": "নমস্তে", "english": "namaste"}}
    for bad in [{}, {"text": 5}, {"text": " "}, {"text": "अ" * 5001}, {"text": "अ", "langTo": "klingon"}]:
        assert ask(**bad).status_code == 400


def test_pictures_need_an_account(client):
    assert scan(client).status_code == 401


def test_a_scan_is_spent_only_when_text_is_found(client, monkeypatch):
    monkeypatch.setattr(ocr, "available", lambda: True)
    client.sign_up()
    monkeypatch.setattr(ocr, "read_text", lambda image, language: "नई दिल्ली")
    assert scan(client).json == {"originalText": "नई दिल्ली", "transliteratedText": "નઈ દિલ્લી", "scansLeft": 24}
    monkeypatch.setattr(ocr, "read_text", lambda image, language: "")
    assert scan(client).json["scansLeft"] == 24

    def broken(image, language):
        raise RuntimeError("model crashed")
    monkeypatch.setattr(ocr, "read_text", broken)
    answer = scan(client)
    assert answer.status_code == 500 and "crashed" not in answer.text
    assert "24 of 25 scans left" in client.get("/hub").text


def test_scans_run_out_and_refill_once_a_day(app, client, monkeypatch):
    monkeypatch.setattr(ocr, "available", lambda: True)
    monkeypatch.setattr(ocr, "read_text", lambda image, language: "अ")
    client.sign_up()
    for _ in range(25):
        assert scan(client).status_code == 200
    assert scan(client).status_code == 402
    client.post("/add_tokens")  # the account was made today, so its scans are today's
    assert scan(client).status_code == 402
    with app.app_context():
        bhashanow.database().execute("UPDATE users SET refilled_on = '2000-01-01'")
        bhashanow.database().commit()
    client.post("/add_tokens")
    assert scan(client).json["scansLeft"] == 24


def test_a_file_that_is_not_a_picture():
    with pytest.raises(ocr.BadImage):
        ocr.read_text(b"not a picture", "hindi")


@pytest.mark.parametrize("page", ["/", "/login", "/loginpasskey", "/create_account", "/password", "/text-transliteration", "/healthz"])
def test_public_pages_open(client, page):
    assert client.get(page).status_code == 200


@pytest.mark.parametrize("page", ["/hub", "/camera", "/userprofile"])
def test_signed_in_pages_open(client, page):
    assert client.get(page).status_code == 302
    client.sign_up()
    assert client.get(page).status_code == 200
