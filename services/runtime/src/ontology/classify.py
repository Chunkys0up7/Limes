"""Data classification — assigns secrecyClass, cidStatus, fadpCategory
from pack context and content analysis.
"""

from dataclasses import dataclass
from typing import Optional

from src.ontology.models import (
    CIDStatus,
    DataAsset,
    FADPCategory,
    FINMACriticality,
    SecrecyClass,
)

CID_INDICATORS = [
    "IBAN", "AHV", "account number", "portfolio", "client name",
    "date of birth", "passport", "social security",
]

BANKING_INDICATORS = [
    "portfolio", "holdings", "AML", "sanctions", "account",
    "trading", "assets under management", "client relationship",
]

LEGAL_INDICATORS = [
    "privilege", "confidential", "attorney", "court", "matter",
    "opposing party", "data room", "due diligence",
]


@dataclass
class PackContext:
    tenant: str
    profession: str  # "banking" | "law" | "medical"
    default_secrecy_class: SecrecyClass
    default_purpose: Optional[str] = None


def classify(
    asset_id: str,
    content: str,
    pack: PackContext,
    matter_id: Optional[str] = None,
    ethical_wall_group: Optional[str] = None,
) -> DataAsset:
    content_lower = content.lower()

    has_cid = any(ind.lower() in content_lower for ind in CID_INDICATORS)
    cid_status = CIDStatus.CID if has_cid else CIDStatus.NON_CID

    secrecy_class = pack.default_secrecy_class
    if pack.profession == "banking" and any(
        ind.lower() in content_lower for ind in BANKING_INDICATORS
    ):
        secrecy_class = SecrecyClass.ART47_BANKING_SECRET
    elif pack.profession == "law" and any(
        ind.lower() in content_lower for ind in LEGAL_INDICATORS
    ):
        secrecy_class = SecrecyClass.LAWYER_PRIVILEGE

    if has_cid:
        fadp_category = FADPCategory.SENSITIVE
    elif secrecy_class != SecrecyClass.NONE:
        fadp_category = FADPCategory.PERSONAL
    else:
        fadp_category = FADPCategory.NON_PERSONAL

    if secrecy_class != SecrecyClass.NONE and has_cid:
        criticality = FINMACriticality.CRITICAL
    elif secrecy_class != SecrecyClass.NONE:
        criticality = FINMACriticality.HIGH
    elif has_cid:
        criticality = FINMACriticality.MEDIUM
    else:
        criticality = FINMACriticality.LOW

    return DataAsset(
        asset_id=asset_id,
        secrecy_class=secrecy_class,
        cid_status=cid_status,
        fadp_category=fadp_category,
        finma_criticality=criticality,
        matter_id=matter_id,
        ethical_wall_group=ethical_wall_group,
    )
