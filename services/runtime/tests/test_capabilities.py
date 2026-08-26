"""Capability table tests — verify tool access control."""

from src.policy.capabilities import check_capability, get_required_capability


def test_rm_can_read_portfolio_4417():
    assert check_capability("portfolio_summary", "cap_read_portfolio:4417", "rm.helvetia") is True


def test_rm_cannot_verify_citations():
    assert check_capability("citation_verify", "cap_citation_verify:some-ref", "rm.helvetia") is False


def test_associate_ew7_can_verify_citations():
    assert check_capability("citation_verify", "cap_citation_verify:any-ref", "associate.ew7") is True


def test_associate_other_cannot_read_matter_notes():
    assert check_capability("retrieve_notes", "cap_read_notes:M-2026-0412", "associate.other") is False


def test_unknown_tool_denied():
    assert check_capability("nonexistent_tool", "cap_whatever:1", "rm.helvetia") is False


def test_unknown_user_denied():
    assert check_capability("portfolio_summary", "cap_read_portfolio:4417", "unknown_user") is False


def test_wildcard_capability():
    assert check_capability("sanctions_screen", "cap_aml_screen:placeholder-1", "rm.helvetia") is True


def test_get_required_capability():
    cap = get_required_capability("portfolio_summary")
    assert cap is not None
    assert cap.tool_name == "portfolio_summary"
    assert "cap_read_portfolio" in cap.capability_pattern


def test_get_unknown_capability():
    assert get_required_capability("nonexistent") is None
