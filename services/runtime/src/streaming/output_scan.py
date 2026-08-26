"""Output scan — catches leaked identifiers in model-generated text before streaming."""

from __future__ import annotations

from dataclasses import dataclass

from src.leakguard.scanner import scan_and_redact


@dataclass
class OutputScanResult:
    sanitized_text: str
    leaked_count: int


def scan_output(
    text: str,
    reid_entries: list[dict],
) -> OutputScanResult:
    leaked_count = 0
    result = text

    for entry in reid_entries:
        original = entry["original"]
        placeholder = entry["placeholder"]
        if original in result:
            result = result.replace(original, placeholder)
            leaked_count += 1

    rescan = scan_and_redact(result)
    if rescan.reid_entries:
        leaked_count += len(rescan.reid_entries)
        result = rescan.sanitized_text

    return OutputScanResult(sanitized_text=result, leaked_count=leaked_count)
