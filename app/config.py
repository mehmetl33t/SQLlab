import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def _load_dotenv_if_present(dotenv_path: Path) -> None:
    """Zero-dependency .env loader so 'python run.py' honors .env just like Docker Compose."""
    if not dotenv_path.is_file():
        return
    for raw_line in dotenv_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        os.environ.setdefault(key.strip(), val.strip().strip("'\""))


_load_dotenv_if_present(BASE_DIR / ".env")


class Config:
    SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "novapay-prod-session-key-2026")
    # Varsayılan olarak yerel tek komut çalıştırmada ('python run.py') SQLite kullanılır;
    # Docker Compose ortamında DB_ENGINE=mysql olarak otomatik atanır.
    DB_ENGINE = os.getenv("DB_ENGINE", "sqlite").lower()
    DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
    DB_PORT = int(os.getenv("DB_PORT", "3306"))
    DB_NAME = os.getenv("DB_NAME", "novapay_finlab")
    DB_USER = os.getenv("DB_USER", "novapay_app")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "NovaApp_2026!Pass")
    SQLITE_PATH = os.getenv(
        "SQLITE_PATH",
        str(BASE_DIR / "siberbank_local.sqlite3"),
    )
    # Canlı Yama Modu: .env veya ortam değişkeni üzerinden SECURE_MODE=true/false ile kontrol edilir
    SECURE_MODE = os.getenv(
        "SECURE_MODE",
        os.getenv("SECURE_SQL_MODE", "false"),
    ).lower() in ("1", "true", "yes", "on")
    ADMIN_RESET_KEY = os.getenv("ADMIN_RESET_KEY", "NovaReset_2026!")
    INIT_SQL_PATH = BASE_DIR / "mysql" / "init.sql"
