from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Iterable

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "pm_publicas.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS maquinas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL,
    source_url TEXT,
    source_document_url TEXT,
    item_category TEXT NOT NULL,
    item_name TEXT NOT NULL,
    organ_name TEXT,
    municipality TEXT,
    supplier_name TEXT,
    contract_type TEXT,
    process_number TEXT,
    ata_number TEXT,
    purchase_year INTEGER,
    amount_brl REAL,
    validity_start TEXT,
    validity_end TEXT,
    status TEXT DEFAULT 'desconhecido',
    raw_excerpt TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(source, source_url, item_name)
)
"""

INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_maquinas_category ON maquinas(item_category)",
    "CREATE INDEX IF NOT EXISTS idx_maquinas_name ON maquinas(item_name)",
    "CREATE INDEX IF NOT EXISTS idx_maquinas_status ON maquinas(status)",
    "CREATE INDEX IF NOT EXISTS idx_maquinas_source ON maquinas(source)",
]

FIELDS = [
    "source", "source_url", "source_document_url", "item_category", "item_name",
    "organ_name", "municipality", "supplier_name", "contract_type",
    "process_number", "ata_number", "purchase_year", "amount_brl",
    "validity_start", "validity_end", "status", "raw_excerpt",
]


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def create_db() -> None:
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(SCHEMA)
        for index_sql in INDEXES:
            cur.execute(index_sql)
        conn.commit()


def normalize_record(record: dict[str, Any]) -> dict[str, Any]:
    normalized = {field: record.get(field) for field in FIELDS}
    normalized["source"] = normalized.get("source") or "desconhecida"
    normalized["item_category"] = normalized.get("item_category") or "outros"
    normalized["item_name"] = normalized.get("item_name") or normalized["item_category"]
    normalized["status"] = normalized.get("status") or "desconhecido"
    return normalized


def upsert_record(record: dict[str, Any]) -> bool:
    create_db()
    data = normalize_record(record)
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT id FROM maquinas
            WHERE source = ? AND COALESCE(source_url, '') = COALESCE(?, '') AND item_name = ?
            """,
            (data["source"], data.get("source_url"), data["item_name"]),
        )
        row = cur.fetchone()
        if row:
            cur.execute(
                """
                UPDATE maquinas SET
                    source_document_url=?, item_category=?, organ_name=?, municipality=?,
                    supplier_name=?, contract_type=?, process_number=?, ata_number=?,
                    purchase_year=?, amount_brl=?, validity_start=?, validity_end=?,
                    status=?, raw_excerpt=?
                WHERE id=?
                """,
                (
                    data["source_document_url"], data["item_category"], data["organ_name"],
                    data["municipality"], data["supplier_name"], data["contract_type"],
                    data["process_number"], data["ata_number"], data["purchase_year"],
                    data["amount_brl"], data["validity_start"], data["validity_end"],
                    data["status"], data["raw_excerpt"], row["id"],
                ),
            )
            conn.commit()
            return False

        placeholders = ", ".join(["?"] * len(FIELDS))
        cur.execute(
            f"INSERT INTO maquinas ({', '.join(FIELDS)}) VALUES ({placeholders})",
            tuple(data[field] for field in FIELDS),
        )
        conn.commit()
        return True


def list_records(query: str | None = None, limit: int = 500) -> list[dict[str, Any]]:
    create_db()
    with get_conn() as conn:
        cur = conn.cursor()
        if query:
            term = f"%{query.lower()}%"
            cur.execute(
                """
                SELECT * FROM maquinas
                WHERE lower(item_name) LIKE ?
                   OR lower(item_category) LIKE ?
                   OR lower(organ_name) LIKE ?
                   OR lower(municipality) LIKE ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (term, term, term, term, limit),
            )
        else:
            cur.execute("SELECT * FROM maquinas ORDER BY id DESC LIMIT ?", (limit,))
        return [dict(row) for row in cur.fetchall()]


def count_records() -> int:
    create_db()
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) AS total FROM maquinas")
        return int(cur.fetchone()["total"])
