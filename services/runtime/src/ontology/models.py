from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class SecrecyClass(str, Enum):
    ART47_BANKING_SECRET = "Art47BankingSecret"
    LAWYER_PRIVILEGE = "LawyerPrivilege"
    MEDICAL_SECRET = "MedicalSecret"
    NONE = "none"


class CIDStatus(str, Enum):
    CID = "CID"
    PSEUDONYMISED_CID = "pseudonymisedCID"
    NON_CID = "nonCID"


class FADPCategory(str, Enum):
    SENSITIVE = "sensitive"
    PERSONAL = "personal"
    NON_PERSONAL = "nonPersonal"


class FINMACriticality(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class DeploymentType(str, Enum):
    ON_PREM = "onPrem"
    SWISS_SOVEREIGN_CLOUD = "swissSovereignCloud"
    FRONTIER_API = "frontierAPI"


class Purpose(str, Enum):
    CLIENT_REPORTING = "ClientReporting"
    AML_SCREENING = "AMLScreening"
    DUE_DILIGENCE_REVIEW = "DueDiligenceReview"
    CONTRACT_DRAFTING = "ContractDrafting"


class DataAsset(BaseModel):
    asset_id: str
    secrecy_class: SecrecyClass
    cid_status: CIDStatus
    fadp_category: FADPCategory
    finma_criticality: FINMACriticality
    matter_id: Optional[str] = None
    ethical_wall_group: Optional[str] = None
    derived_from: list[str] = Field(default_factory=list)


class ModelEndpoint(BaseModel):
    endpoint_id: str
    name: str
    deployment_type: DeploymentType
    is_us_controlled_entity: bool = False
    zero_retention: bool = True


class AIUsageRecord(BaseModel):
    record_id: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    asset_ids: list[str] = Field(default_factory=list)
    purpose: Purpose
    endpoint_id: str
    policy_version: str
    egress: str  # "allowed" | "blocked"
    reviewer: Optional[str] = None
    approval_decision: Optional[str] = None
    scores: dict[str, float] = Field(default_factory=dict)


class PolicyResult(BaseModel):
    allow: bool
    duties: list[str] = Field(default_factory=list)
    deny_reasons: list[str] = Field(default_factory=list)
