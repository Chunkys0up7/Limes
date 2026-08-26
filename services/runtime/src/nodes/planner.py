"""Privileged planner node — reads classified request + pack, proposes tool-call intents.

For the POC, this uses keyword matching rather than an LLM to determine which tools to call.
In production, this would be the trusted LLM node that proposes tool calls.
"""

from __future__ import annotations

from src.graph_state import LimesState, ToolCallIntent

TOOL_KEYWORDS: dict[str, list[str]] = {
    "portfolio_summary": ["portfolio", "holdings", "performance", "allocation", "briefing", "summary"],
    "sanctions_screen": ["sanctions", "aml", "compliance", "screening", "pep"],
    "retrieve_notes": ["notes", "meeting", "minutes", "discussion"],
    "citation_verify": ["citation", "case law", "precedent", "bge", "legal reference"],
    "abstract_market_query": ["market", "indices", "benchmark", "equity", "bond yields"],
}


def privileged_planner(state: LimesState) -> dict:
    user_input = (state.get("sanitized_input") or state.get("user_input", "")).lower()
    user = state.get("user", "")
    client_id = state.get("client_id")
    matter_id = state.get("matter_id")

    intents: list[ToolCallIntent] = []

    for tool_name, keywords in TOOL_KEYWORDS.items():
        if any(kw in user_input for kw in keywords):
            args: dict = {}
            cap_id = ""

            if tool_name == "portfolio_summary" and client_id:
                args = {"client_id": client_id}
                cap_id = f"cap_read_portfolio:{client_id}"
            elif tool_name == "sanctions_screen":
                placeholder = state.get("sanitized_input", "identity")
                args = {"identity_placeholder": f"<PERSON_0>"}
                cap_id = "cap_aml_screen:<PERSON_0>"
            elif tool_name == "retrieve_notes":
                ref = client_id or matter_id or ""
                args = {"client_id": ref}
                cap_id = f"cap_read_notes:{ref}"
            elif tool_name == "citation_verify":
                args = {"case_ref": "BGE 142 III 364"}
                cap_id = "cap_citation_verify:BGE 142 III 364"
            elif tool_name == "abstract_market_query":
                args = {}
                cap_id = "cap_market_data:read"

            intents.append(ToolCallIntent(
                tool_name=tool_name,
                args=args,
                capability_id=cap_id,
            ))

    if not intents and ("brief" in user_input or "report" in user_input or "prepare" in user_input):
        if client_id:
            intents.append(ToolCallIntent(
                tool_name="portfolio_summary",
                args={"client_id": client_id},
                capability_id=f"cap_read_portfolio:{client_id}",
            ))
            intents.append(ToolCallIntent(
                tool_name="retrieve_notes",
                args={"client_id": client_id},
                capability_id=f"cap_read_notes:{client_id}",
            ))

    stamps = list(state.get("stamps", []))
    stamps.append({"stage": "plan", "status": "done", "detail": {"tool_count": len(intents)}})

    return {"tool_intents": intents, "stamps": stamps}
