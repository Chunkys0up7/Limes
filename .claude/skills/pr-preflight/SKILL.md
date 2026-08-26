---
name: "pr-preflight"
description: "Pre-commit checklist — verify code against constitution, spec compliance, sovereignty, testing, and eval requirements before committing."
argument-hint: "Optional: feature number or 'all' (defaults to staged changes)"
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

Run a comprehensive pre-commit check that combines all Limes quality gates into a single pass/fail report. This is the final gate before committing code.

## Execution

### Step 1: Gather Context

1. Read staged changes: `git diff --cached --name-only` and `git diff --cached`
2. Identify which feature spec(s) the changes belong to (by file path mapping to `specs/`)
3. Load the constitution from `.specify/memory/constitution.md`

### Step 2: Run All Checks

Execute each check category and collect results:

#### A. Constitution Compliance

For each constitution principle, verify the staged changes don't violate it:

- [ ] **Deterministic enforcement**: No model output directly controlling boundary decisions
- [ ] **Fail-closed**: Every error path denies rather than passes through
- [ ] **Eval-first**: Changes to eval-gated components have corresponding eval suites
- [ ] **TDD**: Deterministic system changes have tests that were written first (check test file timestamps vs implementation if possible, otherwise check tests exist)
- [ ] **Provenance**: Consequential actions produce audit records
- [ ] **SLM-first**: No hardcoded frontier model endpoints bypassing the routing service
- [ ] **Embedded**: Copilot surface treated as untrusted client
- [ ] **Monitoring**: New endpoints/services have OpenTelemetry instrumentation
- [ ] **Hill-climbing**: New eval cases added when fixing production issues

#### B. Sovereignty

- [ ] No raw PII/CID sent to non-Swiss endpoints
- [ ] No hardcoded external API URLs
- [ ] No secrets in code or config files
- [ ] All data-at-rest on Swiss-sovereign infrastructure
- [ ] Model calls go through the routing service

#### C. Spec Alignment

- [ ] Changes map to a defined task in `tasks.md`
- [ ] Implementation matches the spec's functional requirements
- [ ] File paths match the plan's project structure
- [ ] No unplanned features or scope creep

#### D. Testing

- [ ] Deterministic code has unit tests
- [ ] API endpoints have contract tests
- [ ] Tests pass: `pytest` in the relevant service directory
- [ ] If eval-gated: eval suite exists and passes

#### E. Code Quality

- [ ] No `TODO` or `FIXME` without a linked task ID
- [ ] No commented-out code blocks
- [ ] Pydantic models used for all API request/response schemas
- [ ] Structured logging (no bare `print()` statements)
- [ ] No broad exception handlers (`except Exception: pass`)

#### F. Commit Message

Verify the planned commit message follows the convention:
```
<type>(<scope>): <description>

Refs: T<task-id>
```

### Step 3: Generate Report

```
## PR Preflight Report

### Summary
- Constitution: X/9 principles checked ✓
- Sovereignty: X/5 checks passed ✓
- Spec alignment: X/4 checks passed ✓
- Testing: X/4 checks passed ✓
- Code quality: X/5 checks passed ✓

### Blockers (must fix before commit)
1. [CRITICAL] ...
2. [HIGH] ...

### Warnings (should fix, won't block)
1. [MEDIUM] ...

### Suggested Commit Message
feat(policy): implement OPA policy compiler

Refs: T012 [US1]

### Verdict: READY TO COMMIT / BLOCKED (X issues)
```

## Severity Levels

- **CRITICAL**: Data sovereignty violation, secrets exposure, boundary without enforcement — MUST fix
- **HIGH**: Missing eval for gated change, no tests for deterministic code, spec deviation — MUST fix
- **MEDIUM**: Missing OpenTelemetry span, missing structured logging, style issue — SHOULD fix
- **LOW**: Convention deviation, missing task reference — note for awareness
