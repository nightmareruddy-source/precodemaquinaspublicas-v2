from __future__ import annotations

SEED_RECORDS = [
    ("escavadeira hidráulica", "Escavadeira hidráulica sobre esteiras 22 toneladas"),
    ("pá carregadeira", "Pá carregadeira nova, potência mínima 130 hp"),
    ("motoniveladora", "Motoniveladora articulada com escarificador"),
    ("retroescavadeira", "Retroescavadeira 4x4 com cabine fechada"),
    ("rolo compactador", "Rolo compactador vibratório liso"),
    ("caminhão caçamba", "Caminhão caçamba basculante 6x4"),
    ("caminhão pipa", "Caminhão pipa 6.000 litros"),
    ("caminhão coletor de lixo", "Caminhão coletor compactador de lixo"),
    ("caminhão chassi", "Caminhão chassi para implemento"),
    ("caminhão carroceria", "Caminhão carroceria aberta"),
    ("caminhão toco", "Caminhão toco 4x2"),
]


def fetch() -> tuple[list[dict], list[str]]:
    records: list[dict] = []
    base_value = 320000
    for idx, (category, name) in enumerate(SEED_RECORDS, start=1):
        records.append({
            "source": "seed_demo",
            "source_url": f"seed://demo/{idx}",
            "source_document_url": None,
            "item_category": category,
            "item_name": name,
            "organ_name": "Base demonstrativa",
            "municipality": "Demonstração",
            "supplier_name": None,
            "contract_type": "referencia_demo",
            "process_number": f"DEMO-{idx:03d}",
            "ata_number": None,
            "purchase_year": 2026,
            "amount_brl": float(base_value + idx * 45000),
            "validity_start": "2026-01-01",
            "validity_end": "2026-12-31",
            "status": "seed_demo",
            "raw_excerpt": "Registro demonstrativo para validar o sistema enquanto fontes públicas reais são estabilizadas.",
        })
    return records, []
