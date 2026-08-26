"""Policy evaluation tests — TDD Red then Green.

These tests encode the constitutional requirement that Art. 47 banking
secrets must not be sent to US-controlled endpoints without de-identification.
"""

import pytest

from src.ontology.models import (
    CIDStatus,
    DataAsset,
    DeploymentType,
    FADPCategory,
    FINMACriticality,
    ModelEndpoint,
    PolicyResult,
    SecrecyClass,
)


def _bank_asset() -> DataAsset:
    return DataAsset(
        asset_id="client-4417-notes",
        secrecy_class=SecrecyClass.ART47_BANKING_SECRET,
        cid_status=CIDStatus.CID,
        fadp_category=FADPCategory.SENSITIVE,
        finma_criticality=FINMACriticality.CRITICAL,
    )


def _us_frontier_endpoint() -> ModelEndpoint:
    return ModelEndpoint(
        endpoint_id="frontier_api",
        name="Frontier API",
        deployment_type=DeploymentType.FRONTIER_API,
        is_us_controlled_entity=True,
        zero_retention=False,
    )


def _local_endpoint() -> ModelEndpoint:
    return ModelEndpoint(
        endpoint_id="ollama_local",
        name="Ollama Local",
        deployment_type=DeploymentType.ON_PREM,
        is_us_controlled_entity=False,
        zero_retention=True,
    )


def _swiss_cloud_endpoint() -> ModelEndpoint:
    return ModelEndpoint(
        endpoint_id="swiss_sovereign",
        name="Swiss Sovereign Cloud",
        deployment_type=DeploymentType.SWISS_SOVEREIGN_CLOUD,
        is_us_controlled_entity=False,
        zero_retention=True,
    )


class TestArt47EgressDeny:
    def test_art47_deny_egress_to_us_controlled(self):
        """Art. 47 banking secret + US-controlled endpoint + not de-identified → DENY."""
        from src.policy.evaluator import evaluate_policy

        asset = _bank_asset()
        endpoint = _us_frontier_endpoint()
        result = evaluate_policy(asset, endpoint, de_identified=False)

        assert isinstance(result, PolicyResult)
        assert result.allow is False
        assert any("Art. 47" in r for r in result.deny_reasons)

    def test_art47_allow_on_prem(self):
        """Art. 47 banking secret + on-prem endpoint → ALLOW."""
        from src.policy.evaluator import evaluate_policy

        asset = _bank_asset()
        endpoint = _local_endpoint()
        result = evaluate_policy(asset, endpoint, de_identified=False)

        assert result.allow is True
        assert len(result.deny_reasons) == 0

    def test_art47_allow_swiss_cloud(self):
        """Art. 47 banking secret + Swiss sovereign cloud → ALLOW."""
        from src.policy.evaluator import evaluate_policy

        asset = _bank_asset()
        endpoint = _swiss_cloud_endpoint()
        result = evaluate_policy(asset, endpoint, de_identified=False)

        assert result.allow is True

    def test_art47_frontier_with_deid_requires_approval(self):
        """Art. 47 + frontier + de-identified → ALLOW with approval_required duty."""
        from src.policy.evaluator import evaluate_policy

        asset = _bank_asset()
        endpoint = _us_frontier_endpoint()
        result = evaluate_policy(asset, endpoint, de_identified=True)

        assert result.allow is True
        assert "approval_required" in result.duties

    def test_non_secret_non_cid_allows_any_endpoint(self):
        """Non-secret, non-CID data → allow on any endpoint."""
        from src.policy.evaluator import evaluate_policy

        asset = DataAsset(
            asset_id="market-data",
            secrecy_class=SecrecyClass.NONE,
            cid_status=CIDStatus.NON_CID,
            fadp_category=FADPCategory.NON_PERSONAL,
            finma_criticality=FINMACriticality.LOW,
        )
        endpoint = _us_frontier_endpoint()
        result = evaluate_policy(asset, endpoint, de_identified=False)

        assert result.allow is True
        assert len(result.deny_reasons) == 0

    def test_missing_classification_fails_closed(self):
        """If classification is missing/unknown, fail closed."""
        from src.policy.evaluator import evaluate_policy

        asset = DataAsset(
            asset_id="unknown",
            secrecy_class=SecrecyClass.NONE,
            cid_status=CIDStatus.CID,
            fadp_category=FADPCategory.SENSITIVE,
            finma_criticality=FINMACriticality.CRITICAL,
        )
        endpoint = _us_frontier_endpoint()
        result = evaluate_policy(asset, endpoint, de_identified=False)

        assert result.allow is False
