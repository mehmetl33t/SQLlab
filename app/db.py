import re
import sqlite3
import threading
from pathlib import Path
from typing import Any

from app.config import Config

try:
    import pymysql
    import pymysql.cursors
except ImportError:
    pymysql = None

_local_state = threading.local()


def _set_last_xpath_error(msg: str | None) -> None:
    _local_state.xpath_error = msg


def get_last_xpath_error() -> str | None:
    return getattr(_local_state, "xpath_error", None)


class DatabaseError(Exception):
    """Unified database error wrapper for MySQL and SQLite fallback."""


def _sqlite_translate_mysql_hash_comment(sql: str) -> str:
    in_single = False
    i = 0
    while i < len(sql):
        ch = sql[i]
        if ch == "'":
            if in_single and i + 1 < len(sql) and sql[i + 1] == "'":
                i += 2
                continue
            in_single = not in_single
        elif ch == "#" and not in_single:
            return sql[:i] + "-- " + sql[i + 1 :]
        i += 1
    return sql


class CursorAdapter:
    """Normalizes %s placeholders and dict row output across MySQL and SQLite."""

    def __init__(self, raw_cursor: Any, engine: str):
        self._cursor = raw_cursor
        self._engine = engine

    def execute(self, sql: str, params: tuple | list | None = None) -> None:
        _set_last_xpath_error(None)
        query = sql
        if self._engine == "sqlite":
            if params is not None:
                query = query.replace("%s", "?")
            else:
                query = re.sub(r"0x7[eE]\b", "'~'", query)
                query = _sqlite_translate_mysql_hash_comment(query)
        try:
            if params is not None:
                self._cursor.execute(query, tuple(params))
            else:
                self._cursor.execute(query)
        except Exception as exc:
            custom_err = get_last_xpath_error()
            if custom_err:
                raise DatabaseError(custom_err) from exc
            raise DatabaseError(str(exc)) from exc

    def fetchall(self) -> list[dict[str, Any]]:
        rows = self._cursor.fetchall()
        if self._engine == "sqlite":
            return [dict(row) for row in rows]
        return list(rows)

    def fetchone(self) -> dict[str, Any] | None:
        row = self._cursor.fetchone()
        if row is None:
            return None
        if self._engine == "sqlite":
            return dict(row)
        return dict(row)

    def close(self) -> None:
        self._cursor.close()


class ConnectionAdapter:
    def __init__(self, raw_conn: Any, engine: str):
        self._conn = raw_conn
        self.engine = engine

    def cursor(self) -> CursorAdapter:
        if self.engine == "mysql":
            return CursorAdapter(
                self._conn.cursor(pymysql.cursors.DictCursor),
                "mysql",
            )
        return CursorAdapter(self._conn.cursor(), "sqlite")

    def commit(self) -> None:
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()


def _register_sqlite_mysql_compat(conn: sqlite3.Connection) -> None:
    """Registers MySQL-compatible helper functions so local preview behaves identically."""

    def _concat(*args: Any) -> str:
        return "".join("" if a is None else str(a) for a in args)

    def _substring(val: Any, pos: int, length: int | None = None) -> str:
        if val is None:
            return ""
        s = str(val)
        start = max(int(pos) - 1, 0)
        if length is None:
            return s[start:]
        return s[start : start + int(length)]

    def _ascii(val: Any) -> int:
        if not val:
            return 0
        return ord(str(val)[0])

    def _extractvalue(_xml_frag: Any, xpath_expr: Any) -> str:
        expr = "" if xpath_expr is None else str(xpath_expr)
        _set_last_xpath_error(f"1105 (HY000): XPATH syntax error: '{expr[:128]}'")
        raise ValueError(_local_state.xpath_error)

    def _updatexml(_xml_target: Any, xpath_expr: Any, _new_xml: Any) -> str:
        expr = "" if xpath_expr is None else str(xpath_expr)
        _set_last_xpath_error(f"1105 (HY000): XPATH syntax error: '{expr[:128]}'")
        raise ValueError(_local_state.xpath_error)

    conn.create_function("CONCAT", -1, _concat)
    conn.create_function("SUBSTRING", 2, _substring)
    conn.create_function("SUBSTRING", 3, _substring)
    conn.create_function("MID", 3, _substring)
    conn.create_function("ASCII", 1, _ascii)
    conn.create_function("DATABASE", 0, lambda: Config.DB_NAME)
    conn.create_function("VERSION", 0, lambda: "8.0.36-novapay-compat")
    conn.create_function("EXTRACTVALUE", 2, _extractvalue)
    conn.create_function("UPDATEXML", 3, _updatexml)

    # Attach in-memory information_schema so UNION queries against information_schema work locally
    cur = conn.cursor()
    cur.execute("ATTACH DATABASE ':memory:' AS information_schema")
    cur.execute(
        "CREATE TABLE information_schema.tables (table_schema TEXT, table_name TEXT, table_type TEXT)"
    )
    cur.execute(
        "CREATE TABLE information_schema.columns (table_schema TEXT, table_name TEXT, column_name TEXT, data_type TEXT, ordinal_position INT)"
    )
    schema_def = {
        "users": [
            ("id", "int"), ("email", "varchar"), ("password", "varchar"),
            ("account_no", "varchar"), ("full_name", "varchar"), ("role_title", "varchar"),
            ("branch_name", "varchar"), ("iban", "varchar"), ("balance_try", "varchar"),
        ],
        "transfer_receipts": [
            ("id", "int"), ("receipt_no", "varchar"), ("sender_name", "varchar"),
            ("amount_text", "varchar"), ("description", "varchar"),
        ],
        "public_campaigns": [
            ("id", "int"), ("ref_code", "varchar"), ("title", "varchar"),
            ("category", "varchar"), ("summary", "varchar"), ("is_active", "tinyint"),
        ],
        "personel": [
            ("id", "int"), ("isim", "varchar"), ("gorev", "varchar"), ("maas", "varchar"),
        ],
    }
    for tbl, cols in schema_def.items():
        cur.execute(
            "INSERT INTO information_schema.tables VALUES (?, ?, 'BASE TABLE')",
            (Config.DB_NAME, tbl),
        )
        for idx, (col, dtype) in enumerate(cols, start=1):
            cur.execute(
                "INSERT INTO information_schema.columns VALUES (?, ?, ?, ?, ?)",
                (Config.DB_NAME, tbl, col, dtype, idx),
            )
    conn.commit()


def init_sqlite_from_seed(sqlite_path: str | None = None) -> None:
    target = Path(sqlite_path or Config.SQLITE_PATH)
    if target.exists():
        target.unlink()
    conn = sqlite3.connect(str(target))
    raw_sql = Config.INIT_SQL_PATH.read_text(encoding="utf-8")

    # Convert MySQL DDL in init.sql into valid SQLite statements so single source of truth stays in mysql/init.sql
    cleaned_lines = []
    for line in raw_sql.splitlines():
        stripped = line.strip()
        if (
            stripped.upper().startswith("SET NAMES")
            or stripped.upper().startswith("CREATE DATABASE")
            or stripped.upper().startswith("COLLATE ")
            or stripped.upper().startswith("CHARACTER SET ")
            or stripped.upper().startswith("USE ")
        ):
            continue
        cleaned_lines.append(line)

    script = "\n".join(cleaned_lines)
    script = re.sub(
        r"INT\s+AUTO_INCREMENT\s+PRIMARY\s+KEY",
        "INTEGER PRIMARY KEY AUTOINCREMENT",
        script,
        flags=re.IGNORECASE,
    )
    script = re.sub(
        r"\)\s*ENGINE=InnoDB[^;]*;",
        ");",
        script,
        flags=re.IGNORECASE,
    )
    conn.executescript(script)
    conn.commit()
    conn.close()


def get_connection() -> ConnectionAdapter:
    if Config.DB_ENGINE == "mysql":
        if pymysql is None:
            raise RuntimeError("PyMySQL kurulu değil. Lütfen requirements.txt paketlerini yükleyin.")
        raw_conn = pymysql.connect(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
            database=Config.DB_NAME,
            charset="utf8mb4",
            autocommit=True,
        )
        return ConnectionAdapter(raw_conn, "mysql")

    sqlite_file = Path(Config.SQLITE_PATH)
    if not sqlite_file.exists():
        init_sqlite_from_seed(str(sqlite_file))
    raw_conn = sqlite3.connect(str(sqlite_file))
    raw_conn.row_factory = sqlite3.Row
    _register_sqlite_mysql_compat(raw_conn)
    return ConnectionAdapter(raw_conn, "sqlite")


def reset_database() -> None:
    if Config.DB_ENGINE == "sqlite":
        init_sqlite_from_seed(Config.SQLITE_PATH)
        return

    conn = get_connection()
    try:
        raw_sql = Config.INIT_SQL_PATH.read_text(encoding="utf-8")
        statements = [s.strip() for s in raw_sql.split(";") if s.strip()]
        cur = conn.cursor()
        for stmt in statements:
            upper = stmt.upper()
            if upper.startswith("CREATE DATABASE") or upper.startswith("USE "):
                continue
            cur.execute(stmt)
        conn.commit()
    finally:
        conn.close()
