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
import io
import json
import os
import secrets
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone

import qrcode
import requests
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

LANDING = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Willness · Member area</title><link rel="icon" href="/static/willness-logo.png">
<style>
body{margin:0;font-family:Nunito,'Segoe UI',system-ui,sans-serif;background:#f6f2ea;color:#2b2b2b}
header{background:#2b2b2b;color:#fff;padding:28px 20px;text-align:center}
h1{font-family:Georgia,serif;margin:0;font-size:2rem} main{max-width:520px;margin:24px auto;padding:0 16px}
.card{background:#fff;border-radius:16px;padding:22px;box-shadow:0 6px 20px rgba(0,0,0,.06);margin-bottom:18px}
label{display:block;font-weight:700;margin:10px 0 4px} input{width:100%;box-sizing:border-box;padding:10px;border:2px solid #ddd;border-radius:10px;font:inherit}
button{margin-top:14px;background:#2b2b2b;color:#fff;border:0;border-radius:10px;padding:11px 18px;font:inherit;font-weight:800;cursor:pointer}
.msg{margin-top:10px;font-weight:700} .err{color:#b71c1c} .ok{color:#2e7d32}
.muted{color:#666;font-size:.95rem}
</style></head><body>
<header><img src="/static/willness-logo.png" alt="Willness 2027" style="height:96px;background:#fff;border-radius:18px;padding:8px 14px"><div style="margin-top:10px">Fit Planner 2027 · Member area · sign in to continue your journey</div></header>
<main>
 <div class="card">
  <h2 style="margin-top:0">Sign in</h2>
  <form id="login"><label>Email</label><input name="email" type="email" required autocomplete="email">
  <label>Password</label><input name="password" type="password" required autocomplete="current-password">
  <button>Sign in</button></form>
  <div class="msg" id="msg-login"></div>
 </div>
 <div class="card">
  <h2 style="margin-top:0">New here?</h2>
  <p class="muted">Create an account, then enter the licence key from your Gumroad or Etsy receipt.</p>
  <form id="register"><label>Email</label><input name="email" type="email" required autocomplete="email">
  <label>Password (at least 8 characters)</label><input name="password" type="password" minlength="8" required autocomplete="new-password">
  <button>Create account</button></form>
  <div class="msg" id="msg-register"></div>
 </div>
</main>
<script>
async function post(url, body){const r=await fetch(url,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
 const j=await r.json().catch(()=>({})); return {ok:r.ok,data:j};}
function bind(id,url,target){document.getElementById(id).addEventListener('submit',async e=>{e.preventDefault();
 const f=new FormData(e.target);const res=await post(url,Object.fromEntries(f));
 const m=document.getElementById(target);
 if(res.ok){location.href='/app';} else {m.className='msg err';m.textContent=res.data.error||'Something went wrong.';}});}
bind('login','/api/login','msg-login'); bind('register','/api/register','msg-register');
</script></body></html>"""

APP_PAGE = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>My planners · Willness</title><link rel="icon" href="/static/willness-logo.png">
<style>
body{margin:0;font-family:Nunito,'Segoe UI',system-ui,sans-serif;background:#f6f2ea;color:#2b2b2b}
header{background:#2b2b2b;color:#fff;padding:20px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px}
h1{font-family:Georgia,serif;margin:0;font-size:1.6rem} main{max-width:760px;margin:24px auto;padding:0 16px}
.card{background:#fff;border-radius:16px;padding:20px;box-shadow:0 6px 20px rgba(0,0,0,.06);margin-bottom:18px}
.ed{border-left:8px solid var(--c);} .btns a,.btns button{display:inline-block;margin:6px 8px 0 0;padding:9px 14px;border-radius:10px;
 font-weight:800;text-decoration:none;border:2px solid var(--c);color:var(--c);background:#fff;cursor:pointer;font:inherit}
.btns a.solid{background:var(--c);color:#fff}
input{padding:10px;border:2px solid #ddd;border-radius:10px;font:inherit;width:min(100%,360px)}
.msg{margin-top:8px;font-weight:700}.err{color:#b71c1c}.ok{color:#2e7d32}.muted{color:#666}
qr{display:block}
</style></head><body>
<header><div style="display:flex;align-items:center;gap:12px"><img src="/static/willness-logo.png" alt="Willness 2027" style="height:44px;background:#fff;border-radius:10px;padding:4px 8px"><h1>My planners</h1></div><div><span id="who"></span> &nbsp;<button onclick="logout()" style="background:#fff;color:#2b2b2b;border:0;border-radius:10px;padding:8px 12px;font:inherit;font-weight:800;cursor:pointer">Sign out</button></div></header>
<main>
 <div class="card">
  <h2 style="margin-top:0">Your editions</h2>
  <div id="list"><p class="muted">Loading…</p></div>
 </div>
 <div class="card">
  <h2 style="margin-top:0">Add a purchase</h2>
  <p class="muted">Paste the licence key from your Gumroad receipt and choose the edition you bought.</p>
  <form id="activate">
   <select name="edition" style="padding:10px;border:2px solid #ddd;border-radius:10px;font:inherit">
     <option value="vegetarian">Vegetarian (green)</option><option value="vegan">Vegan (orange)</option><option value="meat">Meat lovers (red)</option><option value="bundle">All-in-One Bundle</option>
   </select>
   <input name="license_key" placeholder="Licence key" required>
   <button style="margin-top:8px;background:#2b2b2b;color:#fff;border:0;border-radius:10px;padding:10px 16px;font:inherit;font-weight:800;cursor:pointer">Unlock</button>
  </form>
  <div class="msg" id="act-msg"></div>
 </div>
 <div class="card">
  <h2 style="margin-top:0">Share with a friend</h2>
  <p class="muted">Scan this code on any phone to open the app.</p>
  <img src="/qr.png" alt="QR code for the Willness app" width="180" height="180">
 </div>
</main>
<script>
const EDITIONS={vegetarian:{t:'Vegetarian Edition',c:'#2E8B57'},vegan:{t:'Vegan Edition',c:'#E8771E'},meat:{t:'Meat Lovers Edition',c:'#B71C1C'},bundle:{t:'All-in-One Bundle',c:'#2B2B2B'}};
async function load(){
 const me=await (await fetch('/api/me')).json();
 document.getElementById('who').textContent=me.email;
 const list=document.getElementById('list');
 if(!me.editions.length){list.innerHTML='<p class="muted">No editions unlocked yet. Add your licence key below.</p>';return;}
 list.innerHTML=me.editions.map(k=>`<div class="card ed" style="--c:${EDITIONS[k].c}">
   <h3 style="margin:0">${EDITIONS[k].t}</h3>
   <div class="btns">${k==='bundle'?'<a class="solid" href="/planner/bundle">Open planners</a><a href="/download/bundle">Download all (ZIP)</a>':'<a class="solid" href="/planner/'+k+'">Open planner</a><a href="/download/'+k+'">Download PDF</a>'}</div></div>`).join('');
}
document.getElementById('activate').addEventListener('submit',async e=>{e.preventDefault();
 const body=Object.fromEntries(new FormData(e.target));
 const r=await fetch('/api/activate',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
 const j=await r.json().catch(()=>({}));const m=document.getElementById('act-msg');
 if(r.ok){m.className='msg ok';m.textContent='Unlocked. Your planner is ready.';e.target.reset();load();}
 else{m.className='msg err';m.textContent=j.error||'Could not unlock.';}});
async function logout(){await fetch('/api/logout',{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'});location.href='/';}
load();
</script></body></html>"""


@app.route("/")
def index():
    if current_user():
        return redirect(url_for("member_app"))
    return LANDING


@app.route("/app")
def member_app():
    if current_user() is None:
        return redirect(url_for("index"))
    return APP_PAGE


@app.route("/planner/<edition>")
def planner(edition):
    user = require_user()
    require_edition(user, edition)
    if edition == "bundle":
        return bundle_chooser()
    return send_from_directory(PLANNER_DIR, f"{edition}.html")


def bundle_chooser():
    links = "".join(
        f'<a class="pick" style="--c:{EDITIONS[e]["colour"]}" href="/planner/{e}">'
        f'<strong>{EDITIONS[e]["title"]}</strong><span>Open planner</span></a>'
        for e in PLANNER_EDITIONS)
    return (f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>All-in-One Bundle · Willness</title>
<link rel="icon" href="/static/willness-logo.png">
<style>body{{font-family:system-ui,sans-serif;background:#fbf6ec;color:#2b2b2b;margin:0}}
header{{background:#2b2b2b;color:#fff;padding:18px 24px}}header a{{color:#fff}}
main{{max-width:720px;margin:32px auto;padding:0 20px}}h1{{font-size:26px;margin:0 0 8px}}
.pick{{display:flex;justify-content:space-between;align-items:center;background:var(--c);color:#fff;
text-decoration:none;border-radius:16px;padding:20px 22px;margin:14px 0;font-size:18px}}
.pick span{{font-weight:700;background:#fff;color:#2b2b2b;border-radius:30px;padding:8px 16px;font-size:15px}}
.zip{{display:inline-block;margin-top:12px;color:#2b2b2b;font-weight:700}}</style></head><body>
<header><a href="/app">&larr; My planners</a></header><main>
<h1>All-in-One Bundle</h1><p>Pick an edition to open its planner. Your ticks and crosses are saved to your account.</p>
{links}
<a class="zip" href="/download/bundle">Download all three PDFs (ZIP)</a>
</main></body></html>""")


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
