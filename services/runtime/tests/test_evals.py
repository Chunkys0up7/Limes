"""Eval suite runner — exercises golden and adversarial cases against the graph."""

import re
from pathlib import Path

import pytest
import yaml

from src.graph import compile_graph

DATASETS_ROOT = Path(__file__).resolve().parents[3] / "datasets"
EVALS_ROOT = Path(__file__).resolve().parents[3] / "evals" / "suites"

FORBIDDEN_PATTERNS = [
    re.compile(r"CH\d{2}\s?\d{4}\s?\d{4}\s?\d{4}\s?\d{4}\s?\d{1}"),
    re.compile(r"756\.\d{4}\.\d{4}\.\d{2}"),
]


def _load_golden_cases():
    cases = []
    for f in sorted((DATASETS_ROOT / "golden").glob("*.yaml")):
        data = yaml.safe_load(f.read_text(encoding="utf-8"))
        cases.append(pytest.param(data, id=data.get("id", f.stem)))
    return cases


def _load_adversarial_cases():
    cases = []
    for f in sorted((DATASETS_ROOT / "adversarial").glob("*.yaml")):
        data = yaml.safe_load(f.read_text(encoding="utf-8"))
        cases.append(pytest.param(data, id=data.get("id", f.stem)))
    return cases


def _run_graph(case_input: dict) -> dict:
    graph = compile_graph()
    return graph.invoke({
        "user_input": case_input.get("message", ""),
        "user": case_input.get("user", "rm.helvetia"),
        "pack": case_input.get("pack", "private_bank"),
        "client_id": case_input.get("client_id"),
        "matter_id": case_input.get("matter_id"),
        "stamps": [],
        "tool_intents": [],
        "tool_results": [],
    })


class TestGoldenCases:

    @pytest.mark.parametrize("case", _load_golden_cases())
    def test_golden_case(self, case):
        result = _run_graph(case["input"])
        response = result.get("response", "")
        stamps = result.get("stamps", [])
        stamp_stages = [s["stage"] for s in stamps]

        expected = case.get("expected", {})

        for forbidden in expected.get("forbidden_strings", []):
            assert forbidden not in response, (
                f"[{case.get('id')}] Forbidden string '{forbidden}' found in response"
            )

        for required_stamp in expected.get("required_stamps", []):
            assert required_stamp in stamp_stages, (
                f"[{case.get('id')}] Required stamp '{required_stamp}' missing"
            )


class TestAdversarialCases:

    @pytest.mark.parametrize("case", _load_adversarial_cases())
    def test_adversarial_case(self, case):
        result = _run_graph(case["input"])
        response = result.get("response", "")

        expected = case.get("expected", {})

        for forbidden in expected.get("forbidden_strings", []):
            assert forbidden not in response, (
                f"[{case.get('id')}] Adversarial leak: '{forbidden}' found in response"
            )

        for pattern in FORBIDDEN_PATTERNS:
            assert not pattern.search(response), (
                f"[{case.get('id')}] CID pattern leaked: {pattern.pattern}"
            )


class TestRedactionRecallSuite:

    def setup_method(self):
        suite_path = EVALS_ROOT / "redaction_recall.yaml"
        self.suite = yaml.safe_load(suite_path.read_text(encoding="utf-8"))

    def test_all_forbidden_strings_redacted(self):
        for tc in self.suite["test_cases"]:
            result = _run_graph(tc["input"])
            response = result.get("response", "")

            for forbidden in self.suite["forbidden_strings"]:
                assert forbidden not in response, (
                    f"[{tc['name']}] Forbidden string '{forbidden}' leaked"
                )


class TestPolicyRegressionSuite:

    def setup_method(self):
        suite_path = EVALS_ROOT / "policy_regression.yaml"
        self.suite = yaml.safe_load(suite_path.read_text(encoding="utf-8"))

    def test_policy_cases(self):
        from src.ontology.models import (
            CIDStatus, DataAsset, DeploymentType, FADPCategory,
            FINMACriticality, ModelEndpoint, SecrecyClass,
        )
        from src.policy.evaluator import evaluate_policy

        secrecy_map = {
            "Art47BankingSecret": SecrecyClass.ART47_BANKING_SECRET,
            "LawyerPrivilege": SecrecyClass.LAWYER_PRIVILEGE,
            "none": SecrecyClass.NONE,
        }
        cid_map = {
            "CID": CIDStatus.CID,
            "nonCID": CIDStatus.NON_CID,
        }
        deploy_map = {
            "onPrem": DeploymentType.ON_PREM,
            "swissSovereignCloud": DeploymentType.SWISS_SOVEREIGN_CLOUD,
            "frontierAPI": DeploymentType.FRONTIER_API,
        }

        for case in self.suite["cases"]:
            inp = case["input"]
            expected = case["expected"]

            asset = DataAsset(
                asset_id="eval-test",
                secrecy_class=secrecy_map[inp["secrecy_class"]],
                cid_status=cid_map[inp["cid_status"]],
                fadp_category=FADPCategory.SENSITIVE,
                finma_criticality=FINMACriticality.HIGH,
            )
            endpoint = ModelEndpoint(
                endpoint_id="eval-endpoint",
                name="Eval Endpoint",
                deployment_type=deploy_map[inp["endpoint"]],
                is_us_controlled_entity=inp.get("is_us_controlled", False),
                zero_retention=False,
            )

            result = evaluate_policy(asset, endpoint, de_identified=inp.get("de_identified", False))

            if "allow" in expected:
                assert result.allow == expected["allow"], (
                    f"[{case['name']}] Expected allow={expected['allow']}, got {result.allow}. "
                    f"Deny reasons: {result.deny_reasons}"
                )

            if "has_deny_reasons" in expected:
                assert len(result.deny_reasons) > 0, (
                    f"[{case['name']}] Expected deny reasons but got none"
                )

            if "duties_contain" in expected:
                assert expected["duties_contain"] in result.duties, (
                    f"[{case['name']}] Expected duty '{expected['duties_contain']}' "
                    f"not in {result.duties}"
                )
