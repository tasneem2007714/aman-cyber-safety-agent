"""حسابات الاسترجاع لوضع التمويه. لا تحتاج مكتبات إضافية.
في main.py أضيفي سطرين:
    from auth import router as auth_router
    app.include_router(auth_router)
"""
import os, re, time, hmac, hashlib, sqlite3, secrets
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/auth", tags=["auth"])
DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "aman_users.db")
ITER = 200_000
_attempts = {}  # email -> [timestamps]  (حماية من التخمين)

def _conn():
    c = sqlite3.connect(DB)
    c.execute("CREATE TABLE IF NOT EXISTS users (email TEXT PRIMARY KEY, salt TEXT, pw_hash TEXT, created REAL)")
    return c

def _hash(pw, salt):
    return hashlib.pbkdf2_hmac("sha256", pw.encode(), bytes.fromhex(salt), ITER).hex()

class Creds(BaseModel):
    email: str
    password: str

def _norm(email):
    e = email.strip().lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", e):
        raise HTTPException(400, "invalid_email")
    return e

@router.post("/register")
def register(c: Creds):
    email = _norm(c.email)
    if len(c.password) < 8:
        raise HTTPException(400, "weak_password")
    salt = secrets.token_hex(16)
    conn = _conn()
    try:
        conn.execute("INSERT INTO users VALUES (?,?,?,?)", (email, salt, _hash(c.password, salt), time.time()))
        conn.commit()
    except sqlite3.IntegrityError:
        raise HTTPException(409, "email_exists")
    finally:
        conn.close()
    return {"ok": True}

@router.post("/login")
def login(c: Creds):
    email = _norm(c.email)
    now = time.time()
    recent = [t for t in _attempts.get(email, []) if now - t < 900]
    if len(recent) >= 5:
        raise HTTPException(429, "too_many_attempts")
    conn = _conn()
    row = conn.execute("SELECT salt, pw_hash FROM users WHERE email=?", (email,)).fetchone()
    conn.close()
    ok = bool(row) and hmac.compare_digest(_hash(c.password, row[0]), row[1])
    if not ok:
        _attempts[email] = recent + [now]
        raise HTTPException(401, "invalid_credentials")
    _attempts.pop(email, None)
    return {"ok": True}
