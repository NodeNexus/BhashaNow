"""BhashaNow: read a sign or a sentence in the script you know."""
import base64
import binascii
import hashlib
import hmac
import os
import re
import secrets
import sqlite3
import string
import time
from datetime import date
from functools import wraps
from pathlib import Path

from flask import (Flask, abort, current_app, flash, g, jsonify, redirect,
                   render_template, request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

import ocr
from scripts import LANGUAGES, UnknownLanguage, source_languages, transliterate_text

FREE_SCANS = 25
MAX_TEXT = 5000
MIN_PASSWORD = 8
PASSKEY_LETTERS = string.ascii_uppercase + string.digits
EMAIL = re.compile(r"[^@\s]+@[^@\s]+\.[^@\s]+")
LOGIN_TRIES, LOGIN_WINDOW = 5, 10 * 60  # five wrong tries, then wait up to ten minutes

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    password_hash TEXT NOT NULL,
    language TEXT NOT NULL DEFAULT 'hindi',
    scans INTEGER NOT NULL,
    refilled_on TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS passkeys (
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    key_hash TEXT NOT NULL,
    PRIMARY KEY (user_id, key_hash)
);
"""


def create_app(config=None):
    app = Flask(__name__)
    folder = Path(app.instance_path)
    app.config.update(
        DATABASE=os.environ.get("BHASHANOW_DB", str(folder / "bhashanow.db")),
        MAX_CONTENT_LENGTH=12 * 1024 * 1024,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("COOKIE_SECURE") == "1",
    )
    app.config.update(config or {})
    if not app.config.get("SECRET_KEY"):
        app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or saved_secret(folder)
    Path(app.config["DATABASE"]).parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(app.config["DATABASE"]) as connection:
        connection.executescript(SCHEMA)
    connection.close()

    app.extensions["failed_logins"] = {}
    app.teardown_appcontext(close_database)
    app.before_request(check_form_token)
    app.context_processor(template_values)
    app.register_blueprint(pages())
    app.register_error_handler(413, lambda _: (jsonify(error="That picture is larger than 12 MB."), 413))
    return app


def saved_secret(folder):
    """Keep one random key per installation, so restarts do not sign everyone out."""
    path = folder / "secret_key"
    if not path.exists():
        folder.mkdir(parents=True, exist_ok=True)
        path.write_text(secrets.token_hex(32))
    return path.read_text().strip()


# --- Database ---------------------------------------------------------------

def database():
    if "database" not in g:
        g.database = sqlite3.connect(current_app.config["DATABASE"])
        g.database.row_factory = sqlite3.Row
        g.database.execute("PRAGMA foreign_keys = ON")
    return g.database


def close_database(_error=None):
    connection = g.pop("database", None)
    if connection:
        connection.close()


def current_user():
    if "user" not in g:
        g.user = database().execute("SELECT * FROM users WHERE id = ?", (session.get("user_id"),)).fetchone()
    return g.user


# --- Security helpers -------------------------------------------------------

def form_token():
    return session.setdefault("form_token", secrets.token_urlsafe(24))


def check_form_token():
    """Every POST must carry the token from our own page."""
    if request.method == "POST":
        sent = request.headers.get("X-Form-Token") or request.form.get("form_token", "")
        if not hmac.compare_digest(sent.encode(), session.get("form_token", "").encode()) or not sent:
            message = "This page has expired. Reload it and try again."
            if request.is_json:
                return jsonify(error=message), 400
            flash(message)
            return redirect(request.path)


def hash_passkey(passkey):
    """Passkeys are random, so a plain hash is enough. Dashes and case do not matter."""
    return hashlib.sha256(re.sub(r"[^A-Z0-9]", "", passkey.upper()).encode()).hexdigest()


def issue_passkeys(user_id):
    """Replace a user's passkeys with three new ones, and return them to show once."""
    keys = ["-".join("".join(secrets.choice(PASSKEY_LETTERS) for _ in range(4)) for _ in range(3)) for _ in range(3)]
    database().execute("DELETE FROM passkeys WHERE user_id = ?", (user_id,))
    database().executemany("INSERT INTO passkeys VALUES (?, ?)", [(user_id, hash_passkey(key)) for key in keys])
    return keys


def user_with_passkey(email, passkey):
    return database().execute(
        "SELECT users.* FROM users JOIN passkeys ON user_id = id WHERE email = ? AND key_hash = ?",
        (email, hash_passkey(passkey))).fetchone()


def too_many_tries(email):
    failures = current_app.extensions["failed_logins"]
    recent = [moment for moment in failures.get(email.lower(), []) if time.time() - moment < LOGIN_WINDOW]
    failures[email.lower()] = recent
    return len(recent) >= LOGIN_TRIES


def note_failure(email):
    current_app.extensions["failed_logins"].setdefault(email.lower(), []).append(time.time())


def sign_in(user):
    current_app.extensions["failed_logins"].pop(user["email"].lower(), None)
    session.clear()
    session["user_id"] = user["id"]
    return redirect(url_for("pages.hub"))


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if current_user():
            return view(*args, **kwargs)
        if request.is_json:
            return jsonify(error="Sign in to read pictures."), 401
        flash("Sign in to open that page.")
        return redirect(url_for("pages.login"))
    return wrapped


def template_values():
    return {"user": current_user(), "languages": LANGUAGES, "sources": source_languages(),
            "form_token": form_token, "free_scans": FREE_SCANS}


# --- Pages ------------------------------------------------------------------

def pages():
    from flask import Blueprint
    bp = Blueprint("pages", __name__)

    @bp.get("/")
    def home():
        return redirect(url_for(".hub")) if current_user() else render_template("landing.html")

    @bp.route("/create_account", methods=["GET", "POST"])
    def signup():
        if request.method == "GET":
            return render_template("signup.html")
        name, email = request.form.get("fullName", "").strip(), request.form.get("email", "").strip()
        password = request.form.get("password", "")
        problem = None
        if not name or not EMAIL.fullmatch(email):
            problem = "Enter your name and a valid email address."
        elif len(password) < MIN_PASSWORD:
            problem = f"Use a password of at least {MIN_PASSWORD} characters."
        elif password != request.form.get("confirmPassword"):
            problem = "The two passwords are different."
        if not problem:
            try:
                user_id = database().execute(
                    "INSERT INTO users (name, email, password_hash, scans, refilled_on) VALUES (?, ?, ?, ?, ?)",
                    (name[:80], email, generate_password_hash(password), FREE_SCANS, date.today().isoformat())).lastrowid
            except sqlite3.IntegrityError:
                problem = "That email address already has an account."
        if problem:
            flash(problem)
            return render_template("signup.html", name=name, email=email), 400
        keys = issue_passkeys(user_id)
        database().commit()
        session.clear()
        session["user_id"] = user_id
        g.pop("user", None)
        return render_template("passkeys.html", keys=keys)

    @bp.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "GET":
            return render_template("login.html")
        email = request.form.get("email", "").strip()
        if too_many_tries(email):
            flash("Too many wrong tries. Wait ten minutes, or sign in with a passkey.")
            return render_template("login.html", email=email), 429
        user = database().execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if user and check_password_hash(user["password_hash"], request.form.get("password", "")):
            return sign_in(user)
        note_failure(email)
        flash("That email and password do not match.")
        return render_template("login.html", email=email), 401

    @bp.route("/loginpasskey", methods=["GET", "POST"])
    def passkey_login():
        if request.method == "GET":
            return render_template("passkey_login.html")
        email = request.form.get("email", "").strip()
        user = user_with_passkey(email, request.form.get("passkey", ""))
        if user:
            return sign_in(user)
        flash("That email and passkey do not match.")
        return render_template("passkey_login.html", email=email), 401

    @bp.route("/password", methods=["GET", "POST"])
    def reset_password():
        """No email service is involved: one of the saved passkeys proves who you are."""
        if request.method == "GET":
            return render_template("reset.html")
        email, password = request.form.get("email", "").strip(), request.form.get("password", "")
        user = user_with_passkey(email, request.form.get("passkey", ""))
        if not user:
            flash("That email and passkey do not match.")
        elif len(password) < MIN_PASSWORD:
            flash(f"Use a password of at least {MIN_PASSWORD} characters.")
        else:
            database().execute("UPDATE users SET password_hash = ? WHERE id = ?",
                               (generate_password_hash(password), user["id"]))
            database().commit()
            flash("Password changed.")
            return sign_in(user)
        return render_template("reset.html", email=email), 400

    @bp.post("/logout")
    def logout():
        session.clear()
        return redirect(url_for(".home"))

    @bp.get("/hub")
    @login_required
    def hub():
        return render_template("hub.html")

    @bp.route("/userprofile", methods=["GET", "POST"])
    @login_required
    def profile():
        if request.method == "POST":
            name, email = request.form.get("fullName", "").strip(), request.form.get("email", "").strip()
            language = request.form.get("preferredLanguage")
            if not name or not EMAIL.fullmatch(email) or language not in LANGUAGES:
                flash("Enter a name, a valid email address and a language.")
            else:
                try:
                    database().execute("UPDATE users SET name = ?, email = ?, language = ? WHERE id = ?",
                                       (name[:80], email, language, current_user()["id"]))
                    database().commit()
                    flash("Profile saved.")
                except sqlite3.IntegrityError:
                    flash("That email address already has an account.")
            return redirect(url_for(".profile"))
        return render_template("profile.html")

    @bp.post("/userprofile/passkeys")
    @login_required
    def new_passkeys():
        keys = issue_passkeys(current_user()["id"])
        database().commit()
        return render_template("passkeys.html", keys=keys)

    @bp.post("/add_tokens")
    @login_required
    def refill():
        """Scans are free. The limit only stops one account from keeping the server busy."""
        today = date.today().isoformat()
        changed = database().execute("UPDATE users SET scans = ?, refilled_on = ? WHERE id = ? AND refilled_on < ?",
                                     (FREE_SCANS, today, current_user()["id"], today)).rowcount
        database().commit()
        flash(f"You have {FREE_SCANS} scans again." if changed else "You can refill once a day. Try again tomorrow.")
        return redirect(url_for(".hub"))

    @bp.get("/text-transliteration")
    def text_tool():
        return render_template("text.html")

    @bp.get("/camera")
    @login_required
    def camera():
        return render_template("camera.html", ocr_ready=ocr.available(), ocr_languages=ocr.supported_languages())

    @bp.get("/healthz")
    def health():
        return jsonify(status="ok", ocr=ocr.available())

    # --- API ----------------------------------------------------------------

    @bp.post("/api/transliterate")
    def api_transliterate():
        data = request.get_json(silent=True)
        if not isinstance(data, dict) or not isinstance(data.get("text"), str):
            return jsonify(error='Send JSON such as {"text": "नमस्ते", "langFrom": "hindi", "langTo": "kannada"}.'), 400
        text = data["text"].strip()
        if not text or len(text) > MAX_TEXT:
            return jsonify(error=f"Send between 1 and {MAX_TEXT} characters."), 400
        try:
            targets = data.get("langTo", "hindi")
            source = str(data.get("langFrom", "english")).lower()
            if isinstance(targets, list):
                return jsonify(results={key: transliterate_text(text, source, key) for key in map(str, targets[:20])})
            return jsonify(result=transliterate_text(text, source, str(targets).lower()))
        except UnknownLanguage as error:
            return jsonify(error=str(error)), 400

    @bp.post("/process_image")
    @login_required
    def process_image():
        data = request.get_json(silent=True)
        if not isinstance(data, dict):
            abort(400)
        source, target = str(data.get("langFrom", "")).lower(), str(data.get("langTo", "")).lower()
        if source not in ocr.supported_languages() or target not in LANGUAGES:
            return jsonify(error="Choose a language BhashaNow can read in pictures."), 400
        if not ocr.available():
            return jsonify(error="Picture reading is not installed on this server."), 503
        try:
            picture = base64.b64decode(str(data.get("image", "")).split(",")[-1], validate=True)
        except (binascii.Error, ValueError):
            return jsonify(error="The picture did not arrive in one piece. Try again."), 400

        # Take the scan first, so two requests at once cannot spend the same one.
        user_id = current_user()["id"]
        taken = database().execute("UPDATE users SET scans = scans - 1 WHERE id = ? AND scans > 0", (user_id,)).rowcount
        database().commit()
        if not taken:
            return jsonify(error="You have used all your scans. Refill them on the dashboard."), 402
        text, problem = "", None
        try:
            text = ocr.read_text(picture, source)
        except ocr.BadImage as error:
            problem = (str(error), 400)
        except Exception:
            current_app.logger.exception("OCR failed")
            problem = ("Reading the picture failed. Your scan was not used.", 500)
        if not text:  # nothing read, so give the scan back
            database().execute("UPDATE users SET scans = scans + 1 WHERE id = ?", (user_id,))
            database().commit()
        if problem:
            return jsonify(error=problem[0]), problem[1]
        left = database().execute("SELECT scans FROM users WHERE id = ?", (user_id,)).fetchone()["scans"]
        return jsonify(originalText=text, scansLeft=left,
                       transliteratedText=transliterate_text(text, source, target) if text else "")

    return bp


if __name__ == "__main__":
    create_app().run(host=os.environ.get("HOST", "127.0.0.1"), port=int(os.environ.get("PORT", 5000)))
