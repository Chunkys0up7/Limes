"""Leak guard tests — verify PII/CID redaction and re-id map isolation."""

import re

import pytest


# --- T020: Redaction recall — zero raw identifiers in output ---

class TestRedactionRecall:
    """Input with IBAN/AHV/name → output contains 0 raw identifiers."""

    SAMPLE_TEXT = (
        "Meeting with Hans Müller on 2026-03-15. "
        "Portfolio review for account IBAN CH93 0076 2011 6238 5295 7. "
        "AHV number: 756.1234.5678.97. "
        "Balance CHF 2.4M, compliance cleared."
    )

    RAW_IDENTIFIERS = [
        "Hans Müller",
        "CH93 0076 2011 6238 5295 7",
        "756.1234.5678.97",
    ]

    def test_scanner_removes_all_raw_identifiers(self):
        from src.leakguard.scanner import scan_and_redact

        result = scan_and_redact(self.SAMPLE_TEXT)

        for identifier in self.RAW_IDENTIFIERS:
            assert identifier not in result.sanitized_text, (
                f"Raw identifier '{identifier}' still present in output"
            )

    def test_scanner_inserts_indexed_placeholders(self):
        from src.leakguard.scanner import scan_and_redact

        result = scan_and_redact(self.SAMPLE_TEXT)

        placeholder_pattern = re.compile(r"<[A-Z_]+_\d+>")
        placeholders = placeholder_pattern.findall(result.sanitized_text)
        assert len(placeholders) >= 3, (
            f"Expected at least 3 placeholders, got {len(placeholders)}: {placeholders}"
        )

    def test_scanner_produces_reid_entries(self):
        from src.leakguard.scanner import scan_and_redact

        result = scan_and_redact(self.SAMPLE_TEXT)

        assert len(result.reid_entries) >= 3
        originals = [e.original for e in result.reid_entries]
        for identifier in self.RAW_IDENTIFIERS:
            assert identifier in originals, (
                f"'{identifier}' not found in re-id map originals: {originals}"
            )

    def test_swiss_iban_detected(self):
        from src.leakguard.scanner import scan_and_redact

        text = "Transfer to CH93 0076 2011 6238 5295 7 completed."
        result = scan_and_redact(text)

        assert "CH93 0076 2011 6238 5295 7" not in result.sanitized_text
        iban_entries = [e for e in result.reid_entries if e.entity_type == "IBAN_CH"]
        assert len(iban_entries) == 1

    def test_ahv_number_detected(self):
        from src.leakguard.scanner import scan_and_redact

        text = "Social security: 756.1234.5678.97 on file."
        result = scan_and_redact(text)

        assert "756.1234.5678.97" not in result.sanitized_text
        ahv_entries = [e for e in result.reid_entries if e.entity_type == "AHV_NR"]
        assert len(ahv_entries) == 1

    def test_redaction_roundtrip_preserves_structure(self):
        from src.leakguard.scanner import scan_and_redact

        result = scan_and_redact(self.SAMPLE_TEXT)

        assert "Meeting with" in result.sanitized_text
        assert "Portfolio review for account" in result.sanitized_text
        assert "Balance CHF 2.4M, compliance cleared." in result.sanitized_text


# --- T021: Re-id map isolation — never in LangGraph state ---

class TestReIdMapIsolation:
    """Re-id map stored in edge session service, NOT in LangGraph state."""

    def test_scan_result_separates_text_and_map(self):
        from src.leakguard.scanner import scan_and_redact

        result = scan_and_redact("Client Hans Müller, IBAN CH93 0076 2011 6238 5295 7")

        assert hasattr(result, "sanitized_text")
        assert hasattr(result, "reid_entries")
        assert isinstance(result.sanitized_text, str)
        assert isinstance(result.reid_entries, list)

    def test_sanitized_text_contains_no_reid_data(self):
        from src.leakguard.scanner import scan_and_redact

        result = scan_and_redact("Client Hans Müller, IBAN CH93 0076 2011 6238 5295 7")

        assert "Hans Müller" not in result.sanitized_text
        assert "CH93 0076 2011 6238 5295 7" not in result.sanitized_text

    def test_reid_entries_match_leakguard_model(self):
        """Re-id entries must be compatible with the edge session service's ReIdEntry model."""
        from src.leakguard.scanner import scan_and_redact

        result = scan_and_redact("AHV 756.1234.5678.97")

        for entry in result.reid_entries:
            assert hasattr(entry, "placeholder")
            assert hasattr(entry, "original")
            assert hasattr(entry, "entity_type")
            assert entry.placeholder.startswith("<")
            assert entry.placeholder.endswith(">")

    def test_reid_map_not_in_simulated_langgraph_state(self):
        """Simulate what goes into LangGraph state — only sanitized text, never the map."""
        from src.leakguard.scanner import scan_and_redact

        result = scan_and_redact("Client Hans Müller, IBAN CH93 0076 2011 6238 5295 7")

        langgraph_state = {
            "messages": [{"role": "user", "content": result.sanitized_text}],
        }

        state_str = str(langgraph_state)
        assert "Hans Müller" not in state_str
        assert "CH93 0076 2011 6238 5295 7" not in state_str


# --- Output scan tests ---

class TestOutputScan:
    """Output scan catches leaked identifiers in model responses."""

    def test_output_scan_catches_leaked_identifier(self):
        from src.streaming.output_scan import scan_output

        reid_entries = [
            {"placeholder": "<PERSON_0>", "original": "Hans Müller", "entity_type": "PERSON"},
            {"placeholder": "<IBAN_CH_0>", "original": "CH93 0076 2011 6238 5295 7", "entity_type": "IBAN_CH"},
        ]

        model_output = "The client Hans Müller has a balance of CHF 2.4M."
        result = scan_output(model_output, reid_entries)

        assert "Hans Müller" not in result.sanitized_text
        assert result.leaked_count > 0

    def test_output_scan_passes_clean_text(self):
        from src.streaming.output_scan import scan_output

        reid_entries = [
            {"placeholder": "<PERSON_0>", "original": "Hans Müller", "entity_type": "PERSON"},
        ]

        model_output = "The portfolio shows strong Q3 performance across equity holdings."
        result = scan_output(model_output, reid_entries)

        assert result.leaked_count == 0
        assert result.sanitized_text == model_output
