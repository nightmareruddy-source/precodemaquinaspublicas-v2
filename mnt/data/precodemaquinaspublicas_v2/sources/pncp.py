from __future__ import annotations

import re
from urllib.parse import urljoin
import requests

BASE_URL = "https://pncp.gov.br"
TIMEOUT = 20
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; PrecoMaquinasPublicas/2.0)"}
KEYWORDS = ["retroescavadeira", "motoniveladora", "caminhão pipa", "caminhão caçamba"]

CATEGORY_PATTERNS = [
    ("escavadeira hidráulica", [r"escavadeira"]),
    ("pá carregadeira", [r"pá\s+carregadeira", r"pa\s+carregadeira"]),
    ("motoniveladora", [r"motoniveladora"]),
    ("retroescavadeira", [r"retroescavadeira"]),
    ("rolo compactador", [r"rolo\s+compactador"]),
    ("caminhão caçamba", [r"caminh[aã]o\s+ca[cç]amba", r"basculante"]),
    ("caminhão pipa", [r"caminh[aã]o\s+pipa"]),
    ("caminhão coletor de lixo", [r"coletor\s+de\s+lixo"]),
    ("caminhão chassi", [r"caminh[aã]o\s+chassi"]),
    ("caminhão carroceria", [r"caminh[aã]o\s+carroceria"]),
    ("caminhão toco", [r"caminh[aã]o\s+toco"]),
]


def category_for(text: str) -> str | None:
    low = text.lower()
    for category, patterns in CATEGORY_PATTERNS:
        if any(re.search(pattern, low) for pattern in patterns):
            return category
    return None


def fetch() -> tuple[list[dict], list[str]]:
    records: list[dict] = []
    errors: list[str] = []
    try:
        from bs4 import BeautifulSoup
    except Exception as exc:
        return [], [f"fonte_pncp_web indisponível: beautifulsoup4 não instalado ({exc})"]

    for keyword in KEYWORDS:
        try:
            response = requests.get(
                f"{BASE_URL}/app/atas",
                params={"q": keyword, "pagina": 1, "status": "todos"},
                headers=HEADERS,
                timeout=TIMEOUT,
            )
            response.raise_for_status()
            soup = BeautifulSoup(response.text, "html.parser")
            links = soup.select('a[href*="/app/atas/"]')
            for link in links[:20]:
                href = link.get("href", "")
                source_url = urljoin(BASE_URL, href)
                block = link.find_parent(["article", "div", "li", "section"])
                text = block.get_text(" ", strip=True) if block else link.get_text(" ", strip=True)
                category = category_for(text) or category_for(keyword)
                if not category:
                    continue
                title = link.get_text(" ", strip=True) or text[:120]
                records.append({
                    "source": "pncp_web",
                    "source_url": source_url,
                    "source_document_url": None,
                    "item_category": category,
                    "item_name": title[:255] if title else category,
                    "organ_name": "PNCP Web",
                    "municipality": None,
                    "supplier_name": None,
                    "contract_type": "ata",
                    "process_number": None,
                    "ata_number": None,
                    "purchase_year": None,
                    "amount_brl": None,
                    "validity_start": None,
                    "validity_end": None,
                    "status": "coletado_web",
                    "raw_excerpt": text[:1500],
                })
        except Exception as exc:
            errors.append(f"fonte_pncp_web falhou para '{keyword}': {exc}")
    return records, errors
