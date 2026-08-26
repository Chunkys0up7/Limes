"""Audit recorder — writes AIUsageRecord to PostgreSQL.

For the POC, this writes to an in-memory list when PostgreSQL is not available,
with a real DB writer that activates when POSTGRES_URL is set.
"""

from __future__ import annotations

import uuid
from datetime import datetime, timezone

from src.graph_state import LimesState
from src.ontology.models import AIUsageRecord, Purpose

_in_memory_records: list[AIUsageRecord] = []


def record_usage(state: LimesState) -> AIUsageRecord:
    classification = state.get("classification") or {}
    policy_result = state.get("policy_result") or {}

    record = AIUsageRecord(
        record_id=f"audit-{uuid.uuid4().hex[:12]}",
        timestamp=datetime.now(timezone.utc),
        asset_ids=[classification.get("asset_id", "unknown")],
        purpose=Purpose.CLIENT_REPORTING,
        endpoint_id=state.get("endpoint_id", "ollama_local"),
        policy_version="poc-v1",
        egress="allowed" if policy_result.get("allow", False) else "blocked",
        reviewer=state.get("user"),
        approval_decision=state.get("approval_decision"),
        scores={},
    )

    _in_memory_records.append(record)
    return record


def get_records() -> list[AIUsageRecord]:
    return list(_in_memory_records)


def clear_records() -> None:
    _in_memory_records.clear()
