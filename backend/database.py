"""SQLite storage for the Aman prototype. All suspect matches are unverified allegations."""
import os
import sqlite3
import json
from contextlib import contextmanager
from datetime import datetime, timezone

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "aman.db")

# Synthetic demo records only; these identifiers are not real-person records.
SEED = [
    ("demo_account_01", "ابتزاز بصور"),
    ("demo_account_02", "نصب استثمار"),
    ("demo_account_03", "انتحال صفة أمنية"),
]


@contextmanager
def _conn():
    conn = sqlite3.connect(DB_PATH, timeout=15)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    with _conn() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS scammer_patterns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            identifier TEXT NOT NULL,
            category TEXT NOT NULL,
            allegation_status TEXT NOT NULL DEFAULT 'unverified',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )""")

        conn.execute("""CREATE TABLE IF NOT EXISTS cases (
            id TEXT PRIMARY KEY,
            case_type TEXT,
            summary TEXT,
            suspect_identifier TEXT,
            evidence_json TEXT NOT NULL DEFAULT '[]',
            created_at TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'draft'
        )""")

        conn.execute("""CREATE TABLE IF NOT EXISTS chat_sessions (
            session_id TEXT PRIMARY KEY,
            history_json TEXT NOT NULL DEFAULT '[]',
            updated_at TEXT NOT NULL
        )""")

        conn.execute("""CREATE TABLE IF NOT EXISTS chat_memory (
            session_id TEXT PRIMARY KEY,
            summary TEXT NOT NULL DEFAULT '',
            updated_at TEXT NOT NULL
        )""")

        count = conn.execute("SELECT COUNT(*) FROM scammer_patterns").fetchone()[0]
        if count == 0:
            conn.executemany(
                "INSERT INTO scammer_patterns(identifier, category) VALUES (?, ?)",
                [(ident.lower(), cat) for ident, cat in SEED],
            )



def find_pattern(identifier: str):
    if not identifier or not identifier.strip():
        return {"found": False, "count": 0, "category": None, "status": "unverified"}
    clean_id = identifier.strip().lower()[:255]
    with _conn() as conn:
        row = conn.execute(
            "SELECT COUNT(*) AS n, MAX(category) AS category FROM scammer_patterns WHERE identifier = ?",
            (clean_id,),
        ).fetchone()
    return {"found": row["n"] > 0, "count": int(row["n"]), "category": row["category"], "status": "unverified"}


def check_and_record_pattern(identifier: str, category: str = "غير محدد"):
    if not identifier or not identifier.strip():
        return {"found": False, "count": 0, "category": None, "status": "unverified"}
    clean_id = identifier.strip().lower()[:255]
    with _conn() as conn:
        existing = conn.execute(
            "SELECT COUNT(*) AS n, MAX(category) AS category FROM scammer_patterns WHERE identifier = ?",
            (clean_id,),
        ).fetchone()
        conn.execute(
            "INSERT INTO scammer_patterns(identifier, category, allegation_status) VALUES (?, ?, 'unverified')",
            (clean_id, category[:100]),
        )
    return {
        "found": existing["n"] > 0,
        "count": int(existing["n"]) + 1,
        "category": existing["category"] or category,
        "status": "unverified",
    }


def save_case(case_id: str, case_type: str, summary: str, suspect_identifier=None, evidence=None):
    with _conn() as conn:
        conn.execute(
            "INSERT OR REPLACE INTO cases(id, case_type, summary, suspect_identifier, evidence_json, created_at, status) VALUES (?, ?, ?, ?, ?, ?, 'draft')",
            (case_id, case_type, summary, suspect_identifier, json.dumps(evidence or [], ensure_ascii=False), datetime.now(timezone.utc).isoformat()),
        )


def list_cases(limit=50):
    with _conn() as conn:
        rows = conn.execute(
            "SELECT id, case_type, summary, suspect_identifier, created_at, status FROM cases ORDER BY created_at DESC LIMIT ?",
            (max(1, min(int(limit), 100)),),
        ).fetchall()
    return [dict(row) for row in rows]


def load_history(session_id: str):
    with _conn() as conn:
        row = conn.execute("SELECT history_json FROM chat_sessions WHERE session_id = ?", (session_id,)).fetchone()
    if not row:
        return []
    try:
        return json.loads(row["history_json"])
    except (TypeError, json.JSONDecodeError):
        return []


def save_history(session_id: str, history):
    with _conn() as conn:
        conn.execute(
            "INSERT INTO chat_sessions(session_id, history_json, updated_at) VALUES (?, ?, ?) ON CONFLICT(session_id) DO UPDATE SET history_json=excluded.history_json, updated_at=excluded.updated_at",
            (session_id, json.dumps(history[-30:], ensure_ascii=False), datetime.now(timezone.utc).isoformat()),
        )

def load_memory(session_id: str):
    with _conn() as conn:
        row = conn.execute(
            "SELECT summary FROM chat_memory WHERE session_id = ?",
            (session_id,),
        ).fetchone()

    return row["summary"] if row else ""


def save_memory(session_id: str, summary: str):
    clean_summary = (summary or "").strip()[:12000]

    with _conn() as conn:
        conn.execute(
            """
            INSERT INTO chat_memory(session_id, summary, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(session_id) DO UPDATE SET
                summary = excluded.summary,
                updated_at = excluded.updated_at
            """,
            (
                session_id,
                clean_summary,
                datetime.now(timezone.utc).isoformat(),
            ),
        )