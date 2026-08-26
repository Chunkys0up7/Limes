"""Swiss-specific PII recognisers — IBAN-CH and AHV-Nr regex patterns."""

import re

IBAN_CH_PATTERN = re.compile(
    r"CH\d{2}\s?\d{4}\s?\d{4}\s?\d{4}\s?\d{4}\s?\d{1}"
)

AHV_NR_PATTERN = re.compile(
    r"756\.\d{4}\.\d{4}\.\d{2}"
)

CAPITALIZED_SEQUENCE = re.compile(
    r"\b(?:[A-ZÄÖÜ][a-zäöüéèê]+\s+){1,3}[A-ZÄÖÜ][a-zäöüéèê]+\b"
)

ACCOUNT_PATTERN = re.compile(
    r"\b\d{3,5}[-\s]?\d{3,7}[-\s]?\d{1,4}\b"
)
