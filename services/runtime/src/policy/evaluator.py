"""Local policy evaluator — deterministic allow/deny logic.

This mirrors the Rego rules in policy/policy.rego but runs in-process
for unit tests and as a fallback when OPA is not available. The OPA
client (client.py) calls the sidecar for production evaluation.
"""

from src.ontology.models import (
    CIDStatus,
    DataAsset,
    DeploymentType,
    ModelEndpoint,
    PolicyResult,
    SecrecyClass,
)


def evaluate_policy(
    asset: DataAsset,
    endpoint: ModelEndpoint,
    de_identified: bool = False,
) -> PolicyResult:
    deny_reasons: list[str] = []
    duties: list[str] = []

    if asset.cid_status == CIDStatus.CID and endpoint.is_us_controlled_entity and not de_identified:
        deny_reasons.append(
            "Art. 47 Banking Act: CID must not be sent to US-controlled endpoint "
            "without de-identification"
        )

    if (
        asset.secrecy_class == SecrecyClass.ART47_BANKING_SECRET
        and endpoint.is_us_controlled_entity
        and not de_identified
    ):
        deny_reasons.append(
            "Art. 47 Banking Act: banking secrets must not be sent to "
            "US-controlled endpoint without de-identification"
        )

    if asset.ethical_wall_group and endpoint.deployment_type == DeploymentType.FRONTIER_API:
        deny_reasons.append(
            "Ethical wall data must not leave on-prem/sovereign perimeter"
        )

    if endpoint.deployment_type == DeploymentType.FRONTIER_API and de_identified:
        duties.append("approval_required")

    if endpoint.deployment_type == DeploymentType.FRONTIER_API and asset.cid_status == CIDStatus.CID:
        duties.append("de_identification_required")

    if deny_reasons:
        return PolicyResult(allow=False, duties=duties, deny_reasons=deny_reasons)

    if asset.secrecy_class != SecrecyClass.NONE and endpoint.deployment_type == DeploymentType.ON_PREM:
        return PolicyResult(allow=True, duties=duties, deny_reasons=[])

    if asset.secrecy_class != SecrecyClass.NONE and endpoint.deployment_type == DeploymentType.SWISS_SOVEREIGN_CLOUD:
        if not endpoint.is_us_controlled_entity:
            return PolicyResult(allow=True, duties=duties, deny_reasons=[])

    if asset.secrecy_class == SecrecyClass.NONE and asset.cid_status == CIDStatus.NON_CID:
        return PolicyResult(allow=True, duties=duties, deny_reasons=[])

    if endpoint.deployment_type == DeploymentType.FRONTIER_API and de_identified:
        return PolicyResult(allow=True, duties=duties, deny_reasons=[])

    return PolicyResult(allow=False, duties=duties, deny_reasons=["No matching allow rule — fail closed"])
