"""Adapter penyimpanan data: otomatis memakai Turso (libSQL HTTP API) jika
TURSO_DATABASE_URL & TURSO_AUTH_TOKEN diset, dan fallback ke file JSON lokal jika tidak.
"""

import json
import os
import urllib.request
import urllib.error

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

TURSO_DATABASE_URL = os.environ.get("TURSO_DATABASE_URL", "").strip().rstrip("/")
if TURSO_DATABASE_URL.startswith("libsql://"):
    TURSO_DATABASE_URL = "https://" + TURSO_DATABASE_URL[len("libsql://"):]
TURSO_AUTH_TOKEN = os.environ.get("TURSO_AUTH_TOKEN", "").strip()

_SCHEMA_INITIALIZED = False


def is_turso_enabled() -> bool:
    return bool(TURSO_DATABASE_URL and TURSO_AUTH_TOKEN)


def _turso_arg(value):
    if value is None:
        return {"type": "null"}
    if isinstance(value, bool):
        return {"type": "integer", "value": "1" if value else "0"}
    if isinstance(value, int):
        return {"type": "integer", "value": str(value)}
    if isinstance(value, float):
        return {"type": "float", "value": value}
    return {"type": "text", "value": str(value)}


def _turso_execute(sql: str, args=None):
    url = f"{TURSO_DATABASE_URL}/v2/pipeline"
    stmt = {"sql": sql}
    if args:
        stmt["args"] = [_turso_arg(a) for a in args]

    payload = {
        "requests": [
            {"type": "execute", "stmt": stmt},
            {"type": "close"},
        ]
    }
    headers = {
        "Authorization": f"Bearer {TURSO_AUTH_TOKEN}",
        "Content-Type": "application/json",
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    first = data["results"][0]
    if first["type"] == "error":
        raise RuntimeError(first["error"].get("message", "Turso query error"))

    res = first["response"]["result"]
    cols = [c["name"] for c in res.get("cols", [])]
    rows = []
    for raw_row in res.get("rows", []):
        row = {}
        for col_name, cell in zip(cols, raw_row):
            ctype = cell.get("type")
            val = cell.get("value")
            if ctype == "null":
                row[col_name] = None
            elif ctype == "integer":
                row[col_name] = int(val)
            elif ctype == "float":
                row[col_name] = float(val)
            else:
                row[col_name] = val
        rows.append(row)
    return rows


def ensure_schema():
    global _SCHEMA_INITIALIZED
    if _SCHEMA_INITIALIZED or not is_turso_enabled():
        return
    _turso_execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            nim TEXT PRIMARY KEY,
            nama TEXT NOT NULL,
            kelas TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'mahasiswa',
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    _turso_execute(
        """
        CREATE TABLE IF NOT EXISTS exam_settings (
            slug TEXT PRIMARY KEY,
            is_open INTEGER NOT NULL DEFAULT 1
        )
        """
    )
    _turso_execute(
        """
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            nim TEXT NOT NULL,
            kelas TEXT NOT NULL,
            exam_slug TEXT NOT NULL,
            exam_badge TEXT NOT NULL,
            exam_title TEXT NOT NULL,
            correct INTEGER NOT NULL DEFAULT 0,
            wrong INTEGER NOT NULL DEFAULT 0,
            unanswered INTEGER NOT NULL DEFAULT 0,
            total INTEGER NOT NULL DEFAULT 0,
            score REAL NOT NULL DEFAULT 0,
            grade TEXT NOT NULL,
            passed INTEGER NOT NULL DEFAULT 0,
            submitted_at TEXT NOT NULL
        )
        """
    )
    _SCHEMA_INITIALIZED = True


# ----------------- LOCAL JSON FALLBACK ----------------- #

def _resolve_data_file(filename: str) -> str:
    local_path = os.path.join(BASE_DIR, filename)
    tmp_path = f"/tmp/rpl_{filename}"
    try:
        if os.path.exists(local_path):
            with open(local_path, "a", encoding="utf-8"):
                pass
            return local_path
        with open(local_path, "w", encoding="utf-8") as f:
            f.write("{}")
        return local_path
    except OSError:
        return tmp_path


def _load_json(filename: str, default):
    path = _resolve_data_file(filename)
    if not os.path.exists(path):
        return default
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, type(default)) else default
    except (OSError, json.JSONDecodeError):
        return default


def _save_json(filename: str, data) -> None:
    path = _resolve_data_file(filename)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ----------------- USERS ----------------- #

def get_all_users() -> dict:
    if is_turso_enabled():
        try:
            ensure_schema()
            rows = _turso_execute("SELECT * FROM users")
            return {r["nim"]: r for r in rows}
        except Exception as e:
            print(f"[Turso get_all_users error]: {e}")
    return _load_json("users.json", {})


def get_user(nim: str):
    if is_turso_enabled():
        try:
            ensure_schema()
            rows = _turso_execute("SELECT * FROM users WHERE nim = ?", [nim])
            return rows[0] if rows else None
        except Exception as e:
            print(f"[Turso get_user error]: {e}")
    return _load_json("users.json", {}).get(nim)


def upsert_user(user: dict) -> None:
    if is_turso_enabled():
        try:
            ensure_schema()
            _turso_execute(
                """
                INSERT INTO users (nim, nama, kelas, role, password_hash, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(nim) DO UPDATE SET
                    nama = excluded.nama,
                    kelas = excluded.kelas,
                    role = excluded.role,
                    password_hash = excluded.password_hash
                """,
                [
                    user["nim"],
                    user["nama"],
                    user["kelas"],
                    user.get("role", "mahasiswa"),
                    user["password_hash"],
                    user.get("created_at", ""),
                ],
            )
            return
        except Exception as e:
            print(f"[Turso upsert_user error]: {e}")
    users = _load_json("users.json", {})
    users[user["nim"]] = user
    _save_json("users.json", users)


def delete_user(nim: str) -> bool:
    if is_turso_enabled():
        try:
            ensure_schema()
            _turso_execute("DELETE FROM users WHERE nim = ?", [nim])
            return True
        except Exception as e:
            print(f"[Turso delete_user error]: {e}")
    users = _load_json("users.json", {})
    if nim in users:
        del users[nim]
        _save_json("users.json", users)
        return True
    return False


# ----------------- EXAM SETTINGS ----------------- #

def get_exam_settings(default_slugs) -> dict:
    settings = None
    if is_turso_enabled():
        try:
            ensure_schema()
            rows = _turso_execute("SELECT slug, is_open FROM exam_settings")
            settings = {r["slug"]: bool(r["is_open"]) for r in rows}
        except Exception as e:
            print(f"[Turso get_exam_settings error]: {e}")
    if settings is None:
        settings = _load_json("exam_settings.json", {})
    for slug in default_slugs:
        if slug not in settings:
            settings[slug] = True
    return settings


def set_exam_setting(slug: str, is_open: bool) -> None:
    if is_turso_enabled():
        try:
            ensure_schema()
            _turso_execute(
                """
                INSERT INTO exam_settings (slug, is_open)
                VALUES (?, ?)
                ON CONFLICT(slug) DO UPDATE SET is_open = excluded.is_open
                """,
                [slug, bool(is_open)],
            )
            return
        except Exception as e:
            print(f"[Turso set_exam_setting error]: {e}")
    settings = _load_json("exam_settings.json", {})
    settings[slug] = bool(is_open)
    _save_json("exam_settings.json", settings)


# ----------------- RESULTS ----------------- #

def get_all_results() -> list:
    if is_turso_enabled():
        try:
            ensure_schema()
            rows = _turso_execute("SELECT * FROM results ORDER BY id ASC")
            for r in rows:
                r["passed"] = bool(r.get("passed", 0))
            return rows
        except Exception as e:
            print(f"[Turso get_all_results error]: {e}")
    return _load_json("results.json", [])


def add_result(result_row: dict) -> None:
    if is_turso_enabled():
        try:
            ensure_schema()
            _turso_execute(
                """
                INSERT INTO results
                    (nama, nim, kelas, exam_slug, exam_badge, exam_title,
                     correct, wrong, unanswered, total, score, grade, passed, submitted_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                [
                    result_row["nama"],
                    result_row["nim"],
                    result_row["kelas"],
                    result_row["exam_slug"],
                    result_row["exam_badge"],
                    result_row["exam_title"],
                    result_row["correct"],
                    result_row["wrong"],
                    result_row["unanswered"],
                    result_row["total"],
                    result_row["score"],
                    result_row["grade"],
                    bool(result_row["passed"]),
                    result_row["submitted_at"],
                ],
            )
            return
        except Exception as e:
            print(f"[Turso add_result error]: {e}")
    results = _load_json("results.json", [])
    results.append(result_row)
    _save_json("results.json", results)


def clear_results() -> None:
    if is_turso_enabled():
        try:
            ensure_schema()
            _turso_execute("DELETE FROM results")
            return
        except Exception as e:
            print(f"[Turso clear_results error]: {e}")
    _save_json("results.json", [])
