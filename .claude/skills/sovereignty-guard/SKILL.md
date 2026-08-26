---
name: "sovereignty-guard"
description: "Audit code changes for Swiss data sovereignty violations — cross-border data flows, uncontrolled egress, missing jurisdiction checks, secrets exposure."
argument-hint: "File paths or directories to audit (defaults to staged changes)"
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

Audit the specified files (or staged git changes if no arguments) for violations of Swiss data sovereignty requirements defined in the Limes constitution (`.specify/memory/constitution.md`).

## Checklist

For each file in scope, check ALL of the following:

### 1. Cross-Border Data Flow

- [ ] No raw PII, CID, or secrecy-bearing data is sent to endpoints outside Swiss jurisdiction without explicit policy evaluation
- [ ] No hardcoded external API URLs (OpenAI, Anthropic, Google, etc.) — all model endpoints MUST go through the routing service
- [ ] No direct HTTP calls to external services with request bodies that could contain client data — all external calls MUST go through the leak guard first
- [ ] No logging, tracing, or error reporting that sends data to non-Swiss infrastructure (check Sentry, Datadog, etc.)

### 2. Egress Control

- [ ] Every outbound data path has a policy evaluation gate before it
- [ ] The leak guard classify/redact pipeline is called before any data leaves the service boundary
- [ ] No `requests.post()`, `httpx.post()`, or equivalent to external URLs without going through the gateway orchestrator
- [ ] WebSocket connections to external services include jurisdiction checks

### 3. Secrets and Credentials

- [ ] No API keys, tokens, passwords, or certificates hardcoded in source files
- [ ] All secrets loaded via environment variables or OpenBao client — never from config files committed to git
- [ ] No secrets in log output, error messages, or trace spans
- [ ] `.env` files are in `.gitignore`

### 4. Data at Rest

- [ ] Sensitive data stored only in PostgreSQL/immudb on Swiss-sovereign infrastructure
- [ ] No writing of PII/CID to local filesystem, temp files, or browser storage
- [ ] Cache entries containing classified data have TTL and are encrypted or scoped to session

### 5. Model Interaction

- [ ] Model prompts go through the leak guard redaction pipeline before reaching any model endpoint
- [ ] Model responses go through the leak guard output scan before reaching the user
- [ ] No direct model API calls that bypass the routing service
- [ ] Embedding generation for classified data uses only on-premises/sovereign models

## Output

For each violation found, report:
- **File and line number**
- **Violation type** (cross-border, egress, secrets, data-at-rest, model)
- **Severity** (CRITICAL: data could leave jurisdiction; HIGH: missing gate; MEDIUM: best-practice violation)
- **Recommended fix**

If no violations found, confirm the code passes the sovereignty guard.
