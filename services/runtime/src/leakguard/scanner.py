"""Regex-based PII/CID scanner for the POC — replaces identifiers with indexed placeholders."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from src.leakguard.swiss_recognisers import AHV_NR_PATTERN, CAPITALIZED_SEQUENCE, IBAN_CH_PATTERN

STOP_WORDS = frozenset({
    "Meeting", "Portfolio", "Balance", "Transfer", "Social", "Client",
    "Summary", "Account", "Review", "Global", "Bond", "Equity",
    "Confidential", "Swiss", "Zurich", "Basel", "Geneva", "Bern",
})


@dataclass
class ReIdEntry:
    placeholder: str
    original: str
    entity_type: str


@dataclass
class ScanResult:
    sanitized_text: str
    reid_entries: list[ReIdEntry] = field(default_factory=list)


def _extract_person_name(match: str) -> str | None:
    words = match.split()
    while words and words[0] in STOP_WORDS:
        words = words[1:]
    while words and words[-1] in STOP_WORDS:
        words = words[:-1]
    if len(words) >= 2:
        return " ".join(words)
    return None


def scan_and_redact(text: str) -> ScanResult:
    entries: list[ReIdEntry] = []
    counters: dict[str, int] = {}
    replacements: list[tuple[int, int, str, str, str]] = []

    for m in IBAN_CH_PATTERN.finditer(text):
        idx = counters.get("IBAN_CH", 0)
        counters["IBAN_CH"] = idx + 1
        placeholder = f"<IBAN_CH_{idx}>"
        replacements.append((m.start(), m.end(), placeholder, m.group(), "IBAN_CH"))

    for m in AHV_NR_PATTERN.finditer(text):
        idx = counters.get("AHV_NR", 0)
        counters["AHV_NR"] = idx + 1
        placeholder = f"<AHV_NR_{idx}>"
        replacements.append((m.start(), m.end(), placeholder, m.group(), "AHV_NR"))

    for m in CAPITALIZED_SEQUENCE.finditer(text):
        name = _extract_person_name(m.group())
        if name is None:
            continue
        try:
            name_start = text.index(name, m.start())
        except ValueError:
            continue
        name_end = name_start + len(name)
        if _overlaps(name_start, name_end, replacements):
            continue
        idx = counters.get("PERSON", 0)
        counters["PERSON"] = idx + 1
        placeholder = f"<PERSON_{idx}>"
        replacements.append((name_start, name_end, placeholder, name, "PERSON"))

    replacements.sort(key=lambda r: r[0], reverse=True)

    result_text = text
    for start, end, placeholder, original, entity_type in replacements:
        result_text = result_text[:start] + placeholder + result_text[end:]
        entries.append(ReIdEntry(placeholder=placeholder, original=original, entity_type=entity_type))

    entries.reverse()
    return ScanResult(sanitized_text=result_text, reid_entries=entries)


def _overlaps(start: int, end: int, existing: list[tuple[int, int, str, str, str]]) -> bool:
    for s, e, _, _, _ in existing:
        if start < e and end > s:
            return True
    return False
