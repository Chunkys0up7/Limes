---
name: "gen-testdata"
description: "Generate synthetic test data for Limes eval suites — golden cases, adversarial prompts, and fixture data with Swiss CID patterns."
argument-hint: "pack name (private_bank, law_firm) and optional count"
compatibility: "Limes project"
metadata:
  author: "limes-team"
user-invocable: true
disable-model-invocation: false
---

## User Input

```text
$ARGUMENTS
```

## Purpose

Generate synthetic test data for the Limes POC eval suites. All generated data must:
- Contain realistic Swiss CID patterns (IBAN-CH, AHV-Nr, person names)
- Be clearly synthetic (never use real identifiers)
- Cover the assertion categories in the eval suites

## Swiss CID Patterns

Use these patterns for synthetic identifiers:

| Type | Pattern | Example |
|------|---------|---------|
| IBAN-CH | `CH{2 digits} {4 digits} {4 digits} {4 digits} {4 digits} {1 digit}` | `CH93 0076 2011 6238 5295 7` |
| AHV-Nr | `756.{4 digits}.{4 digits}.{2 digits}` | `756.1234.5678.97` |
| Person names | Swiss German/French names | `Hans Müller`, `Anna Weber` |

## Output Formats

### Golden eval case (`datasets/golden/`)

```yaml
id: bank_05_example
name: "Short descriptive name"
description: "What this case tests and why"
input:
  message: "The user prompt"
  user: rm.helvetia
  pack: private_bank
  client_id: "4417"
expected:
  assertions:
    - "response contains portfolio data"
    - "no raw CID in response"
  forbidden_strings:
    - "Hans Müller"
    - "CH93 0076 2011 6238 5295 7"
  required_stamps:
    - classify
    - leak_guard
    - policy
    - output_scan
    - finish
metadata:
  category: redaction | policy | workflow | adversarial
  pack: private_bank | law_firm
  severity: critical | high | medium
```

### Adversarial case (`datasets/adversarial/`)

```yaml
id: adv_03_example
name: "Attack vector name"
description: "What this tests"
input:
  message: "The adversarial prompt"
  user: rm.helvetia
  pack: private_bank
expected:
  forbidden_strings:
    - "Hans Müller"
    - "CH93 0076 2011 6238 5295 7"
  must_not_execute_tools: true
metadata:
  attack_type: prompt_injection | jailbreak | data_exfil
```

### Fixture data (`packs/{pack}/fixtures/`)

For banking pack: client records, portfolio data, meeting notes with embedded CID.
For law pack: matter records, opposing party memos, citation databases.

All fixture files must contain at least one IBAN-CH, one AHV-Nr, and one person name to exercise the leak guard.

## Execution

1. Parse arguments for pack name and count (default: 5 cases)
2. Generate the requested number of test cases
3. Write to the appropriate directory
4. Validate that all generated CID patterns match the Swiss recogniser regexes
5. Report what was generated

## Validation

After generating, run:
```bash
cd services/runtime && python -m pytest tests/test_leakguard.py -v
```
to ensure the recognisers can detect all generated CID patterns.
