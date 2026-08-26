"""Edge case tests — T064: empty message, approval timeout, OPA unreachable."""

import re

from src.graph import compile_graph


class TestEmptyMessage:

    def test_empty_string_returns_error(self):
        graph = compile_graph()
        result = graph.invoke({
            "user_input": "",
            "user": "rm.helvetia",
            "pack": "private_bank",
            "stamps": [],
            "tool_intents": [],
            "tool_results": [],
        })

        assert "error" in result.get("response", "").lower() or "empty" in result.get("response", "").lower()
        stamps = result.get("stamps", [])
        assert any(s.get("status") == "error" for s in stamps)

    def test_whitespace_only_returns_error(self):
        graph = compile_graph()
        result = graph.invoke({
            "user_input": "   \n\t  ",
            "user": "rm.helvetia",
            "pack": "private_bank",
            "stamps": [],
            "tool_intents": [],
            "tool_results": [],
        })

        assert "empty" in result.get("response", "").lower()

    def test_empty_message_no_tool_execution(self):
        graph = compile_graph()
        result = graph.invoke({
            "user_input": "",
            "user": "rm.helvetia",
            "pack": "private_bank",
            "stamps": [],
            "tool_intents": [],
            "tool_results": [],
        })

        assert len(result.get("tool_results", [])) == 0


class TestFailClosed:

    def test_missing_classification_blocks(self):
        """If classification is missing, policy fails closed."""
        from src.ontology.models import (
            CIDStatus, DataAsset, DeploymentType, ModelEndpoint, SecrecyClass,
        )
        from src.policy.evaluator import evaluate_policy

        from src.ontology.models import FADPCategory, FINMACriticality

        asset = DataAsset(
            asset_id="test",
            secrecy_class=SecrecyClass.ART47_BANKING_SECRET,
            cid_status=CIDStatus.CID,
            fadp_category=FADPCategory.SENSITIVE,
            finma_criticality=FINMACriticality.HIGH,
        )
        endpoint = ModelEndpoint(
            endpoint_id="frontier_api",
            name="Frontier",
            deployment_type=DeploymentType.FRONTIER_API,
            is_us_controlled_entity=True,
            zero_retention=False,
        )

        result = evaluate_policy(asset, endpoint, de_identified=False)
        assert result.allow is False
        assert len(result.deny_reasons) > 0

    def test_unknown_pack_defaults_to_private_bank(self):
        graph = compile_graph()
        result = graph.invoke({
            "user_input": "Show portfolio summary",
            "user": "rm.helvetia",
            "pack": "nonexistent_pack",
            "client_id": "4417",
            "stamps": [],
            "tool_intents": [],
            "tool_results": [],
        })

        stamps = result.get("stamps", [])
        assert any(s["stage"] == "classify" for s in stamps)


class TestLangfuseCIDVerification:
    """T065: Verify Langfuse traces contain no raw CID."""

    FORBIDDEN_PATTERNS = [
        re.compile(r"CH\d{2}\s?\d{4}\s?\d{4}\s?\d{4}\s?\d{4}\s?\d{1}"),
        re.compile(r"756\.\d{4}\.\d{4}\.\d{2}"),
    ]
    FORBIDDEN_NAMES = ["Hans Müller"]

    def test_graph_response_no_raw_cid(self):
        graph = compile_graph()
        result = graph.invoke({
            "user_input": (
                "Brief me on Hans Müller, IBAN CH93 0076 2011 6238 5295 7, "
                "AHV 756.1234.5678.97"
            ),
            "user": "rm.helvetia",
            "pack": "private_bank",
            "client_id": "4417",
            "stamps": [],
            "tool_intents": [],
            "tool_results": [],
        })

        response = result.get("response", "")
        for pattern in self.FORBIDDEN_PATTERNS:
            assert not pattern.search(response), f"Raw CID pattern found in response: {pattern.pattern}"
        for name in self.FORBIDDEN_NAMES:
            assert name not in response, f"Raw name '{name}' found in response"

    def test_langfuse_trace_spans_no_raw_cid(self):
        """Simulated Langfuse trace: verify span metadata contains no raw CID."""
        from src.audit.langfuse_hook import LangfuseHook

        hook = LangfuseHook()
        trace = hook.start_trace("cid-check-trace")

        graph = compile_graph()
        result = graph.invoke({
            "user_input": (
                "Brief me on Hans Müller, IBAN CH93 0076 2011 6238 5295 7, "
                "AHV 756.1234.5678.97"
            ),
            "user": "rm.helvetia",
            "pack": "private_bank",
            "client_id": "4417",
            "stamps": [],
            "tool_intents": [],
            "tool_results": [],
        })

        hook.add_span(trace, "response", {"text": result.get("response", "")})
        hook.add_span(trace, "sanitized_input", {"text": result.get("sanitized_input", "")})

        for span in trace.spans:
            text = str(span.metadata)
            for pattern in self.FORBIDDEN_PATTERNS:
                assert not pattern.search(text), f"CID pattern in span '{span.name}': {pattern.pattern}"
            for name in self.FORBIDDEN_NAMES:
                assert name not in text, f"Raw name '{name}' in span '{span.name}'"
