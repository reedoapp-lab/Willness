"""Willness member app (Fit Planner 2027 bundle).

Flow:
  1. Buyer pays on Gumroad (or Etsy) and receives the PDF and a licence key.
  2. Buyer creates an account on this app, then enters the licence key.
  3. The key is checked with Gumroad's licence API. If it is valid, the edition
     is unlocked: the planner opens in the browser, progress is saved to the
     account, and the PDF can be downloaded again.

Run locally:  python app.py            (http://localhost:8000)
Production:   gunicorn -w 2 -b 0.0.0.0:8000 app:app

Configuration (environment variables):
  APP_URL                         public address, used for the QR code
  SECRET_KEY                      session secret (generated and stored if unset)
  DB_PATH                         SQLite file (default: data/app.db)
  GUMROAD_PRODUCT_VEGETARIAN      Gumroad product ID for each edition
  GUMROAD_PRODUCT_VEGAN
  GUMROAD_PRODUCT_MEAT
  DATABASE_URL                    Postgres connection string (Supabase). Unset = local SQLite
  ALLOW_TEST_CODES=1              accept TEST-<EDITION>-... keys (local testing only)
  SESSION_COOKIE_SECURE=1         set when served over HTTPS
"""
import hashlib
import io
import json
import os
import secrets
import smtplib
import sqlite3
from email.message import EmailMessage
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone

import qrcode
import requests
import ui
from flask import (Flask, abort, jsonify, redirect, request, send_file, send_from_directory,
                   session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, "data")
PLANNER_DIR = os.path.join(BASE, "planners")
PDF_DIR = os.path.join(BASE, "pdfs")
try:  # Vercel's filesystem is read-only; production uses DATABASE_URL instead
    os.makedirs(DATA_DIR, exist_ok=True)
except OSError:
    pass

EDITIONS = {
    "vegetarian": {"title": "Vegetarian Edition", "colour": "#2E8B57", "pdf": "Willness-Fit-Planner-2027-Vegetarian-GREEN.pdf",
                   "gumroad_env": "GUMROAD_PRODUCT_VEGETARIAN"},
    "vegan": {"title": "Vegan Edition", "colour": "#E8771E", "pdf": "Willness-Fit-Planner-2027-Vegan-ORANGE.pdf",
              "gumroad_env": "GUMROAD_PRODUCT_VEGAN"},
    "meat": {"title": "Meat Lovers Edition", "colour": "#B71C1C", "pdf": "Willness-Fit-Planner-2027-Meat-Lovers-RED.pdf",
             "gumroad_env": "GUMROAD_PRODUCT_MEAT"},
    "bundle": {"title": "All-in-One Bundle", "colour": "#2B2B2B", "pdf": None,
               "gumroad_env": "GUMROAD_PRODUCT_BUNDLE"},
}
PLANNER_EDITIONS = ["vegetarian", "vegan", "meat"]  # the bundle unlocks all three
BUNDLE_PDFS = [EDITIONS[e]["pdf"] for e in PLANNER_EDITIONS]
MAX_STATE_BYTES = 2_000_000


def _secret_key():
    """Session secret. Set SECRET_KEY in production so logins survive restarts."""
    if os.environ.get("SECRET_KEY"):
        return os.environ["SECRET_KEY"]
    path = os.path.join(DATA_DIR, "secret.key")
    try:
        if not os.path.exists(path):
            with open(path, "w") as fh:
                fh.write(secrets.token_hex(32))
        with open(path) as fh:
            return fh.read().strip()
    except OSError:
        return secrets.token_hex(32)  # read-only filesystem: sessions reset on restart


app = Flask(__name__)
app.config.update(
    SECRET_KEY=_secret_key(),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.environ.get("SESSION_COOKIE_SECURE") == "1",
    MAX_CONTENT_LENGTH=MAX_STATE_BYTES + 1024,
)


# ---------- database ----------

try:  # Postgres driver, used when DATABASE_URL is set (Supabase in production)
    import psycopg
    from psycopg.rows import dict_row
    PG_ERRORS = (psycopg.IntegrityError,)
except ImportError:  # pragma: no cover - local SQLite only
    psycopg = None
    PG_ERRORS = ()

DB_ERRORS = (sqlite3.IntegrityError,) + PG_ERRORS


class _PgConn:
    """Gives Postgres the same execute() call style as SQLite (? placeholders)."""

    def __init__(self, conn):
        self.conn = conn

    def execute(self, sql, params=()):
        return self.conn.execute(sql.replace("?", "%s"), params)

    def commit(self):
        self.conn.commit()

    def rollback(self):
        self.conn.rollback()

    def close(self):
        self.conn.close()


def _clean_db_url(url):
    """Drop query parameters libpq rejects (Supabase adds 'supa'), keep the rest."""
    if not url:
        return url
    from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
    parts = urlsplit(url)
    params = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True) if k != "supa"]
    return urlunsplit((parts.scheme, parts.netloc, parts.path, urlencode(params), parts.fragment))


@contextmanager
def db():
    """Open a connection, commit on success, roll back on error, always close."""
    url = _clean_db_url(os.environ.get("DATABASE_URL") or os.environ.get("POSTGRES_URL"))
    if url:
        conn = _PgConn(psycopg.connect(url, row_factory=dict_row, prepare_threshold=None))  # pooler-safe
    else:
        path = os.environ.get("DB_PATH", os.path.join(DATA_DIR, "app.db"))
        raw = sqlite3.connect(path)
        raw.row_factory = sqlite3.Row
        raw.execute("PRAGMA foreign_keys = ON")
        conn = raw
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


SCHEMA_SQLITE = [
    """CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL, created_at TEXT NOT NULL)""",
    """CREATE TABLE IF NOT EXISTS entitlements (
        user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        edition TEXT NOT NULL, license_key TEXT NOT NULL UNIQUE, created_at TEXT NOT NULL,
        PRIMARY KEY (user_id, edition))""",
    """CREATE TABLE IF NOT EXISTS password_resets (
        token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        expires_at TEXT NOT NULL, used_at TEXT)""",
    """CREATE TABLE IF NOT EXISTS progress (
        user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
        edition TEXT NOT NULL, state_json TEXT NOT NULL, updated_at TEXT NOT NULL,
        PRIMARY KEY (user_id, edition))""",
]
SCHEMA_PG = [s.replace("INTEGER PRIMARY KEY AUTOINCREMENT", "BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY")
             for s in SCHEMA_SQLITE]


def init_db():
    statements = SCHEMA_PG if os.environ.get("DATABASE_URL") or os.environ.get("POSTGRES_URL") else SCHEMA_SQLITE
    with db() as conn:
        for stmt in statements:
            conn.execute(stmt)


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ---------- auth helpers ----------

def current_user():
    uid = session.get("uid")
    if not uid:
        return None
    with db() as conn:
        return conn.execute("SELECT id, email FROM users WHERE id = ?", (uid,)).fetchone()


def require_user():
    user = current_user()
    if user is None:
        abort(401)
    return user


def owned_editions(user):
    """Editions the user bought directly, e.g. {'vegan'} or {'bundle'}."""
    with db() as conn:
        rows = conn.execute("SELECT edition FROM entitlements WHERE user_id = ? ORDER BY edition",
                            (user["id"],)).fetchall()
    return [r["edition"] for r in rows]


def access_editions(user):
    """Everything the user can open: owned editions, plus the three planners if they own the bundle."""
    owned = owned_editions(user)
    access = set(owned)
    if "bundle" in access:
        access.update(PLANNER_EDITIONS)
    return access


def require_edition(user, edition):
    if edition not in EDITIONS:
        abort(404)
    if edition not in access_editions(user):
        abort(403)


def json_body():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        abort(400, description="Expected a JSON object")
    return data


# ---------- Gumroad licence check ----------

def verify_licence(edition, licence_key):
    """Return (ok, message). Uses Gumroad's licence API, or test keys when enabled."""
    licence_key = licence_key.strip()
    if not licence_key:
        return False, "Enter your licence key from the Gumroad receipt."
    if os.environ.get("ALLOW_TEST_CODES") == "1" and licence_key.upper().startswith(f"TEST-{edition.upper()}-"):
        return True, None
    product_id = os.environ.get(EDITIONS[edition]["gumroad_env"])
    if not product_id:
        return False, "This edition is not connected to a store yet. Please contact the seller."
    try:
        resp = requests.post(
            "https://api.gumroad.com/v2/licenses/verify",
            data={"product_id": product_id, "license_key": licence_key, "increment_uses_count": "false"},
            timeout=10,
        )
        data = resp.json()
    except (requests.RequestException, ValueError):
        return False, "We could not check your key just now. Please try again in a minute."
    if not data.get("success"):
        return False, "That licence key was not found for this edition."
    purchase = data.get("purchase", {})
    if purchase.get("refunded") or purchase.get("chargebacked"):
        return False, "This purchase was refunded, so access is not available."
    return True, None


# ---------- pages ----------

DEFAULT_STORE_URL = "https://willness2027.gumroad.com/l/vuxxc"


def buy_links():
    """Gumroad checkout links. Set GUMROAD_URL_<EDITION> per single-edition product; the bundle URL is the default."""
    bundle = os.environ.get("GUMROAD_URL_BUNDLE", DEFAULT_STORE_URL)
    return {
        "bundle": bundle,
        "vegetarian": os.environ.get("GUMROAD_URL_VEGETARIAN", bundle),
        "vegan": os.environ.get("GUMROAD_URL_VEGAN", bundle),
        "meat": os.environ.get("GUMROAD_URL_MEAT", bundle),
    }


@app.route("/")
def index():
    if current_user():
        return redirect(url_for("member_app"))
    return ui.landing_html()


@app.route("/app")
def member_app():
    if current_user() is None:
        return redirect(url_for("index"))
    return ui.app_html(buy_links())


@app.route("/planner/<edition>")
def planner(edition):
    user = require_user()
    require_edition(user, edition)
    if edition == "bundle":
        return bundle_chooser()
    return send_from_directory(PLANNER_DIR, f"{edition}.html")


def bundle_chooser():
    return ui.bundle_html(EDITIONS, PLANNER_EDITIONS)


@app.route("/download/<edition>")
def download(edition):
    user = require_user()
    require_edition(user, edition)
    if edition == "bundle":
        import zipfile
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
            for name in BUNDLE_PDFS:
                zf.write(os.path.join(PDF_DIR, name), arcname=name)
        buf.seek(0)
        return send_file(buf, mimetype="application/zip", as_attachment=True,
                         download_name="Willness-Fit-Planner-2027-All-in-One.zip")
    return send_from_directory(PDF_DIR, EDITIONS[edition]["pdf"], as_attachment=True)


@app.route("/qr.png")
def qr_png():
    img = qrcode.make(os.environ.get("APP_URL", "http://localhost:8000"))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return send_file(buf, mimetype="image/png", max_age=3600)


# ---------- JSON API ----------

@app.post("/api/register")
def api_register():
    data = json_body()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    if "@" not in email or "." not in email.split("@")[-1]:
        return jsonify(error="Enter a valid email address."), 400
    if len(password) < 8:
        return jsonify(error="Password must be at least 8 characters."), 400
    try:
        with db() as conn:
            conn.execute("INSERT INTO users (email, password_hash, created_at) VALUES (?, ?, ?)",
                         (email, generate_password_hash(password), now()))
            uid = conn.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()["id"]
    except DB_ERRORS:
        return jsonify(error="An account with this email already exists. Try signing in."), 409
    session.clear()
    session["uid"] = uid
    return jsonify(ok=True), 201


@app.post("/api/login")
def api_login():
    data = json_body()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))
    with db() as conn:
        row = conn.execute("SELECT id, password_hash FROM users WHERE email = ?", (email,)).fetchone()
    if row is None or not check_password_hash(row["password_hash"], password):
        return jsonify(error="Email or password is not right."), 401
    session.clear()
    session["uid"] = row["id"]
    return jsonify(ok=True)


@app.post("/api/logout")
def api_logout():
    session.clear()
    return jsonify(ok=True)


@app.get("/api/me")
def api_me():
    user = require_user()
    return jsonify(email=user["email"], editions=owned_editions(user),
                   access=sorted(access_editions(user)))


@app.post("/api/activate")
def api_activate():
    user = require_user()
    data = json_body()
    edition = str(data.get("edition", ""))
    key = str(data.get("license_key", "")).strip()
    if edition not in EDITIONS:
        return jsonify(error="Choose an edition."), 400
    ok, message = verify_licence(edition, key)
    if not ok:
        return jsonify(error=message), 402
    try:
        with db() as conn:
            conn.execute("INSERT INTO entitlements (user_id, edition, license_key, created_at) VALUES (?, ?, ?, ?)",
                         (user["id"], edition, key, now()))
    except DB_ERRORS:
        # Either already unlocked on this account, or the key was used on another account.
        with db() as conn:
            mine = conn.execute("SELECT 1 FROM entitlements WHERE user_id = ? AND edition = ?",
                                (user["id"], edition)).fetchone()
        if mine:
            return jsonify(ok=True, note="This edition is already unlocked on your account.")
        return jsonify(error="This licence key is already linked to another account. Contact the seller."), 409
    return jsonify(ok=True)


@app.get("/api/progress/<edition>")
def api_get_progress(edition):
    user = require_user()
    require_edition(user, edition)
    with db() as conn:
        row = conn.execute("SELECT state_json FROM progress WHERE user_id = ? AND edition = ?",
                           (user["id"], edition)).fetchone()
    return jsonify(json.loads(row["state_json"]) if row else {})


@app.put("/api/progress/<edition>")
def api_put_progress(edition):
    user = require_user()
    require_edition(user, edition)
    data = json_body()
    raw = json.dumps(data)
    if len(raw.encode("utf-8")) > MAX_STATE_BYTES:
        abort(413)
    with db() as conn:
        conn.execute("""INSERT INTO progress (user_id, edition, state_json, updated_at) VALUES (?, ?, ?, ?)
                        ON CONFLICT(user_id, edition) DO UPDATE SET state_json = excluded.state_json,
                        updated_at = excluded.updated_at""", (user["id"], edition, raw, now()))
    return jsonify(ok=True)



# ---------- password change and reset ----------

RESET_MINUTES = 30
MIN_PASSWORD = 8


def send_email(to, subject, text):
    """Send one email. Uses Resend (RESEND_API_KEY + EMAIL_FROM) or SMTP (SMTP_HOST, SMTP_USER,
    SMTP_PASSWORD, SMTP_PORT, EMAIL_FROM). Returns False when no provider is configured."""
    sender = os.environ.get("EMAIL_FROM")
    key = os.environ.get("RESEND_API_KEY")
    if key and sender:
        try:
            resp = requests.post("https://api.resend.com/emails",
                                 headers={"Authorization": f"Bearer {key}"},
                                 json={"from": sender, "to": [to], "subject": subject, "text": text},
                                 timeout=10)
            return resp.ok
        except requests.RequestException:
            return False
    host = os.environ.get("SMTP_HOST")
    if host and sender:
        msg = EmailMessage()
        msg["From"], msg["To"], msg["Subject"] = sender, to, subject
        msg.set_content(text)
        try:
            with smtplib.SMTP(host, int(os.environ.get("SMTP_PORT", "587")), timeout=10) as smtp:
                smtp.starttls()
                if os.environ.get("SMTP_USER"):
                    smtp.login(os.environ["SMTP_USER"], os.environ.get("SMTP_PASSWORD", ""))
                smtp.send_message(msg)
            return True
        except (OSError, smtplib.SMTPException):
            return False
    return False


def _base_url():
    return (os.environ.get("APP_URL") or request.host_url).rstrip("/")


def _hash_token(token):
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


@app.post("/api/password/change")
def api_password_change():
    user = require_user()
    data = json_body()
    current = str(data.get("current_password", ""))
    new = str(data.get("new_password", ""))
    with db() as conn:
        row = conn.execute("SELECT password_hash FROM users WHERE id = ?", (user["id"],)).fetchone()
        if row is None or not check_password_hash(row["password_hash"], current):
            return jsonify(error="Your current password is not right."), 400
        if len(new) < MIN_PASSWORD:
            return jsonify(error=f"New password must be at least {MIN_PASSWORD} characters."), 400
        if new == current:
            return jsonify(error="Choose a password different from your current one."), 400
        conn.execute("UPDATE users SET password_hash = ? WHERE id = ?", (generate_password_hash(new), user["id"]))
    return jsonify(ok=True)


@app.post("/api/password/forgot")
def api_password_forgot():
    data = json_body()
    email = str(data.get("email", "")).strip().lower()
    # Same answer whether or not the account exists, so the form cannot be used to find accounts.
    answer = jsonify(ok=True, message="If an account exists for that email, a reset link is on its way. Check your inbox and spam folder.")
    with db() as conn:
        user = conn.execute("SELECT id, email FROM users WHERE email = ?", (email,)).fetchone()
        if user is None:
            return answer
        conn.execute("DELETE FROM password_resets WHERE user_id = ?", (user["id"],))
        token = secrets.token_urlsafe(32)
        expires = datetime.now(timezone.utc) + timedelta(minutes=RESET_MINUTES)
        conn.execute("INSERT INTO password_resets (token_hash, user_id, expires_at, used_at) VALUES (?, ?, ?, NULL)",
                     (_hash_token(token), user["id"], expires.isoformat()))
    link = f"{_base_url()}/reset?token={token}"
    send_email(user["email"], "Reset your Willness password",
               "Someone asked to reset the password for your Willness account.\n\n"
               f"Open this link within {RESET_MINUTES} minutes to choose a new password:\n{link}\n\n"
               "If you did not ask for this, ignore this email. Your password will not change.")
    return answer


@app.get("/reset")
def reset_page():
    return ui.reset_html()


@app.post("/api/password/reset")
def api_password_reset():
    data = json_body()
    token = str(data.get("token", ""))
    new = str(data.get("new_password", ""))
    if len(new) < MIN_PASSWORD:
        return jsonify(error=f"New password must be at least {MIN_PASSWORD} characters."), 400
    with db() as conn:
        row = conn.execute("SELECT user_id, expires_at, used_at FROM password_resets WHERE token_hash = ?",
                           (_hash_token(token),)).fetchone() if token else None
        if row is None or row["used_at"] is not None:
            return jsonify(error="This reset link has already been used or is not valid. Request a new one."), 400
        if datetime.fromisoformat(row["expires_at"]) < datetime.now(timezone.utc):
            return jsonify(error="This reset link has expired. Request a new one."), 400
        conn.execute("UPDATE users SET password_hash = ? WHERE id = ?", (generate_password_hash(new), row["user_id"]))
        conn.execute("DELETE FROM password_resets WHERE user_id = ?", (row["user_id"],))
    session.clear()
    return jsonify(ok=True)


@app.errorhandler(401)
def unauthorised(_e):
    return jsonify(error="Please sign in first."), 401


@app.errorhandler(403)
def forbidden(_e):
    return jsonify(error="This edition is not unlocked on your account."), 403


@app.errorhandler(404)
def not_found(_e):
    return jsonify(error="Not found."), 404


init_db()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "8000")), debug=False)
