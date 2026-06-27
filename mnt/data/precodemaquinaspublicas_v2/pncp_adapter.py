from __future__ import annotations

from sources import seed, pncp, compras_gov


def fetch_all_sources() -> dict:
    results = {
        "recebidos": 0,
        "categorizados": 0,
        "inseridos": 0,
        "erros": [],
        "fontes": [],
        "records": [],
    }

    for name, source in [
        ("fonte_pncp_web", pncp),
        ("fonte_compras_gov", compras_gov),
        ("fonte_manual_seed", seed),
    ]:
        try:
            records, errors = source.fetch()
            results["fontes"].append({"fonte": name, "recebidos": len(records), "erros": errors})
            results["records"].extend(records)
            results["recebidos"] += len(records)
            results["categorizados"] += len([r for r in records if r.get("item_category")])
            results["erros"].extend(errors)
        except Exception as exc:
            results["fontes"].append({"fonte": name, "recebidos": 0, "erros": [str(exc)]})
            results["erros"].append(f"{name} falhou: {exc}")

    return results
