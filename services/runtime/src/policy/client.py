"""OPA policy evaluation client — HTTP calls to OPA sidecar."""

import httpx

from src.config import settings
from src.ontology.models import DataAsset, ModelEndpoint, PolicyResult


async def evaluate_opa(
    asset: DataAsset,
    endpoint: ModelEndpoint,
    de_identified: bool = False,
    user_wall_group: str = "",
) -> PolicyResult:
    input_data = {
        "secrecy_class": asset.secrecy_class.value,
        "cid_status": asset.cid_status.value,
        "fadp_category": asset.fadp_category.value,
        "finma_criticality": asset.finma_criticality.value,
        "ethical_wall_group": asset.ethical_wall_group or "",
        "user_wall_group": user_wall_group,
        "de_identified": de_identified,
        "endpoint": {
            "deployment_type": endpoint.deployment_type.value,
            "is_us_controlled_entity": endpoint.is_us_controlled_entity,
            "zero_retention": endpoint.zero_retention,
        },
    }

    async with httpx.AsyncClient(timeout=2.0) as client:
        try:
            resp = await client.post(
                f"{settings.opa_url}/v1/data/limes/policy",
                json={"input": input_data},
            )
            resp.raise_for_status()
            result = resp.json().get("result", {})

            return PolicyResult(
                allow=result.get("allow", False),
                duties=list(result.get("duties", [])),
                deny_reasons=list(result.get("deny_reasons", [])),
            )
        except (httpx.HTTPError, httpx.TimeoutException):
            return PolicyResult(
                allow=False,
                duties=[],
                deny_reasons=["Policy engine unreachable — fail closed"],
            )
