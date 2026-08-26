---
name: "eval-require"
description: "Ensure eval suites exist for any change touching classifiers, prompts, routes, policies, or redaction models — blocks shipping without evals."
argument-hint: "File paths or feature number to check (defaults to staged changes)"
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

## Scope

Check that every change to an eval-gated component has a corresponding eval suite that will catch regressions. This enforces Constitution Principle IV: **Eval-First Development**.

## Eval-Gated Components

The following types of changes MUST have eval suites before they ship:

| Change Type | Required Eval | Gate Location |
|-------------|---------------|---------------|
| Policy rules (Rego/Cedar) | Policy regression suite | `evals/suites/policy_regression/` |
| Prompt templates | Generation quality eval | `evals/suites/generation/` |
| Workflow logic | Agent workflow eval | `evals/suites/workflow/` (when created) |
| Redaction models/rules | Redaction precision/recall eval | `evals/suites/redaction/` |
| Classification logic | Classification eval with golden set | `evals/golden-sets/` |
| Routing thresholds | Route-specific benchmark | `evals/suites/routing/` (when created) |
| Retrieval config | Retrieval relevance eval | `evals/suites/retrieval/` |
| Model upgrades | Route-specific quality benchmarks | `evals/benchmarks/` |
| Pack definitions | Golden-set regression for that profession | `evals/golden-sets/` |
| Adversarial defenses | Prompt-injection red-team suite | `evals/suites/adversarial/` |

## Execution

### Step 1: Identify Changes

If arguments specify files, check those. Otherwise, check staged git changes:

```bash
git diff --cached --name-only
```

### Step 2: Classify Each Changed File

For each changed file, determine if it falls into an eval-gated category based on:
- File path (e.g., `services/policy-engine/src/` → policy change)
- File content (e.g., contains Rego rules, prompt templates, classification thresholds)
- Import dependencies (e.g., imports from classifiers, routing, redaction modules)

### Step 3: Check Eval Coverage

For each eval-gated change, verify:

- [ ] An eval suite exists in `evals/suites/` for this component type
- [ ] The suite has a `suite.yaml` with gate thresholds defined
- [ ] A golden set or test case file exists with at least 20 labeled examples
- [ ] The eval suite would actually test the changed code path (not just exist as a stub)
- [ ] If a new category of behavior was added, new test cases cover it

### Step 4: Check CI Gate

- [ ] `.github/workflows/eval-gate.yml` exists and includes this eval suite
- [ ] The gate is configured to block merge on failure (not just warn)

## Output

```
## Eval Coverage Check

### Changes Requiring Evals
| File | Change Type | Required Suite | Status |
|------|-------------|----------------|--------|
| services/leak-guard/src/classifiers/presidio.py | Classification | redaction | COVERED |
| ontology/packs/banking.ttl | Pack rules | policy_regression | MISSING GOLDEN SET |

### Missing Evals (BLOCKERS)
1. [file] — needs [eval type] in [location]

### Verdict: PASS / BLOCKED (list what's missing)
```

If any eval-gated change lacks coverage, report it as a BLOCKER. The change MUST NOT ship until the eval is created.
