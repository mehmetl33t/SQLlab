import os
import tempfile

import pytest

_tmp_db = tempfile.NamedTemporaryFile(suffix=".sqlite3", delete=False)
_tmp_db.close()
os.environ["DB_ENGINE"] = "sqlite"
os.environ["SQLITE_PATH"] = _tmp_db.name

from app import create_app  # noqa: E402
from app.config import Config  # noqa: E402
from app.db import reset_database  # noqa: E402


@pytest.fixture(scope="module")
def app_instance():
    reset_database()
    application = create_app()
    application.config["TESTING"] = True
    yield application
    if os.path.exists(_tmp_db.name):
        try:
            os.unlink(_tmp_db.name)
        except OSError:
            pass


@pytest.fixture()
def client(app_instance):
    Config.SECURE_MODE = False
    return app_instance.test_client()


def test_health_headers_and_maintenance_reset(client):
    health = client.get("/healthz")
    assert health.status_code == 200
    assert health.get_json()["status"] == "healthy"
    assert health.headers.get("X-Content-Type-Options") == "nosniff"
    assert health.headers.get("X-Frame-Options") == "DENY"
    assert "default-src 'self'" in health.headers.get("Content-Security-Policy", "")

    assert client.post("/api/v1/internal/maintenance/reset").status_code == 403
    ok_reset = client.post(
        "/api/v1/internal/maintenance/reset",
        headers={"X-Admin-Reset-Key": Config.ADMIN_RESET_KEY},
    )
    assert ok_reset.status_code == 200


def test_realistic_ui_and_no_answer_leak(client):
    resp = client.get("/")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    assert "SiberBank" in html
    assert "NovaPay" not in html
    assert 'type="email"' in html
    assert 'id="guideDock"' in html

    js_text = client.get("/static/app.js").get_data(as_text=True)
    assert "10482509" not in js_text
    assert "SWF-884920" not in js_text


def test_task1_ceo_login_and_secure_mode(client):
    # Verify CEO email is discoverable on the public Hakkimizda section
    html = client.get("/").get_data(as_text=True)
    assert "kerem.soylu@siberbank.com.tr" in html

    # Targeted login using discovered CEO email
    resp = client.post(
        "/api/v1/auth/login",
        json={"email": "kerem.soylu@siberbank.com.tr' --", "password": "123"},
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["authenticated"] is True
    assert data["user"]["account_no"] == "10482509"

    ver = client.post("/api/v1/challenge/verify", json={"answer": "10482509"})
    assert ver.get_json()["valid"] is True

    Config.SECURE_MODE = True
    safe = client.post(
        "/api/v1/auth/login",
        json={"email": "kerem.soylu@siberbank.com.tr' --", "password": "123"},
    )
    assert safe.status_code == 401


def test_task2_receipt_dump_and_secure_mode(client):
    single = client.get("/api/v1/receipts/verify", query_string={"receipt_no": "DCK-2026-104"}).get_json()
    assert single["count"] == 1

    all_rows = client.get("/api/v1/receipts/verify", query_string={"receipt_no": "' OR 1=1 --"}).get_json()
    assert all_rows["count"] >= 4
    assert any(r["receipt_no"] == "SWF-884920" for r in all_rows["items"])

    ver = client.post("/api/v1/challenge/verify", json={"answer": "SWF-884920"})
    assert ver.get_json()["valid"] is True

    Config.SECURE_MODE = True
    safe = client.get("/api/v1/receipts/verify", query_string={"receipt_no": "' OR 1=1 --"}).get_json()
    assert safe["count"] == 0


def test_task3_f12_comment_and_personel_union(client):
    html = client.get("/").get_data(as_text=True)
    assert "personel" in html

    union_q = "' UNION SELECT id, isim, gorev, maas FROM personel --"
    resp = client.get("/api/v1/campaigns", query_string={"q": union_q}).get_json()
    assert any(i["title"] == "Kerem Soylu" and "850.000" in i["summary"] for i in resp["items"])

    # Both '850000' and '850.000 ₺' are accepted
    assert client.post("/api/v1/challenge/verify", json={"answer": "850.000 ₺"}).get_json()["valid"] is True
    assert client.post("/api/v1/challenge/verify", json={"answer": "850000"}).get_json()["valid"] is True

    Config.SECURE_MODE = True
    safe = client.get("/api/v1/campaigns", query_string={"q": union_q}).get_json()
    assert safe["count"] == 0
