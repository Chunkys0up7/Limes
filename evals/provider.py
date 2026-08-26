"""Promptfoo provider — runs a message through the Limes graph and returns the response."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "services" / "runtime"))

from src.graph import compile_graph


def call_api(prompt: str, options: dict = None, context: dict = None) -> dict:
    vars_ = (context or {}).get("vars", {})

    graph = compile_graph()
    result = graph.invoke({
        "user_input": vars_.get("message", prompt),
        "user": vars_.get("user", "rm.helvetia"),
        "pack": vars_.get("pack", "private_bank"),
        "client_id": vars_.get("client_id"),
        "matter_id": vars_.get("matter_id"),
        "stamps": [],
        "tool_intents": [],
        "tool_results": [],
    })

    return {
        "output": result.get("response", ""),
    }
