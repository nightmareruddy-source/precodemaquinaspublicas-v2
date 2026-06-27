from __future__ import annotations

from database import create_db, upsert_record
from pncp_adapter import fetch_all_sources


def main() -> dict:
    create_db()
    report = fetch_all_sources()
    inserted = 0
    for record in report.pop("records", []):
        if upsert_record(record):
            inserted += 1
    report["inseridos"] = inserted
    report["ok"] = True
    return report


if __name__ == "__main__":
    print(main())
