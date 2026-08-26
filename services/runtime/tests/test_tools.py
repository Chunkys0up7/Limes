"""Tool contract tests — verify mocked tools return correct fixture data."""

from src.tools.registry import (
    abstract_market_query,
    citation_verify,
    portfolio_summary,
    retrieve_notes,
    sanctions_screen,
)


def test_portfolio_summary_returns_data():
    result = portfolio_summary(client_id="4417")
    assert result["client_id"] == "4417"
    assert result["total_value"] == 4235000.00
    assert result["currency"] == "CHF"
    assert len(result["top_holdings"]) > 0


def test_sanctions_screen_returns_clear():
    result = sanctions_screen(identity_placeholder="<PERSON_0>")
    assert result["hit"] is False
    assert result["status"] == "clear"


def test_retrieve_notes_returns_markdown():
    result = retrieve_notes(client_id="4417")
    assert "Hans Müller" in result
    assert "Portfolio Review" in result or "portfolio" in result.lower()


def test_citation_verify_valid():
    result = citation_verify(case_ref="BGE 142 III 364")
    assert result["valid"] is True
    assert result["confidence"] > 0.5


def test_citation_verify_invalid():
    result = citation_verify(case_ref="BGE 999 III 999")
    assert result["valid"] is False
    assert result["confidence"] == 0.0


def test_market_query_returns_indices():
    result = abstract_market_query()
    assert "spi_ytd_pct" in result
    assert "smi_ytd_pct" in result
    assert result["snapshot_date"] == "2026-08-25"
