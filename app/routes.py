from flask import Blueprint, current_app, jsonify, render_template, request, session

from app.config import Config
from app.db import DatabaseError, get_connection, reset_database

bp = Blueprint("novapay", __name__)


def _normalize_answer(val: str) -> str:
    cleaned = val.strip()
    if cleaned.upper().startswith("FLAG{") and cleaned.endswith("}"):
        cleaned = cleaned[5:-1].strip()
    cleaned = cleaned.replace("₺", "").replace("TL", "").replace("tl", "")
    cleaned = cleaned.replace(" ", "").replace("-", "").replace(".", "").replace(",", "").upper()
    return cleaned


# Gerçek veritabanından elde edilen kanıt değerleri (Hesap No, Gizli SWIFT Kodu, Genel Müdür Maaşı)
_STAGE_ANSWERS = {
    "10482509": 1,
    "TR890009900000101048250900": 1,
    "SWF884920": 2,
    "850000": 3,
}


def _get_param(name: str, default: str = "") -> str:
    if request.is_json:
        data = request.get_json(silent=True) or {}
        val = data.get(name, default)
        return "" if val is None else str(val)
    if name in request.form:
        return str(request.form.get(name, default))
    return str(request.args.get(name, default))


def _beginner_sql_input(raw: str) -> str:
    """Akıllı tırnakları düzeltir ve '--' sonrasındaki boşluğu unutan katılımcılar için kolaylık sağlar."""
    normalized = raw.replace("’", "'").replace("‘", "'").strip()
    if normalized.endswith("--"):
        return normalized + " "
    return normalized


@bp.after_app_request
def apply_security_headers(response):
    response.headers["Cache-Control"] = "no-store"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self'; "
        "img-src 'self' data:; "
        "font-src 'self'; "
        "connect-src 'self'; "
        "frame-ancestors 'none'; "
        "base-uri 'self'; "
        "form-action 'self'"
    )
    return response


@bp.route("/healthz", methods=["GET"])
def healthz():
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.execute("SELECT 1 AS ok")
        cur.fetchone()
        return jsonify({"status": "healthy", "service": "siberbank-web"}), 200
    finally:
        conn.close()


@bp.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@bp.route("/api/v1/auth/session", methods=["GET"])
def current_session():
    user = session.get("bank_user")
    if not user:
        return jsonify({"authenticated": False}), 200
    return jsonify({"authenticated": True, "user": user}), 200


@bp.route("/api/v1/auth/logout", methods=["POST"])
def logout():
    session.pop("bank_user", None)
    return jsonify({"ok": True}), 200


# ============================================================================
# SENARYO 1: İNTERNET ŞUBESİ GİRİŞİ (E-posta ile Giriş -> Login Bypass)
# ============================================================================
@bp.route("/api/v1/auth/login", methods=["POST"])
def auth_login():
    email = _get_param("email") or _get_param("username")
    password = _get_param("password")

    conn = get_connection()
    try:
        cur = conn.cursor()
        if Config.SECURE_MODE:
            sql = (
                "SELECT id, email, account_no, full_name, role_title, branch_name, iban, balance_try "
                "FROM users WHERE email = %s AND password = %s"
            )
            cur.execute(sql, [email, password])
        else:
            e_in = _beginner_sql_input(email)
            p_in = _beginner_sql_input(password)
            sql = (
                "SELECT id, email, account_no, full_name, role_title, branch_name, iban, balance_try "
                f"FROM users WHERE email = '{e_in}' AND password = '{p_in}'"
            )
            cur.execute(sql)

        row = cur.fetchone()
        if row:
            user_payload = {
                "email": row["email"],
                "account_no": row["account_no"],
                "full_name": row["full_name"],
                "role_title": row["role_title"],
                "branch_name": row["branch_name"],
                "iban": row["iban"],
                "balance_try": row["balance_try"],
            }
            session["bank_user"] = user_payload
            return jsonify({"authenticated": True, "message": "Giriş başarılı.", "user": user_payload}), 200

        return jsonify(
            {
                "authenticated": False,
                "message": "E-posta adresi veya dijital parola hatalı.",
            }
        ), 401
    except DatabaseError as exc:
        current_app.logger.warning("Auth SQL error: %s", exc)
        if Config.SECURE_MODE:
            return jsonify({"authenticated": False, "message": "Giriş işlemi gerçekleştirilemedi."}), 500
        return jsonify(
            {
                "authenticated": False,
                "message": f"Veritabanı sorgu hatası: {exc}",
            }
        ), 400
    finally:
        conn.close()


# ============================================================================
# SENARYO 2: E-DEKONT SORGULAMA (WHERE Filtresi Atlatma -> Tüm Dekontları Görme)
# ============================================================================
@bp.route("/api/v1/receipts/verify", methods=["GET", "POST"])
def verify_receipt():
    receipt_no = _get_param("receipt_no")
    conn = get_connection()
    try:
        cur = conn.cursor()
        if Config.SECURE_MODE:
            sql = (
                "SELECT receipt_no, sender_name, amount_text, description "
                "FROM transfer_receipts WHERE receipt_no = %s"
            )
            cur.execute(sql, [receipt_no])
        else:
            r_in = _beginner_sql_input(receipt_no)
            sql = (
                "SELECT receipt_no, sender_name, amount_text, description "
                f"FROM transfer_receipts WHERE receipt_no = '{r_in}'"
            )
            cur.execute(sql)

        rows = cur.fetchall()
        items = []
        for r in rows:
            vals = list(r.values())
            items.append(
                {
                    "receipt_no": "" if len(vals) < 1 or vals[0] is None else str(vals[0]),
                    "sender_name": "" if len(vals) < 2 or vals[1] is None else str(vals[1]),
                    "amount_text": "" if len(vals) < 3 or vals[2] is None else str(vals[2]),
                    "description": "" if len(vals) < 4 or vals[3] is None else str(vals[3]),
                }
            )
        return jsonify({"status": "ok", "count": len(items), "items": items}), 200
    except DatabaseError as exc:
        if Config.SECURE_MODE:
            return jsonify({"status": "error", "message": "Dekont sorgulanamadı.", "items": []}), 500
        return jsonify(
            {
                "status": "error",
                "message": f"Veritabanı sorgu hatası: {exc}",
                "items": [],
            }
        ), 400
    finally:
        conn.close()


# ============================================================================
# SENARYO 3: KAMPANYALAR ARAMA (information_schema Keşfi & UNION SELECT)
# ============================================================================
@bp.route("/api/v1/campaigns", methods=["GET"])
def search_campaigns():
    q = _get_param("q")
    conn = get_connection()
    try:
        cur = conn.cursor()
        if Config.SECURE_MODE:
            sql = (
                "SELECT ref_code, title, category, summary FROM public_campaigns "
                "WHERE is_active = 1 AND title LIKE %s"
            )
            cur.execute(sql, [f"%{q}%"])
        else:
            q_in = _beginner_sql_input(q)
            sql = (
                "SELECT ref_code, title, category, summary FROM public_campaigns "
                f"WHERE is_active = 1 AND title LIKE '%{q_in}%'"
            )
            cur.execute(sql)

        rows = cur.fetchall()
        items = []
        for r in rows:
            vals = list(r.values())
            items.append(
                {
                    "ref_code": "" if len(vals) < 1 or vals[0] is None else str(vals[0]),
                    "title": "" if len(vals) < 2 or vals[1] is None else str(vals[1]),
                    "category": "" if len(vals) < 3 or vals[2] is None else str(vals[2]),
                    "summary": "" if len(vals) < 4 or vals[3] is None else str(vals[3]),
                }
            )
        return jsonify({"status": "ok", "count": len(items), "items": items}), 200
    except DatabaseError as exc:
        if Config.SECURE_MODE:
            return jsonify({"status": "error", "message": "Arama tamamlanamadı.", "items": []}), 500
        return jsonify(
            {
                "status": "error",
                "message": f"Veritabanı sorgu hatası: {exc}",
                "items": [],
            }
        ), 400
    finally:
        conn.close()


_WRONG_ACCOUNT_HINTS = {
    "30915542": (
        "30915542 sıradan bireysel müşteri Ahmet Yılmaz'ın hesap numarasıdır ('OR 1=1' tablodaki 1. sıradaki müşteriyi açar). "
        "Genel Müdür Kerem Soylu'ya girmek için OR 1=1 yazmadan doğrudan e-postasının sonuna ' -- ekleyin: kerem.soylu@siberbank.com.tr' --"
    ),
    "20841190": (
        "20841190 Ticari Şube Yöneticisi Elif Demirci'nin hesabıdır. "
        "Hakkımızda sayfasından Genel Müdür Kerem Soylu'nun e-postasını hedefleyin."
    ),
}


@bp.route("/api/v1/challenge/verify", methods=["POST"])
def verify_challenge_flag():
    raw_ans = _get_param("answer") or _get_param("flag")
    norm = _normalize_answer(raw_ans)
    if norm in _WRONG_ACCOUNT_HINTS:
        return jsonify({"valid": False, "message": _WRONG_ACCOUNT_HINTS[norm]}), 200

    stage_num = _STAGE_ANSWERS.get(norm)
    if stage_num is None:
        return jsonify(
            {
                "valid": False,
                "message": "Girilen bulgu eşleşmedi. Ekranda ulaştığınız değeri kontrol edip tekrar deneyin.",
            }
        ), 200

    solved = set(session.get("solved_stages", []))
    solved.add(stage_num)
    session["solved_stages"] = sorted(solved)
    return jsonify(
        {
            "valid": True,
            "stage": stage_num,
            "solved_stages": sorted(solved),
            "message": f"Tebrikler! {stage_num}. göreve ait bulgu doğrulandı.",
        }
    ), 200


@bp.route("/api/v1/challenge/progress", methods=["GET"])
def challenge_progress():
    solved = sorted(set(session.get("solved_stages", [])))
    return jsonify({"solved_stages": solved, "total": 3}), 200


@bp.route("/api/v1/internal/maintenance/reset", methods=["POST"])
def internal_reset():
    token = request.headers.get("X-Admin-Reset-Key", "")
    if token != Config.ADMIN_RESET_KEY:
        return jsonify({"error": "Yetkisiz erişim."}), 403
    reset_database()
    session.clear()
    return jsonify({"status": "reset_completed"}), 200
