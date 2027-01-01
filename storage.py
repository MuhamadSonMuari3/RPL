"""Adapter penyimpanan data: otomatis memakai Supabase REST API jika
SUPABASE_URL & SUPABASE_KEY diset, dan fallback ke file JSON lokal jika tidak.
"""

import json
import os
import urllib.request
import urllib.error

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SUPABASE_URL = os.environ.get("SUPABASE_URL", "").strip().rstrip("/")
if SUPABASE_URL.endswith("/rest/v1"):
    SUPABASE_URL = SUPABASE_URL[:-len("/rest/v1")].rstrip("/")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY", "").strip()  # Gunakan Service Role Key di Vercel env


def is_supabase_enabled() -> bool:
    return bool(SUPABASE_URL and SUPABASE_KEY)


def _sb_request(method: str, path: str, payload=None, extra_headers=None):
    url = f"{SUPABASE_URL}/rest/v1/{path}"
    headers = {
        "apikey": SUPABASE_KEY,
        "Content-Type": "application/json",
        "User-Agent": "rpl-exam-portal/1.0",
    }
    # Key lama (JWT) memakai Authorization Bearer; key baru (sb_secret_/sb_publishable_) cukup lewat apikey
    if SUPABASE_KEY.startswith("eyJ"):
        headers["Authorization"] = f"Bearer {SUPABASE_KEY}"
    if extra_headers:
        headers.update(extra_headers)
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=10) as resp:
        raw = resp.read().decode("utf-8")
        return json.loads(raw) if raw else None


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
    if is_supabase_enabled():
        try:
            rows = _sb_request("GET", "users?select=*") or []
            return {r["nim"]: r for r in rows}
        except Exception as e:
            print(f"[Supabase get_all_users error]: {e}")
    return _load_json("users.json", {})


def get_user(nim: str):
    if is_supabase_enabled():
        try:
            rows = _sb_request("GET", f"users?nim=eq.{urllib.request.quote(nim)}&select=*") or []
            return rows[0] if rows else None
        except Exception as e:
            print(f"[Supabase get_user error]: {e}")
    return _load_json("users.json", {}).get(nim)


def upsert_user(user: dict) -> None:
    if is_supabase_enabled():
        try:
            _sb_request(
                "POST",
                "users?on_conflict=nim",
                payload=user,
                extra_headers={"Prefer": "resolution=merge-duplicates,return=minimal"},
            )
            return
        except Exception as e:
            print(f"[Supabase upsert_user error]: {e}")
    users = _load_json("users.json", {})
    users[user["nim"]] = user
    _save_json("users.json", users)


def delete_user(nim: str) -> bool:
    if is_supabase_enabled():
        try:
            _sb_request("DELETE", f"users?nim=eq.{urllib.request.quote(nim)}")
            return True
        except Exception as e:
            print(f"[Supabase delete_user error]: {e}")
    users = _load_json("users.json", {})
    if nim in users:
        del users[nim]
        _save_json("users.json", users)
        return True
    return False


# ----------------- EXAM SETTINGS ----------------- #

def get_exam_settings(default_slugs) -> dict:
    settings = None
    if is_supabase_enabled():
        try:
            rows = _sb_request("GET", "exam_settings?select=*") or []
            settings = {r["slug"]: bool(r["is_open"]) for r in rows}
        except Exception as e:
            print(f"[Supabase get_exam_settings error]: {e}")
    if settings is None:
        settings = _load_json("exam_settings.json", {})
    for slug in default_slugs:
        if slug not in settings:
            settings[slug] = True
    return settings


def set_exam_setting(slug: str, is_open: bool) -> None:
    if is_supabase_enabled():
        try:
            _sb_request(
                "POST",
                "exam_settings?on_conflict=slug",
                payload={"slug": slug, "is_open": bool(is_open)},
                extra_headers={"Prefer": "resolution=merge-duplicates,return=minimal"},
            )
            return
        except Exception as e:
            print(f"[Supabase set_exam_setting error]: {e}")
    settings = _load_json("exam_settings.json", {})
    settings[slug] = bool(is_open)
    _save_json("exam_settings.json", settings)


# ----------------- RESULTS ----------------- #

def get_all_results() -> list:
    if is_supabase_enabled():
        try:
            return _sb_request("GET", "results?select=*&order=id.asc") or []
        except Exception as e:
            print(f"[Supabase get_all_results error]: {e}")
    return _load_json("results.json", [])


def add_result(result_row: dict) -> None:
    if is_supabase_enabled():
        try:
            _sb_request(
                "POST",
                "results",
                payload=result_row,
                extra_headers={"Prefer": "return=minimal"},
            )
            return
        except Exception as e:
            print(f"[Supabase add_result error]: {e}")
    results = _load_json("results.json", [])
    results.append(result_row)
    _save_json("results.json", results)


def clear_results() -> None:
    if is_supabase_enabled():
        try:
            _sb_request("DELETE", "results?id=gte.0")
            return
        except Exception as e:
            print(f"[Supabase clear_results error]: {e}")
    _save_json("results.json", [])
