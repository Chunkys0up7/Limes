package limes.policy

import rego.v1

default allow := false

allow if {
    input.secrecy_class == "none"
    input.cid_status == "nonCID"
}

allow if {
    input.secrecy_class != "none"
    input.endpoint.deployment_type == "onPrem"
}

allow if {
    input.secrecy_class != "none"
    input.endpoint.deployment_type == "swissSovereignCloud"
    not input.endpoint.is_us_controlled_entity
}

duties contains duty if {
    input.secrecy_class != "none"
    input.endpoint.deployment_type == "frontierAPI"
    duty := "approval_required"
}

duties contains duty if {
    input.cid_status == "CID"
    input.endpoint.deployment_type == "frontierAPI"
    duty := "de_identification_required"
}

deny_reasons contains reason if {
    input.secrecy_class == "Art47BankingSecret"
    input.endpoint.is_us_controlled_entity
    not input.de_identified
    reason := "Art. 47 Banking Act: CID must not be sent to US-controlled endpoint without de-identification"
}

deny_reasons contains reason if {
    input.ethical_wall_group != ""
    input.user_wall_group != input.ethical_wall_group
    reason := "Ethical wall violation: user not in required wall group"
}
