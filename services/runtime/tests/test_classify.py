"""Classification tests — verify classifier assigns correct values from pack context."""

from src.ontology.classify import PackContext, classify
from src.ontology.models import CIDStatus, FINMACriticality, SecrecyClass


def _bank_pack() -> PackContext:
    return PackContext(
        tenant="poc-helvetia",
        profession="banking",
        default_secrecy_class=SecrecyClass.ART47_BANKING_SECRET,
    )


def _law_pack() -> PackContext:
    return PackContext(
        tenant="poc-helvetia",
        profession="law",
        default_secrecy_class=SecrecyClass.LAWYER_PRIVILEGE,
    )


def test_classify_bank_notes_with_cid():
    content = "Client meeting notes. Portfolio review for IBAN CH93 0076 2011. AML screen clear."
    asset = classify("notes-4417", content, _bank_pack())

    assert asset.secrecy_class == SecrecyClass.ART47_BANKING_SECRET
    assert asset.cid_status == CIDStatus.CID
    assert asset.finma_criticality == FINMACriticality.CRITICAL


def test_classify_market_data_no_cid():
    content = "Global equity indices rose 2.3% in Q3. Bond yields stable."
    asset = classify("market-q3", content, _bank_pack())

    assert asset.cid_status == CIDStatus.NON_CID


def test_classify_law_privilege():
    content = "Confidential memo from attorney regarding due diligence on matter."
    asset = classify("memo-1", content, _law_pack(), matter_id="M-2026-0412", ethical_wall_group="EW-7")

    assert asset.secrecy_class == SecrecyClass.LAWYER_PRIVILEGE
    assert asset.matter_id == "M-2026-0412"
    assert asset.ethical_wall_group == "EW-7"


def test_classify_derived_inherits_cid():
    content = "Summary based on client portfolio data and IBAN records."
    asset = classify("summary-1", content, _bank_pack())

    assert asset.cid_status == CIDStatus.CID
