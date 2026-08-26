"""Capability interpreter node — checks policy + capability, executes or blocks.

Deterministic node: receives proposed tool calls from the planner, checks each
against the policy evaluator and capability table, then executes allowed tools
or returns a structured block.
"""

from __future__ import annotations

from src.graph_state import LimesState, ToolResult
from src.ontology.models import (
    CIDStatus,
    DataAsset,
    DeploymentType,
    FADPCategory,
    FINMACriticality,
    ModelEndpoint,
    SecrecyClass,
)
from src.policy.capabilities import check_capability
from src.policy.evaluator import evaluate_policy
from src.tools.registry import TOOL_REGISTRY

ENDPOINTS = {
    "ollama_local": ModelEndpoint(
        endpoint_id="ollama_local",
        name="Ollama Local",
        deployment_type=DeploymentType.ON_PREM,
        is_us_controlled_entity=False,
        zero_retention=True,
    ),
    "swiss_sovereign_cloud": ModelEndpoint(
        endpoint_id="swiss_sovereign_cloud",
        name="Swiss Sovereign Cloud",
        deployment_type=DeploymentType.SWISS_SOVEREIGN_CLOUD,
        is_us_controlled_entity=False,
        zero_retention=True,
    ),
    "frontier_api": ModelEndpoint(
        endpoint_id="frontier_api",
        name="Frontier API",
        deployment_type=DeploymentType.FRONTIER_API,
        is_us_controlled_entity=True,
        zero_retention=False,
    ),
}


def capability_interpreter(state: LimesState) -> dict:
    intents = state.get("tool_intents", [])
    user = state.get("user", "")
    endpoint_id = state.get("endpoint_id", "ollama_local")
    de_identified = state.get("de_identified", False)
    classification = state.get("classification") or {}

    endpoint = ENDPOINTS.get(endpoint_id, ENDPOINTS["ollama_local"])

    asset = DataAsset(
        asset_id=classification.get("asset_id", "request"),
        secrecy_class=SecrecyClass(classification.get("secrecy_class", "none")),
        cid_status=CIDStatus(classification.get("cid_status", "nonCID")),
        fadp_category=FADPCategory(classification.get("fadp_category", "nonPersonal")),
        finma_criticality=FINMACriticality(classification.get("finma_criticality", "low")),
        matter_id=classification.get("matter_id"),
        ethical_wall_group=classification.get("ethical_wall_group"),
    )

    policy = evaluate_policy(asset, endpoint, de_identified)

    results: list[ToolResult] = []
    stamps = list(state.get("stamps", []))

    stamps.append({
        "stage": "policy",
        "status": "allow" if policy.allow else "deny",
        "detail": {
            "duties": policy.duties,
            "deny_reasons": policy.deny_reasons,
        },
    })

    if not policy.allow:
        stamps.append({"stage": "blocked", "status": "deny", "detail": {"reasons": policy.deny_reasons}})
        return {
            "tool_results": [],
            "stamps": stamps,
            "policy_result": policy.model_dump(),
            "response": f"Request blocked: {'; '.join(policy.deny_reasons)}",
        }

    needs_approval = "approval_required" in policy.duties

    for intent in intents:
        tool_name = intent["tool_name"]
        cap_id = intent.get("capability_id", "")
        args = intent.get("args", {})

        if not check_capability(tool_name, cap_id, user):
            results.append(ToolResult(
                tool_name=tool_name,
                result=None,
                blocked=True,
                block_reason=f"Capability denied: {cap_id} for user {user}",
            ))
            stamps.append({"stage": "tool", "status": "blocked", "detail": {"tool": tool_name}})
            continue

        tool_fn = TOOL_REGISTRY.get(tool_name)
        if tool_fn is None:
            results.append(ToolResult(
                tool_name=tool_name,
                result=None,
                blocked=True,
                block_reason=f"Unknown tool: {tool_name}",
            ))
            continue

        try:
            result = tool_fn(**args)
            results.append(ToolResult(
                tool_name=tool_name,
                result=result,
                blocked=False,
            ))
            stamps.append({"stage": "tool", "status": "done", "detail": {"tool": tool_name}})
        except Exception as exc:
            results.append(ToolResult(
                tool_name=tool_name,
                result=None,
                blocked=True,
                block_reason=str(exc),
            ))

    return {
        "tool_results": results,
        "stamps": stamps,
        "policy_result": policy.model_dump(),
        "needs_approval": needs_approval,
    }
