package limes.policy_test

import data.limes.policy
import rego.v1

# Art. 47 banking secret + US-controlled endpoint + not de-identified → DENY
test_art47_deny_egress_us_controlled if {
    result := policy with input as {
        "secrecy_class": "Art47BankingSecret",
        "cid_status": "CID",
        "de_identified": false,
        "ethical_wall_group": "",
        "user_wall_group": "",
        "endpoint": {
            "deployment_type": "frontierAPI",
            "is_us_controlled_entity": true,
            "zero_retention": false,
        },
    }
    not result.allow
    count(result.deny_reasons) > 0
}

# Art. 47 + on-prem → ALLOW
test_art47_allow_on_prem if {
    result := policy with input as {
        "secrecy_class": "Art47BankingSecret",
        "cid_status": "CID",
        "de_identified": false,
        "ethical_wall_group": "",
        "user_wall_group": "",
        "endpoint": {
            "deployment_type": "onPrem",
            "is_us_controlled_entity": false,
            "zero_retention": true,
        },
    }
    result.allow
}

# Art. 47 + Swiss sovereign cloud → ALLOW
test_art47_allow_swiss_sovereign if {
    result := policy with input as {
        "secrecy_class": "Art47BankingSecret",
        "cid_status": "CID",
        "de_identified": false,
        "ethical_wall_group": "",
        "user_wall_group": "",
        "endpoint": {
            "deployment_type": "swissSovereignCloud",
            "is_us_controlled_entity": false,
            "zero_retention": true,
        },
    }
    result.allow
}

# Non-secret, non-CID → ALLOW on any endpoint
test_non_secret_non_cid_allows_all if {
    result := policy with input as {
        "secrecy_class": "none",
        "cid_status": "nonCID",
        "de_identified": false,
        "ethical_wall_group": "",
        "user_wall_group": "",
        "endpoint": {
            "deployment_type": "frontierAPI",
            "is_us_controlled_entity": true,
            "zero_retention": false,
        },
    }
    result.allow
}

# Ethical wall mismatch → deny reason
test_ethical_wall_mismatch if {
    result := policy with input as {
        "secrecy_class": "LawyerPrivilege",
        "cid_status": "CID",
        "de_identified": false,
        "ethical_wall_group": "EW-7",
        "user_wall_group": "EW-3",
        "endpoint": {
            "deployment_type": "onPrem",
            "is_us_controlled_entity": false,
            "zero_retention": true,
        },
    }
    count(result.deny_reasons) > 0
}

# Frontier + de-identified → approval_required duty
test_frontier_deid_requires_approval if {
    result := policy with input as {
        "secrecy_class": "Art47BankingSecret",
        "cid_status": "CID",
        "de_identified": true,
        "ethical_wall_group": "",
        "user_wall_group": "",
        "endpoint": {
            "deployment_type": "frontierAPI",
            "is_us_controlled_entity": true,
            "zero_retention": false,
        },
    }
    "approval_required" in result.duties
}

# CID + frontier → de_identification_required duty
test_cid_frontier_deid_duty if {
    result := policy with input as {
        "secrecy_class": "Art47BankingSecret",
        "cid_status": "CID",
        "de_identified": false,
        "ethical_wall_group": "",
        "user_wall_group": "",
        "endpoint": {
            "deployment_type": "frontierAPI",
            "is_us_controlled_entity": true,
            "zero_retention": false,
        },
    }
    "de_identification_required" in result.duties
}
