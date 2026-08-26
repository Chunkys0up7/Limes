"""Quarantined reader node — processes untrusted documents with no tool access.

This node handles user-supplied documents (e.g., opposing-party memos).
It has NO tool access and cannot mutate state beyond adding a summary.
"""

from __future__ import annotations

from src.graph_state import LimesState


def quarantined_reader(state: LimesState) -> dict:
    user_input = state.get("user_input", "")
    sanitized = state.get("sanitized_input", user_input)

    summary_lines = []
    if sanitized:
        words = sanitized.split()
        word_count = len(words)
        summary_lines.append(f"Document processed ({word_count} words).")

        has_placeholders = any(w.startswith("<") and w.endswith(">") for w in words)
        if has_placeholders:
            summary_lines.append("CID placeholders detected — original values held in edge session.")

    stamps = list(state.get("stamps", []))
    stamps.append({"stage": "read", "status": "done", "detail": {"quarantined": True}})

    return {
        "response": " ".join(summary_lines) if summary_lines else "No document content to process.",
        "stamps": stamps,
    }
