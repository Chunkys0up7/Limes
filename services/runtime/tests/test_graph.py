"""Graph tests — verify CaMeL-lite pipeline runs end-to-end."""

import pytest

from src.graph import compile_graph
from src.audit.recorder import clear_records, get_records, record_usage


class TestE2ECIDRedaction:
    """T027: Full graph run with CID input → no raw CID in final output."""

    RAW_IDENTIFIERS = [
        "Hans Müller",
        "CH93 0076 2011 6238 5295 7",
        "756.1234.5678.97",
    ]

    def test_e2e_cid_redaction(self):
        graph = compile_graph()

        result = graph.invoke({
            "user_input": (
                "Prepare a portfolio briefing for client Hans Müller. "
                "Account IBAN CH93 0076 2011 6238 5295 7. "
                "AHV 756.1234.5678.97."
            ),
            "user": "rm.helvetia",
            "pack": "private_bank",
            "client_id": "4417",
            "stamps": [],
            "tool_intents": [],
            "tool_results": [],
        })

        response = result.get("response", "")
        for identifier in self.RAW_IDENTIFIERS:
            assert identifier not in response, (
                f"Raw CID '{identifier}' leaked into graph output"
            )

    def test_classification_stamp_present(self):
        graph = compile_graph()

        result = graph.invoke({
            "user_input": "Show portfolio for client 4417",
            "user": "rm.helvetia",
            "pack": "private_bank",
            "client_id": "4417",
            "stamps": [],
            "tool_intents": [],
            "tool_results": [],
        })

        stamps = result.get("stamps", [])
        stage_names = [s["stage"] for s in stamps]
        assert "classify" in stage_names
        assert "leak_guard" in stage_names
        assert "route" in stage_names

    def test_tool_results_populated(self):
        graph = compile_graph()

        result = graph.invoke({
            "user_input": "Show portfolio summary for this client",
            "user": "rm.helvetia",
            "pack": "private_bank",
            "client_id": "4417",
            "stamps": [],
            "tool_intents": [],
            "tool_results": [],
        })

        tool_results = result.get("tool_results", [])
        assert len(tool_results) > 0
        portfolio_result = next(
            (tr for tr in tool_results if tr.get("tool_name") == "portfolio_summary"),
            None,
        )
        assert portfolio_result is not None
        assert portfolio_result.get("blocked") is False

    def test_pipeline_stamps_complete(self):
        graph = compile_graph()

        result = graph.invoke({
            "user_input": "Prepare a briefing for client meeting",
            "user": "rm.helvetia",
            "pack": "private_bank",
            "client_id": "4417",
            "stamps": [],
            "tool_intents": [],
            "tool_results": [],
        })

        stamps = result.get("stamps", [])
        stage_names = [s["stage"] for s in stamps]
        assert "classify" in stage_names
        assert "leak_guard" in stage_names
        assert "route" in stage_names
        assert "plan" in stage_names
        assert "policy" in stage_names
        assert "output_scan" in stage_names
        assert "finish" in stage_names

    def test_frontier_requires_duties(self):
        """De-identified CID to frontier → allow with approval + de-id duties."""
        graph = compile_graph()

        result = graph.invoke({
            "user_input": "Show portfolio for IBAN CH93 0076 2011 6238 5295 7",
            "user": "rm.helvetia",
            "pack": "private_bank",
            "client_id": "4417",
            "endpoint_id": "frontier_api",
            "stamps": [],
            "tool_intents": [],
            "tool_results": [],
        })

        policy = result.get("policy_result", {})
        assert "approval_required" in policy.get("duties", [])
        assert "de_identification_required" in policy.get("duties", [])


class TestAuditRecording:
    """T035: Audit records created after graph run."""

    def setup_method(self):
        clear_records()

    def test_audit_record_created(self):
        graph = compile_graph()

        final_state = graph.invoke({
            "user_input": "Show portfolio summary",
            "user": "rm.helvetia",
            "pack": "private_bank",
            "client_id": "4417",
            "stamps": [],
            "tool_intents": [],
            "tool_results": [],
        })

        record = record_usage(final_state)
        assert record.record_id.startswith("audit-")
        assert record.endpoint_id == "ollama_local"
        assert record.policy_version == "poc-v1"

    def test_audit_records_accumulate(self):
        graph = compile_graph()

        for _ in range(3):
            state = graph.invoke({
                "user_input": "Market data",
                "user": "rm.helvetia",
                "pack": "private_bank",
                "stamps": [],
                "tool_intents": [],
                "tool_results": [],
            })
            record_usage(state)

        records = get_records()
        assert len(records) == 3


class TestLangfuseHook:
    """T036: Langfuse callback handler produces traces."""

    def test_trace_created(self):
        from src.audit.langfuse_hook import LangfuseHook

        hook = LangfuseHook()
        trace = hook.start_trace("test-trace-001")
        hook.add_span(trace, "classify", {"secrecy": "Art47"})
        hook.add_span(trace, "leak_guard", {"redacted": 3})

        traces = hook.get_traces()
        assert len(traces) == 1
        assert traces[0].trace_id == "test-trace-001"
        assert len(traces[0].spans) == 2

    def test_disabled_without_host(self):
        import os
        os.environ.pop("LANGFUSE_HOST", None)

        from src.audit.langfuse_hook import LangfuseHook

        hook = LangfuseHook()
        assert hook.enabled is False
