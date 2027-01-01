from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    jsonify,
    abort,
    Response,
)
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import csv
import io
import json
import os
import random

from questions import QUESTIONS

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "rpl-portal-secret-key-2027-change-in-prod")

ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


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


def load_users() -> dict:
    return _load_json("users.json", {})


def save_users(users: dict) -> None:
    _save_json("users.json", users)


def load_results() -> list:
    return _load_json("results.json", [])


def save_results(results: list) -> None:
    _save_json("results.json", results)


def load_exam_settings() -> dict:
    settings = _load_json("exam_settings.json", {})
    # Default semua paket aktif jika belum diatur
    for slug in EXAM_DEFS:
        if slug not in settings:
            settings[slug] = True
    return settings


def save_exam_settings(settings: dict) -> None:
    _save_json("exam_settings.json", settings)


COURSE_INFO = {
    "course": "Rekayasa Perangkat Lunak",
    "code": "IF-RPL-301",
    "semester": "Ganjil 2026/2027",
}

# Definisi paket evaluasi sesuai urutan materi RPL
EXAM_DEFS = {
    "tugas-1": {
        "slug": "tugas-1",
        "badge": "Tugas 1",
        "title": "Tugas 1: Pengantar RPL & SDLC",
        "subtitle": "Konsep dasar RPL, Software Crisis, SDLC, Waterfall, Spiral, Prototyping, V-Model, RAD, Incremental, dan RUP.",
        "duration_minutes": 30,
        "passing_score": 60,
        "topics": {"Pengantar RPL", "SDLC", "SDLC - Waterfall", "Model Proses"},
        "limit": 20,
    },
    "tugas-2": {
        "slug": "tugas-2",
        "badge": "Tugas 2",
        "title": "Tugas 2: Agile, Scrum & Rekayasa Kebutuhan",
        "subtitle": "Agile Manifesto, Scrum, Kanban, XP, SRS, User Story, INVEST, MoSCoW, validasi dan traceability kebutuhan.",
        "duration_minutes": 30,
        "passing_score": 60,
        "topics": {"Agile & Scrum", "Agile - XP", "Agile - Kanban", "Rekayasa Kebutuhan"},
        "limit": 20,
    },
    "tugas-3": {
        "slug": "tugas-3",
        "badge": "Tugas 3",
        "title": "Tugas 3: Pemodelan UML, DFD & ERD",
        "subtitle": "Use Case, Activity, Class, Sequence, State Machine, Deployment Diagram, Data Flow Diagram, dan ERD.",
        "duration_minutes": 40,
        "passing_score": 60,
        "topics": {"Pemodelan UML", "Pemodelan Terstruktur", "Pemodelan Data"},
        "limit": 25,
    },
    "tugas-4": {
        "slug": "tugas-4",
        "badge": "Tugas 4",
        "title": "Tugas 4: Desain, Arsitektur & Pengujian",
        "subtitle": "Coupling & Cohesion, SOLID, DRY, KISS, Design Patterns, MVC, Microservices, REST API, dan Pengujian Perangkat Lunak.",
        "duration_minutes": 40,
        "passing_score": 60,
        "topics": {
            "Desain Perangkat Lunak",
            "Design Pattern",
            "Arsitektur Perangkat Lunak",
            "Pengujian Perangkat Lunak",
        },
        "limit": 25,
    },
    "uts": {
        "slug": "uts",
        "badge": "UTS",
        "title": "Ujian Tengah Semester (UTS)",
        "subtitle": "Materi paruh pertama semester: Pengantar RPL, SDLC & Model Proses, Agile/Scrum, Rekayasa Kebutuhan, serta Pemodelan UML, DFD & ERD.",
        "duration_minutes": 75,
        "passing_score": 60,
        "topics": {
            "Pengantar RPL",
            "SDLC",
            "SDLC - Waterfall",
            "Model Proses",
            "Agile & Scrum",
            "Agile - XP",
            "Agile - Kanban",
            "Rekayasa Kebutuhan",
            "Pemodelan UML",
            "Pemodelan Terstruktur",
            "Pemodelan Data",
        },
        "limit": 50,
    },
    "uas": {
        "slug": "uas",
        "badge": "UAS",
        "title": "Ujian Akhir Semester (UAS)",
        "subtitle": "Bank soal komprehensif mencakup seluruh materi Rekayasa Perangkat Lunak dari awal sampai akhir (100 soal).",
        "duration_minutes": 120,
        "passing_score": 60,
        "topics": None,  # Semua materi dari awal sampai akhir
        "limit": 100,
    },
}


def get_exam_questions(slug: str, seed_key: str = None):
    """Mengambil soal paket tertentu. Jika seed_key diberikan, urutan soal diacak deterministik per akun."""
    exam_def = EXAM_DEFS.get(slug)
    if not exam_def:
        return []
    allowed_topics = exam_def["topics"]
    if allowed_topics is None:
        selected = list(QUESTIONS)
    else:
        selected = [q for q in QUESTIONS if q["topic"] in allowed_topics]

    limit = exam_def.get("limit")
    if limit is not None:
        selected = selected[:limit]

    if seed_key:
        rng = random.Random(f"{seed_key}:{slug}")
        rng.shuffle(selected)

    numbered = []
    for idx, q in enumerate(selected, start=1):
        numbered.append(
            {
                "id": idx,
                "orig_id": q["id"],
                "topic": q["topic"],
                "question": q["question"],
                "options": q["options"],
                "answer": q["answer"],
                "explanation": q["explanation"],
            }
        )
    return numbered


def build_exam_meta(slug: str, settings: dict = None):
    exam_def = EXAM_DEFS.get(slug)
    if not exam_def:
        return None
    if settings is None:
        settings = load_exam_settings()
    q_count = len(get_exam_questions(slug))
    return {
        **COURSE_INFO,
        "slug": exam_def["slug"],
        "badge": exam_def["badge"],
        "title": exam_def["title"],
        "subtitle": exam_def["subtitle"],
        "duration_minutes": exam_def["duration_minutes"],
        "passing_score": exam_def["passing_score"],
        "total_questions": q_count,
        "is_open": bool(settings.get(slug, True)),
    }


def calculate_grade(score: float) -> str:
    if score >= 85:
        return "A"
    if score >= 75:
        return "B"
    if score >= 65:
        return "C"
    if score >= 50:
        return "D"
    return "E"


def get_current_user():
    return session.get("user")


def is_admin_logged_in() -> bool:
    return bool(session.get("is_admin"))


# ----------------- AUTH MAHASISWA ----------------- #

@app.route("/register", methods=["GET", "POST"])
def register():
    if get_current_user():
        return redirect(url_for("index"))

    if request.method == "POST":
        nama = request.form.get("nama", "").strip()
        nim = request.form.get("nim", "").strip()
        kelas = request.form.get("kelas", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")

        if not nama or not nim or not kelas or not password:
            return render_template(
                "register.html",
                exam={**COURSE_INFO, "title": "Daftar Akun"},
                error="Mohon lengkapi semua kolom pendaftaran.",
                form_data={"nama": nama, "nim": nim, "kelas": kelas},
            )

        if len(password) < 4:
            return render_template(
                "register.html",
                exam={**COURSE_INFO, "title": "Daftar Akun"},
                error="Password minimal 4 karakter.",
                form_data={"nama": nama, "nim": nim, "kelas": kelas},
            )

        if password != confirm:
            return render_template(
                "register.html",
                exam={**COURSE_INFO, "title": "Daftar Akun"},
                error="Konfirmasi password tidak cocok.",
                form_data={"nama": nama, "nim": nim, "kelas": kelas},
            )

        users = load_users()
        if nim in users:
            return render_template(
                "register.html",
                exam={**COURSE_INFO, "title": "Daftar Akun"},
                error=f"NIM {nim} sudah terdaftar. Silakan login.",
                form_data={"nama": nama, "nim": nim, "kelas": kelas},
            )

        users[nim] = {
            "nama": nama,
            "nim": nim,
            "kelas": kelas,
            "role": "mahasiswa",
            "password_hash": generate_password_hash(password),
            "created_at": datetime.now().strftime("%d %B %Y, %H:%M WIB"),
        }
        save_users(users)

        session["user"] = {"nama": nama, "nim": nim, "kelas": kelas}
        return redirect(url_for("index"))

    return render_template(
        "register.html",
        exam={**COURSE_INFO, "title": "Daftar Akun"},
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    if get_current_user():
        return redirect(url_for("index"))

    if request.method == "POST":
        nim = request.form.get("nim", "").strip()
        password = request.form.get("password", "")

        users = load_users()
        user = users.get(nim)

        if not user or not check_password_hash(user["password_hash"], password):
            return render_template(
                "login.html",
                exam={**COURSE_INFO, "title": "Login Peserta"},
                error="NIM atau password salah.",
                nim=nim,
            )

        session["user"] = {
            "nama": user["nama"],
            "nim": user["nim"],
            "kelas": user["kelas"],
        }
        return redirect(url_for("index"))

    return render_template(
        "login.html",
        exam={**COURSE_INFO, "title": "Login Peserta"},
    )


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect(url_for("login"))


# ----------------- PORTAL UJIAN MAHASISWA ----------------- #

@app.route("/")
def index():
    user = get_current_user()
    if not user:
        return redirect(url_for("login"))

    settings = load_exam_settings()
    exam_list = [build_exam_meta(slug, settings) for slug in EXAM_DEFS]
    selected_slug = request.args.get("paket", "tugas-1")
    if selected_slug not in EXAM_DEFS:
        selected_slug = "tugas-1"
    error = request.args.get("error")
    all_results = load_results()
    my_results = [r for r in reversed(all_results) if r.get("nim") == user["nim"]]
    return render_template(
        "index.html",
        exam={**COURSE_INFO, "title": "Portal Evaluasi & Ujian"},
        exam_list=exam_list,
        selected_slug=selected_slug,
        student=user,
        my_results=my_results,
        error=error,
    )


@app.route("/start", methods=["POST"])
def start_exam():
    user = get_current_user()
    if not user:
        return redirect(url_for("login"))

    slug = request.form.get("exam_slug", "tugas-1").strip()
    if slug not in EXAM_DEFS:
        slug = "tugas-1"

    settings = load_exam_settings()
    if not settings.get(slug, True):
        return redirect(
            url_for(
                "index",
                paket=slug,
                error=f"Maaf, {EXAM_DEFS[slug]['badge']} sedang ditutup oleh admin.",
            )
        )

    return redirect(url_for("exam", slug=slug))


@app.route("/exam/<slug>")
def exam(slug: str):
    user = get_current_user()
    if not user:
        return redirect(url_for("login"))

    exam_meta = build_exam_meta(slug)
    if not exam_meta:
        abort(404)

    if not exam_meta["is_open"]:
        return redirect(
            url_for(
                "index",
                paket=slug,
                error=f"Maaf, {exam_meta['badge']} sedang ditutup oleh admin.",
            )
        )

    questions = get_exam_questions(slug, seed_key=user["nim"])
    safe_questions = [
        {
            "id": q["id"],
            "topic": q["topic"],
            "question": q["question"],
            "options": q["options"],
        }
        for q in questions
    ]
    return render_template(
        "exam.html",
        exam=exam_meta,
        student=user,
        questions=safe_questions,
    )


@app.route("/submit/<slug>", methods=["POST"])
def submit_exam(slug: str):
    user = get_current_user()
    if not user:
        return redirect(url_for("login"))

    exam_meta = build_exam_meta(slug)
    if not exam_meta:
        abort(404)

    questions = get_exam_questions(slug, seed_key=user["nim"])
    answers_raw = request.form.get("answers_json", "{}")
    try:
        submitted_answers = json.loads(answers_raw)
    except json.JSONDecodeError:
        submitted_answers = {}

    correct_count = 0
    wrong_count = 0
    unanswered_count = 0
    details = []

    for q in questions:
        qid = str(q["id"])
        user_answer = submitted_answers.get(qid, "")
        correct_answer = q["answer"]

        if not user_answer:
            status = "unanswered"
            unanswered_count += 1
        elif user_answer == correct_answer:
            status = "correct"
            correct_count += 1
        else:
            status = "wrong"
            wrong_count += 1

        details.append(
            {
                "id": q["id"],
                "topic": q["topic"],
                "question": q["question"],
                "options": q["options"],
                "user_answer": user_answer,
                "correct_answer": correct_answer,
                "status": status,
                "explanation": q["explanation"],
            }
        )

    total = len(questions)
    score = round((correct_count / total) * 100, 1) if total > 0 else 0
    grade = calculate_grade(score)
    passed = score >= exam_meta["passing_score"]
    submitted_at = datetime.now().strftime("%d %B %Y, %H:%M WIB")

    result = {
        "score": score,
        "grade": grade,
        "passed": passed,
        "correct": correct_count,
        "wrong": wrong_count,
        "unanswered": unanswered_count,
        "total": total,
        "submitted_at": submitted_at,
        "details": details,
    }

    # Simpan ringkasan hasil untuk dilihat di panel Admin
    all_results = load_results()
    all_results.append(
        {
            "nama": user["nama"],
            "nim": user["nim"],
            "kelas": user["kelas"],
            "exam_slug": slug,
            "exam_badge": exam_meta["badge"],
            "exam_title": exam_meta["title"],
            "correct": correct_count,
            "wrong": wrong_count,
            "unanswered": unanswered_count,
            "total": total,
            "score": score,
            "grade": grade,
            "passed": passed,
            "submitted_at": submitted_at,
        }
    )
    save_results(all_results)

    return render_template(
        "result.html",
        exam=exam_meta,
        student=user,
        result=result,
    )


# ----------------- PANEL ADMIN ----------------- #

VALID_ROLES = ("mahasiswa", "dosen", "admin")


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if is_admin_logged_in():
        return redirect(url_for("admin_dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session["is_admin"] = True
            session["admin_name"] = "Administrator"
            return redirect(url_for("admin_dashboard"))

        # Dukung login ke panel admin untuk akun dengan role 'admin' atau 'dosen'
        users = load_users()
        u = users.get(username)
        if u and u.get("role") in ("admin", "dosen") and check_password_hash(u["password_hash"], password):
            session["is_admin"] = True
            session["admin_name"] = u.get("nama", username)
            return redirect(url_for("admin_dashboard"))

        return render_template(
            "admin_login.html",
            exam={**COURSE_INFO, "title": "Login Admin"},
            error="Username atau password admin salah.",
            username=username,
        )

    return render_template(
        "admin_login.html",
        exam={**COURSE_INFO, "title": "Login Admin"},
    )


@app.route("/admin/logout")
def admin_logout():
    session.pop("is_admin", None)
    return redirect(url_for("admin_login"))


@app.route("/admin")
def admin_dashboard():
    if not is_admin_logged_in():
        return redirect(url_for("admin_login"))

    settings = load_exam_settings()
    exam_list = [build_exam_meta(slug, settings) for slug in EXAM_DEFS]
    users = load_users()
    all_results = load_results()

    avg_score = (
        round(sum(r.get("score", 0) for r in all_results) / len(all_results), 1)
        if all_results
        else 0
    )
    open_count = sum(1 for e in exam_list if e["is_open"])

    stats = {
        "total_users": len(users),
        "total_submissions": len(all_results),
        "avg_score": avg_score,
        "open_exams": open_count,
        "total_exams": len(exam_list),
    }

    return render_template(
        "admin.html",
        exam={**COURSE_INFO, "title": "Panel Admin"},
        exam_list=exam_list,
        stats=stats,
    )


@app.route("/admin/users")
def admin_users():
    if not is_admin_logged_in():
        return redirect(url_for("admin_login"))

    users = load_users()
    users_list = [
        {
            "nim": nim,
            "nama": u.get("nama", ""),
            "kelas": u.get("kelas", ""),
            "role": u.get("role", "mahasiswa"),
            "created_at": u.get("created_at", "-"),
        }
        for nim, u in sorted(users.items(), key=lambda x: x[0])
    ]

    return render_template(
        "admin_users.html",
        exam={**COURSE_INFO, "title": "Manajemen User & Role"},
        users_list=users_list,
        roles=VALID_ROLES,
        msg=request.args.get("msg"),
        err=request.args.get("err"),
    )


@app.route("/admin/results")
def admin_results():
    if not is_admin_logged_in():
        return redirect(url_for("admin_login"))

    settings = load_exam_settings()
    exam_list = [build_exam_meta(slug, settings) for slug in EXAM_DEFS]
    all_results = load_results()

    filter_slug = request.args.get("paket", "").strip()
    search_q = request.args.get("q", "").strip().lower()

    filtered = list(reversed(all_results))
    if filter_slug and filter_slug in EXAM_DEFS:
        filtered = [r for r in filtered if r.get("exam_slug") == filter_slug]
    if search_q:
        filtered = [
            r
            for r in filtered
            if search_q in r.get("nama", "").lower()
            or search_q in r.get("nim", "").lower()
            or search_q in r.get("kelas", "").lower()
        ]

    return render_template(
        "admin_results.html",
        exam={**COURSE_INFO, "title": "Hasil Ujian"},
        exam_list=exam_list,
        results=filtered,
        filter_slug=filter_slug,
        search_q=request.args.get("q", "").strip(),
    )


@app.route("/admin/users/create", methods=["POST"])
def admin_create_user():
    if not is_admin_logged_in():
        return redirect(url_for("admin_login"))

    nama = request.form.get("nama", "").strip()
    nim = request.form.get("nim", "").strip()
    kelas = request.form.get("kelas", "").strip()
    role = request.form.get("role", "mahasiswa").strip()
    password = request.form.get("password", "")

    if not nama or not nim or not kelas or not password:
        return redirect(url_for("admin_users", err="Lengkapi semua kolom tambah user."))
    if role not in VALID_ROLES:
        role = "mahasiswa"
    if len(password) < 4:
        return redirect(url_for("admin_users", err="Password minimal 4 karakter."))

    users = load_users()
    if nim in users:
        return redirect(url_for("admin_users", err=f"NIM {nim} sudah terdaftar."))

    users[nim] = {
        "nama": nama,
        "nim": nim,
        "kelas": kelas,
        "role": role,
        "password_hash": generate_password_hash(password),
        "created_at": datetime.now().strftime("%d %B %Y, %H:%M WIB"),
    }
    save_users(users)
    return redirect(url_for("admin_users", msg=f"User {nama} ({nim}) berhasil ditambahkan."))


@app.route("/admin/users/<nim>/update", methods=["POST"])
def admin_update_user(nim: str):
    if not is_admin_logged_in():
        return redirect(url_for("admin_login"))

    users = load_users()
    if nim not in users:
        return redirect(url_for("admin_users", err=f"User {nim} tidak ditemukan."))

    nama = request.form.get("nama", "").strip()
    kelas = request.form.get("kelas", "").strip()
    role = request.form.get("role", "mahasiswa").strip()
    new_password = request.form.get("password", "")

    if nama:
        users[nim]["nama"] = nama
    if kelas:
        users[nim]["kelas"] = kelas
    if role in VALID_ROLES:
        users[nim]["role"] = role
    if new_password:
        if len(new_password) < 4:
            return redirect(url_for("admin_users", err="Password baru minimal 4 karakter."))
        users[nim]["password_hash"] = generate_password_hash(new_password)

    save_users(users)
    return redirect(url_for("admin_users", msg=f"User {nim} berhasil diperbarui."))


@app.route("/admin/users/<nim>/delete", methods=["POST"])
def admin_delete_user(nim: str):
    if not is_admin_logged_in():
        return redirect(url_for("admin_login"))

    users = load_users()
    if nim in users:
        del users[nim]
        save_users(users)
        return redirect(url_for("admin_users", msg=f"User {nim} berhasil dihapus."))
    return redirect(url_for("admin_users", err=f"User {nim} tidak ditemukan."))


@app.route("/admin/toggle/<slug>", methods=["POST"])
def admin_toggle_exam(slug: str):
    if not is_admin_logged_in():
        return redirect(url_for("admin_login"))
    if slug not in EXAM_DEFS:
        abort(404)

    settings = load_exam_settings()
    settings[slug] = not bool(settings.get(slug, True))
    save_exam_settings(settings)
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/export")
def admin_export_csv():
    if not is_admin_logged_in():
        return redirect(url_for("admin_login"))

    results = load_results()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        ["Waktu Selesai", "Nama", "NIM", "Kelas", "Paket", "Benar", "Salah", "Kosong", "Total", "Skor", "Grade", "Status"]
    )
    for r in results:
        writer.writerow(
            [
                r.get("submitted_at", ""),
                r.get("nama", ""),
                r.get("nim", ""),
                r.get("kelas", ""),
                r.get("exam_badge", ""),
                r.get("correct", 0),
                r.get("wrong", 0),
                r.get("unanswered", 0),
                r.get("total", 0),
                r.get("score", 0),
                r.get("grade", ""),
                "LULUS" if r.get("passed") else "TIDAK LULUS",
            ]
        )

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=hasil_ujian_rpl.csv"},
    )


@app.route("/admin/results/clear", methods=["POST"])
def admin_clear_results():
    if not is_admin_logged_in():
        return redirect(url_for("admin_login"))
    save_results([])
    return redirect(url_for("admin_results"))


@app.route("/api/health")
def health():
    return jsonify(
        {
            "status": "ok",
            "app": "Portal Evaluasi & Ujian RPL",
            "total_bank_questions": len(QUESTIONS),
            "exams": {slug: len(get_exam_questions(slug)) for slug in EXAM_DEFS},
        }
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)
