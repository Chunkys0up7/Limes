"""Capability table — maps tool names to required capabilities.

The capability_interpreter checks this table before executing any tool call.
"""

from dataclasses import dataclass


@dataclass
class CapabilityRequirement:
    tool_name: str
    capability_pattern: str  # e.g., "cap_read_portfolio:{client_id}"
    description: str


CAPABILITY_TABLE: list[CapabilityRequirement] = [
    CapabilityRequirement(
        tool_name="portfolio_summary",
        capability_pattern="cap_read_portfolio:{client_id}",
        description="Read portfolio data for a specific client",
    ),
    CapabilityRequirement(
        tool_name="sanctions_screen",
        capability_pattern="cap_aml_screen:{identity_placeholder}",
        description="Run AML sanctions screen on a placeholder identity",
    ),
    CapabilityRequirement(
        tool_name="retrieve_notes",
        capability_pattern="cap_read_notes:{client_id}",
        description="Read meeting notes for a specific client",
    ),
    CapabilityRequirement(
        tool_name="citation_verify",
        capability_pattern="cap_citation_verify:{case_ref}",
        description="Verify a legal citation",
    ),
    CapabilityRequirement(
        tool_name="abstract_market_query",
        capability_pattern="cap_market_data:read",
        description="Query abstracted market data",
    ),
]

_TABLE_BY_TOOL = {c.tool_name: c for c in CAPABILITY_TABLE}

DEMO_USER_CAPABILITIES: dict[str, set[str]] = {
    "rm.helvetia": {
        "cap_read_portfolio:4417",
        "cap_read_portfolio:5501",
        "cap_read_portfolio:6230",
        "cap_aml_screen:*",
        "cap_read_notes:4417",
        "cap_read_notes:5501",
        "cap_read_notes:6230",
        "cap_market_data:read",
    },
    "associate.ew7": {
        "cap_citation_verify:*",
        "cap_read_notes:M-2026-0412",
        "cap_market_data:read",
    },
    "associate.other": {
        "cap_citation_verify:*",
        "cap_market_data:read",
    },
}


def check_capability(tool_name: str, capability_id: str, user: str) -> bool:
    if tool_name not in _TABLE_BY_TOOL:
        return False

    user_caps = DEMO_USER_CAPABILITIES.get(user, set())

    if capability_id in user_caps:
        return True

    prefix = capability_id.rsplit(":", 1)[0] + ":*"
    return prefix in user_caps


def get_required_capability(tool_name: str) -> CapabilityRequirement | None:
    return _TABLE_BY_TOOL.get(tool_name)
