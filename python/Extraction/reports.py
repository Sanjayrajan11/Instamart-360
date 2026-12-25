"""Reads the quick commerce KPI table from a published Swiggy shareholder letter (public PDF)."""
from __future__ import annotations

import hashlib
import io
import re

import requests

LABELS = {"orders": r"total orders", "aov_gross": r"aov", "adj_ebitda": r"adjusted ebitda", "dark_stores_end": r"active dark\s?stores",
          "store_area": r"active dark\s?store area", "orders_per_store_per_day": r"orders\s?/\s?dark\s?store\s?/\s?day", "mtu": r"(average )?monthly transacting users"}
NUM = r"\(?-?[\d,]+(?:\.\d+)?\)?%?"


def number(token: str) -> float:
    neg = token.startswith("(") or token.startswith("-")
    v = float(re.sub(r"[^\d.]", "", token))
    return -v if neg else v


def parse_text(text: str) -> dict[str, list[float]]:
    """Returns the last five numbers on each labelled line of the quick commerce block."""
    block = re.split(r"quick commerce", text, flags=re.I)[-1]
    out: dict[str, list[float]] = {}
    for line in block.splitlines():
        for metric, label in LABELS.items():
            if metric not in out and re.match(rf"\s*{label}\b", line, re.I):
                if metric == "dark_stores_end" and re.search("area", line, re.I):
                    continue
                values = re.findall(NUM, re.sub(r"\(.*?[A-Za-z].*?\)", "", line))
                values = [v for v in values if re.search(r"\d", v)]
                if len(values) >= 5:
                    out[metric] = [number(v) for v in values[-5:]]
    return out


def fetch_letter(url: str, timeout: int = 30) -> tuple[bytes, str]:
    r = requests.get(url, timeout=timeout, headers={"User-Agent": "Instamart360-portfolio/1.0"})
    r.raise_for_status()
    return r.content, hashlib.sha256(r.content).hexdigest()


def extract(pdf: bytes) -> dict[str, list[float]]:
    import pdfplumber
    with pdfplumber.open(io.BytesIO(pdf)) as doc:
        for page in doc.pages[:12]:
            text = page.extract_text() or ""
            if re.search(r"orders\s?/\s?dark\s?store", text, re.I):
                found = parse_text(text)
                if len(found) >= 4:
                    return found
    raise ValueError("quick commerce KPI table not found in the first 12 pages")
