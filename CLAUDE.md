# Limes — Claude Code Project Instructions

## What This Is

Limes is a Swiss data-sovereignty control plane for AI and agentic workflows in secrecy-bound professions (banking, legal, fiduciary, medical) and SMEs. It classifies data, enforces policy, routes work to permitted models, and produces regulator-grade evidence.

**Tagline**: "Same borders, different travellers."

## Architecture — Seven Layers

| Layer | Service Directory | Purpose |
|-------|-------------------|---------|
| 0 | `infra/` | Swiss-sovereign compute (K8s, vLLM, PostgreSQL, Keycloak, OpenBao) |
| 1 | `services/policy-engine/` | Ontology (W3C DPV/ODRL), OPA/Cedar policy, OpenFGA ethical walls |
| 2 | `services/leak-guard/` | PII/CID classification, redaction, output scanning (Presidio, GLiNER, spaCy) |
| 3 | `services/routing/` | SLM-first model routing, quality-gated escalation |
| 4 | `services/agent-runtime/` | LangGraph orchestration, capability-based tool enforcement |
| 5 | `services/audit/` | PROV-O lineage, Langfuse tracing, immudb tamper-evident storage |
| 6 | `services/credentials/` | Verifiable credentials, ZK proofs on swiyu/bLink rails |
| 7 | `apps/copilot/` | AG-UI / CopilotKit embedded sidebar (untrusted client) |

## Non-Negotiable Engineering Rules

These come from the project constitution at `.specify/memory/constitution.md`. Every builder must follow them:

### 1. Deterministic Enforcement at Every Boundary
AI handles classification and generation. Boundary decisions (allow/deny, redact/pass, route/block) MUST be deterministic via OPA/Cedar policies and OpenFGA checks. No probabilistic model output may directly control an egress, tool invocation, or data-release decision.

### 2. Fail-Closed
If classification confidence is below threshold, policy evaluation fails, or approval is missing — DENY. No silent fallback, no best-effort pass-through. Return an explicit block with a reason code traceable to the policy rule.

### 3. Eval-First
Nothing ships without passing eval gates. Every workflow, route, classifier, prompt, and output path must have offline eval suites and release gates BEFORE production. Check `evals/suites/` for existing suites.

### 4. Test-Driven for Deterministic Systems
All deterministic code (policy compilation, boundary decisions, workflow states, connectors, audit exports, capability tokens) must be developed under TDD. Write the test first, watch it fail, then implement.

### 5. Provenance by Default
Every consequential AI action must produce an immutable audit record with: policy version, data classifications, endpoint jurisdiction, route decision, approval chain, output disposition.

### 6. SLM-First Routing
Route to the smallest permissible model that clears the quality bar. Frontier APIs only for de-identified/abstracted payloads where policy explicitly allows.

## Spec-Driven Development

This project uses [GitHub Spec Kit](https://github.com/github/spec-kit). The workflow:

```
/speckit-constitution → /speckit-specify → /speckit-plan → /speckit-tasks → /speckit-implement → /speckit-converge
```

Execution specs live in `specs/`:
- `specs/001-ontology-policy-core/` — Layer 1
- `specs/002-leak-guard-gateway/` — Layer 2
- `specs/003-audit-trace-spine/` — Layer 5
- `specs/004-eval-harness/` — Cross-cutting
- `specs/005-copilot-poc/` — Layer 7 demo

Each feature has `spec.md` (requirements + user stories), `plan.md` (technical design), and `tasks.md` (implementation checklist).

**Before implementing anything**, read the relevant spec, plan, and tasks. Every PR must reference the task ID it addresses (e.g., `T018 [US1]`).

## Tech Stack

**Backend**: Python 3.11+, FastAPI, Pydantic v2, pytest, pytest-asyncio
**Frontend** (copilot only): TypeScript 5.5+, React 18+, CopilotKit, Vite, Tailwind
**Ontology**: RDFLib, Oxigraph, OWL-RL, W3C DPV/ODRL/PROV-O
**Policy**: OPA/Cedar (deterministic), OpenFGA (relationship-based)
**Classification**: Presidio, GLiNER, spaCy, LLM Guard, NeMo Guardrails
**Models**: Apertus 8B/70B, Phi-4, Mistral Small, Gemma 3 (via vLLM/LiteLLM)
**Tracing**: Langfuse, OpenTelemetry
**Storage**: PostgreSQL + pgvector, immudb, ClickHouse (eval analytics)
**Infra**: Kubernetes, Docker, Kata Containers

## File Conventions

- Each service is a standalone Python package in `services/<name>/` with its own `pyproject.toml`
- Source code in `src/`, tests in `tests/` (unit/, integration/, contract/, eval/)
- Pydantic models in `src/models/`
- FastAPI routes in `src/api/`
- Configuration via environment variables loaded in `src/config.py`
- Eval suites in `evals/suites/<name>/` with `suite.yaml` config
- Golden sets in `evals/golden-sets/` as versioned JSONL (`*-v{N}.jsonl`)
- Ontology schemas in `ontology/schemas/` (TTL/JSON-LD)
- Profession-specific obligation packs in `ontology/packs/`

## Testing Requirements

| System Type | Required Testing |
|-------------|-----------------|
| Policy logic, boundary decisions | TDD (write test first, watch fail, implement) |
| API endpoints | Contract tests (request/response schema) |
| Service integrations | Integration tests with test instances |
| Classifiers, prompts, routes | Eval suites with golden sets and gate thresholds |
| Redaction | Precision/recall evals against labeled data |
| Adversarial | Prompt-injection red-team suites |

Run tests: `pytest` in each service directory. Run evals: `limes-eval run --suite <name>`.

## Security Rules

- Never log, print, or expose raw PII/CID in any output, error message, or trace
- All secrets via OpenBao or environment variables — never hardcoded
- Container isolation (Kata) for untrusted model execution
- The copilot surface is UNTRUSTED — validate everything server-side
- Swiss data sovereignty is the default — protected data stays on Swiss-sovereign infrastructure
- Personal data never goes on-chain

## Custom Skills

The following project-specific skills are available:

| Skill | Purpose |
|-------|---------|
| `/sovereignty-guard` | Audit code for data sovereignty violations |
| `/tdd-enforce` | Enforce TDD workflow for deterministic systems |
| `/spec-check` | Verify implementation aligns with its spec before committing |
| `/boundary-audit` | Verify deterministic enforcement at all sensitive boundaries |
| `/eval-require` | Ensure eval suites exist for any change that touches classifiers, prompts, or routes |
| `/pr-preflight` | Pre-commit checklist against constitution and specs |

## Commit Convention

```
<type>(<scope>): <description>

Refs: T<task-id>
```

Types: `feat`, `fix`, `test`, `eval`, `docs`, `refactor`, `infra`
Scopes: `policy`, `leak-guard`, `audit`, `eval`, `copilot`, `ontology`, `routing`, `infra`

Example: `feat(policy): implement OPA policy compiler — Refs: T012 [US1]`
