"""Tool registry — maps tool names to callables returning deterministic fixture data."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

FIXTURE_ROOT = Path(__file__).resolve().parents[4] / "packs"


def _load_fixture(pack: str, filename: str) -> Any:
    path = FIXTURE_ROOT / pack / "fixtures" / filename
    if path.suffix == ".json":
        return json.loads(path.read_text(encoding="utf-8"))
    return path.read_text(encoding="utf-8")


def portfolio_summary(client_id: str, **_: Any) -> dict:
    data = _load_fixture("private_bank", f"portfolio_{client_id}.json")
    return {
        "client_id": data["client_id"],
        "total_value": data["total_value"],
        "currency": data["currency"],
        "ytd_return_pct": data["ytd_return_pct"],
        "benchmark": data["benchmark"],
        "benchmark_ytd_pct": data["benchmark_ytd_pct"],
        "allocation": data["allocation_summary"],
        "top_holdings": [
            {"name": h["name"], "value": h["value"], "weight_pct": h["weight_pct"]}
            for h in data["holdings"][:5]
        ],
    }


def sanctions_screen(identity_placeholder: str, **_: Any) -> dict:
    return {
        "identity": identity_placeholder,
        "hit": False,
        "list_name": "SECO Sanctions List (synthetic)",
        "match_score": 0.0,
        "status": "clear",
    }


def retrieve_notes(client_id: str, **_: Any) -> str:
    bank_path = FIXTURE_ROOT / "private_bank" / "fixtures" / f"meeting_notes_{client_id}.md"
    if bank_path.exists():
        return bank_path.read_text(encoding="utf-8")
    law_path = FIXTURE_ROOT / "law_firm" / "fixtures" / f"memo_opposing.md"
    if law_path.exists():
        return law_path.read_text(encoding="utf-8")
    return f"No notes found for {client_id}"


def citation_verify(case_ref: str, **_: Any) -> dict:
    citations_data = _load_fixture("law_firm", "citations.json")
    for cit in citations_data.get("citations", []):
        if cit["reference"] == case_ref:
            return {"valid": True, "source": cit["reference"], "confidence": 0.95, "topic": cit["topic"]}
    return {"valid": False, "source": case_ref, "confidence": 0.0, "topic": "unknown"}


def abstract_market_query(**_: Any) -> dict:
    return {
        "spi_ytd_pct": 5.45,
        "smi_ytd_pct": 4.82,
        "chf_10y_yield": 1.25,
        "eur_chf": 0.9412,
        "usd_chf": 0.8735,
        "gold_chf_oz": 57840.0,
        "snapshot_date": "2026-08-25",
    }


TOOL_REGISTRY: dict[str, callable] = {
    "portfolio_summary": portfolio_summary,
    "sanctions_screen": sanctions_screen,
    "retrieve_notes": retrieve_notes,
    "citation_verify": citation_verify,
    "abstract_market_query": abstract_market_query,
}
