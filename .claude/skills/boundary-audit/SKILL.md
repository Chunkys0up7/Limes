---
name: "boundary-audit"
description: "Verify that every sensitive boundary in the code uses deterministic enforcement — no probabilistic model output controls allow/deny decisions."
argument-hint: "File paths or service name to audit (defaults to all services)"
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

Audit the specified code (or all `services/` if no arguments) for violations of Constitution Principle I: **Deterministic Enforcement at Every Boundary**. AI handles semantic ambiguity; boundary decisions MUST be deterministic.

## What Is a Boundary

A boundary is any point where data or control crosses between trust domains:

- **Egress boundaries**: data leaving the service to a model, external API, tool, or connector
- **Ingress boundaries**: data arriving from the copilot surface, a host system, or an external source
- **Tool boundaries**: invoking an external tool, MCP server, or system command
- **Model boundaries**: sending a prompt to any model endpoint
- **Storage boundaries**: writing classified data to any store (database, cache, log, file)
- **Logging boundaries**: including data in log entries, traces, or error reports
- **Retrieval boundaries**: fetching documents that may contain classified content

## Audit Checklist

For each boundary found in the code:

### 1. Decision Mechanism

- [ ] The allow/deny decision is made by OPA/Cedar policy evaluation or OpenFGA relationship check — NOT by an LLM, classifier confidence score, or any probabilistic output
- [ ] If a classifier provides input to the decision, the classifier output feeds into a deterministic policy rule — the classifier itself does not make the boundary call
- [ ] No `if confidence > threshold: allow` patterns where the threshold directly gates data release — confidence thresholds MUST feed into policy evaluation, which makes the deterministic decision

### 2. Capability Enforcement

- [ ] Tool invocations are gated by capability tokens checked deterministically
- [ ] No tool can be invoked without an explicit capability grant from the policy engine
- [ ] Capability checks happen at the runtime level, not in the tool itself (defense in depth is fine, but the runtime MUST enforce)

### 3. Fail-Closed Verification

- [ ] Every boundary has an explicit deny path when:
  - Policy evaluation returns deny or error
  - Policy evaluation times out
  - Classification is unavailable or below confidence
  - Required approval is missing
- [ ] The deny path returns a structured error with: reason code, policy rule reference, trace ID
- [ ] No catch-all exception handlers that silently pass through on failure
- [ ] No default-allow patterns (the default MUST be deny)

### 4. Audit Trail

- [ ] Every boundary decision (allow AND deny) produces an audit record
- [ ] The audit record includes: policy version, classification applied, decision outcome, endpoint, timestamp
- [ ] Deny decisions are logged at WARNING or higher — not silently swallowed

## Anti-Patterns to Flag

- `if model_response.should_allow:` — model output controlling a boundary
- `if score > 0.8: send_to_api(data)` — confidence directly gating egress
- `try: ... except: pass` at a boundary — swallowing enforcement failures
- `allow=True` as default parameter — default-allow pattern
- Direct HTTP calls to external endpoints without policy check in the call chain
- Tool registration without capability requirement

## Output

For each boundary found:

```
## Boundary: [location]
- **Type**: egress / ingress / tool / model / storage / logging / retrieval
- **File**: path:line
- **Decision mechanism**: OPA policy / OpenFGA check / VIOLATION: direct model output
- **Fail-closed**: YES / NO (describe gap)
- **Audit record**: YES / NO
- **Status**: PASS / FAIL
```

Summary: X boundaries found, Y pass, Z violations.
