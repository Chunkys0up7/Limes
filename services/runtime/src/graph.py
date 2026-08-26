"""StateGraph definition — CaMeL-lite pipeline.

Flow: classify → leak_guard → planner → interpreter → output_scan → respond
With conditional branches for approval interrupts.
"""

from __future__ import annotations

import uuid

from langgraph.graph import END, StateGraph
from langgraph.types import interrupt

from src.graph_state import LimesState
from src.leakguard.scanner import scan_and_redact
from src.nodes.interpreter import capability_interpreter
from src.nodes.planner import privileged_planner
from src.nodes.reader import quarantined_reader
from src.ontology.classify import PackContext, classify
from src.ontology.models import SecrecyClass
from src.streaming.output_scan import scan_output

PACK_CONFIGS = {
    "private_bank": PackContext(
        tenant="poc-helvetia",
        profession="banking",
        default_secrecy_class=SecrecyClass.ART47_BANKING_SECRET,
    ),
    "law_firm": PackContext(
        tenant="poc-helvetia",
        profession="law",
        default_secrecy_class=SecrecyClass.LAWYER_PRIVILEGE,
    ),
}


def classify_node(state: LimesState) -> dict:
    user_input = state.get("user_input", "")
    if not user_input or not user_input.strip():
        return {
            "classification": None,
            "stamps": [{"stage": "classify", "status": "error", "detail": {"error": "empty_message"}}],
            "response": "Error: empty message. Please provide a query.",
        }

    pack_name = state.get("pack", "private_bank")
    pack = PACK_CONFIGS.get(pack_name, PACK_CONFIGS["private_bank"])

    asset = classify(
        asset_id=f"req-{uuid.uuid4().hex[:8]}",
        content=user_input,
        pack=pack,
        matter_id=state.get("matter_id"),
    )

    stamps = list(state.get("stamps", []))
    stamps.append({
        "stage": "classify",
        "status": "done",
        "detail": {
            "secrecy_class": asset.secrecy_class.value,
            "cid_status": asset.cid_status.value,
        },
    })

    return {
        "classification": asset.model_dump(),
        "stamps": stamps,
    }


def leak_guard_node(state: LimesState) -> dict:
    user_input = state.get("user_input", "")
    scan_result = scan_and_redact(user_input)

    stamps = list(state.get("stamps", []))
    de_identified = len(scan_result.reid_entries) > 0

    stamps.append({
        "stage": "leak_guard",
        "status": "redacted" if de_identified else "clean",
        "detail": {"placeholder_count": len(scan_result.reid_entries)},
    })

    return {
        "sanitized_input": scan_result.sanitized_text,
        "de_identified": de_identified,
        "stamps": stamps,
    }


def route_node(state: LimesState) -> dict:
    if state.get("endpoint_id"):
        endpoint_id = state["endpoint_id"]
    else:
        classification = state.get("classification") or {}
        secrecy = classification.get("secrecy_class", "none")
        if secrecy in ("Art47BankingSecret", "LawyerPrivilege", "MedicalSecret"):
            endpoint_id = "ollama_local"
        else:
            endpoint_id = "ollama_local"

    stamps = list(state.get("stamps", []))
    stamps.append({"stage": "route", "status": "done", "detail": {"endpoint": endpoint_id}})

    return {"endpoint_id": endpoint_id, "stamps": stamps}


def approval_node(state: LimesState) -> dict:
    if state.get("needs_approval"):
        decision = interrupt({"type": "approval_required", "reason": "Frontier API requires human approval"})
        if decision not in ("approve", "deny"):
            decision = "deny"
        stamps = list(state.get("stamps", []))
        stamps.append({"stage": "approval", "status": decision, "detail": {}})
        if decision == "deny":
            return {
                "approval_decision": decision,
                "stamps": stamps,
                "response": "Request denied: approval was not granted.",
            }
        return {"approval_decision": decision, "stamps": stamps}
    return {}


def output_scan_node(state: LimesState) -> dict:
    tool_results = state.get("tool_results", [])
    response_parts = []

    reid_entries = []

    for tr in tool_results:
        if tr.get("blocked"):
            response_parts.append(f"[BLOCKED] {tr.get('tool_name')}: {tr.get('block_reason')}")
        else:
            result = tr.get("result", "")
            if isinstance(result, dict):
                import json
                result_text = json.dumps(result, indent=2, default=str)
            else:
                result_text = str(result)

            scan_result = scan_output(result_text, reid_entries)
            response_parts.append(scan_result.sanitized_text)

    existing_response = state.get("response", "")
    if existing_response and not response_parts:
        final_response = existing_response
    else:
        final_response = "\n\n".join(response_parts) if response_parts else existing_response or "No results."

    stamps = list(state.get("stamps", []))
    stamps.append({"stage": "output_scan", "status": "done", "detail": {}})
    stamps.append({"stage": "finish", "status": "done", "detail": {}})

    return {"response": final_response, "stamps": stamps}


def should_continue_after_classify(state: LimesState) -> str:
    if state.get("classification") is None:
        return "end"
    return "leak_guard"


def should_approve(state: LimesState) -> str:
    if state.get("needs_approval") and not state.get("approval_decision"):
        return "approval"
    return "output_scan"


def build_graph() -> StateGraph:
    graph = StateGraph(LimesState)

    graph.add_node("classify", classify_node)
    graph.add_node("leak_guard", leak_guard_node)
    graph.add_node("route", route_node)
    graph.add_node("planner", privileged_planner)
    graph.add_node("interpreter", capability_interpreter)
    graph.add_node("approval", approval_node)
    graph.add_node("output_scan", output_scan_node)

    graph.set_entry_point("classify")
    graph.add_conditional_edges("classify", should_continue_after_classify, {"leak_guard": "leak_guard", "end": END})
    graph.add_edge("leak_guard", "route")
    graph.add_edge("route", "planner")
    graph.add_edge("planner", "interpreter")
    graph.add_conditional_edges("interpreter", should_approve, {"approval": "approval", "output_scan": "output_scan"})
    graph.add_edge("approval", "output_scan")
    graph.add_edge("output_scan", END)

    return graph


def compile_graph():
    return build_graph().compile()
