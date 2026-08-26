"""LangGraph state definition for the CaMeL-lite pipeline."""

from __future__ import annotations

from typing import Annotated, Any, Optional

from langgraph.graph.message import add_messages
from typing_extensions import TypedDict


class ToolCallIntent(TypedDict, total=False):
    tool_name: str
    args: dict[str, Any]
    capability_id: str


class ToolResult(TypedDict, total=False):
    tool_name: str
    result: Any
    blocked: bool
    block_reason: str


class PipelineStamp(TypedDict, total=False):
    stage: str
    status: str
    detail: dict[str, Any]


class LimesState(TypedDict, total=False):
    messages: Annotated[list, add_messages]
    user: str
    pack: str
    client_id: Optional[str]
    matter_id: Optional[str]
    user_input: str
    sanitized_input: str
    classification: Optional[dict[str, Any]]
    policy_result: Optional[dict[str, Any]]
    tool_intents: list[ToolCallIntent]
    tool_results: list[ToolResult]
    stamps: list[PipelineStamp]
    response: str
    needs_approval: bool
    approval_decision: Optional[str]
    endpoint_id: str
    de_identified: bool
    audit_record_id: Optional[str]
