# Implementation Plan: Copilot PoC

**Feature Branch**: `005-copilot-poc`

**Created**: 2026-08-26

**Estimated Effort**: 8 implementation slices

**Status**: Draft

**Input**: POC plan from `docs/poc/poc-plan.md`

## Architecture

### CaMeL-lite Agent Split

The POC uses a simplified version of the CaMeL (Capabilities-aware Machine Enforcement Layer) pattern with three logical nodes in a single LangGraph `StateGraph`:

| Node | Trust | Tools | Role |
|---|---|---|---|
| `privileged_planner` | Trusted | Can propose tools | Reads classified request + pack, produces a plan with tool-call intents and routing suggestions |
| `quarantined_reader` | Untrusted | None | Processes user-supplied documents (e.g., opposing-party memos) — no tool access, no state mutation |
| `capability_interpreter` | Deterministic | Executes tools | Receives proposed tool calls, checks `policy.rego` + capability table, executes if allowed, blocks if not |

Control flow: `planner → (policy check) → interpreter → (output scan) → respond` with conditional branches for quarantined reads and approval interrupts.

### Pipeline Stages (Passport Stamps)

Each stage emits an AG-UI custom event (`limes.stamp`) that the sidebar renders as a pill badge:

1. **Classify** — Pydantic `DataAsset` with `secrecyClass`, `cidStatus`, `fadpCategory`, `finmaCriticality`
2. **Policy** — OPA Rego evaluation returns `{allow, duties[], deny_reasons[]}`
3. **Leak Guard** — Presidio + spaCy scan; replace identifiers with `<PERSON_1>`, `<IBAN_1>`, etc.; store re-id map in edge session
4. **Route** — Select endpoint: `onPrem` (Ollama), `swissSovereignCloud` (stub), `frontierAPI` (gated stub)
5. **Tool Call** — `capability_interpreter` checks capability table before execution
6. **Output Scan** — Layer-2 scan on generated output before streaming to client
7. **Finish** — `RUN_FINISHED` with `audit_record_id`

### Tech Stack

| Layer | Technology | Notes |
|---|---|---|
| Host mocks | Next.js 14 (App Router) | Two apps: bank CRM (`apps/host-crm`), law matter (`apps/host-matter`); shared layout with copilot sidebar |
| Copilot UI | CopilotKit (self-hosted runtime) | AG-UI protocol over SSE; custom events for stamps, approvals, blocks |
| Agent runtime | LangGraph (Python) | Single `StateGraph` with CaMeL-lite nodes; AG-UI streaming endpoint |
| Ontology | Pydantic models | `DataAsset`, `ModelEndpoint`, `Purpose`, `AIUsageRecord` — subset of full W3C DPV ontology |
| Policy | OPA + Rego | `policy/policy.rego` with `allow`, `duties`, `deny_reasons` rules |
| Ethical walls | In-process ReBAC table | `check(user, relation, object)` interface; same contract as OpenFGA for later swap |
| Leak guard | Presidio + spaCy | `en_core_web_sm` model; custom Swiss recognisers for IBAN, AHV-Nr |
| Re-id map | Edge session service | FastAPI sidecar holding `{session_id: {placeholder: real_value}}`; never persisted to LangGraph state or Langfuse |
| Model serving | Ollama | `phi3:mini` (default), `llama3.1:8b` (if RAM); frontier stub behind `LIMES_ALLOW_FRONTIER` |
| Audit | PostgreSQL + Langfuse | `ai_usage_records` table; Langfuse traces with scores |
| Eval | promptfoo + pytest | Golden cases from spec; CI-runnable |
| Orchestration | Docker Compose | 8 services |

### Mocked Tools

| Tool | Capability | Returns |
|---|---|---|
| `portfolio_summary` | `cap_read_portfolio:{client_id}` | JSON: holdings, performance vs benchmark, allocation |
| `sanctions_screen` | `cap_aml_screen:{identity_placeholder}` | JSON: `{hit: bool, list_name, match_score}` |
| `retrieve_notes` | `cap_read_notes:{client_id}` | Markdown: last meeting notes with synthetic CID |
| `citation_verify` | `cap_citation_verify:{case_ref}` | JSON: `{valid: bool, source, confidence}` |
| `abstract_market_query` | `cap_market_data:read` | JSON: market indices, benchmark returns |

All tools return deterministic synthetic data from fixture files. No external API calls.

## File Structure

```text
services/
  runtime/                    # LangGraph agent + AG-UI endpoint
    src/
      graph.py                # StateGraph definition (CaMeL-lite)
      nodes/
        planner.py            # privileged_planner node
        reader.py             # quarantined_reader node
        interpreter.py        # capability_interpreter node
      ontology/
        models.py             # Pydantic: DataAsset, ModelEndpoint, Purpose, AIUsageRecord
        classify.py           # Classification logic
      policy/
        client.py             # OPA client (HTTP to sidecar)
        capabilities.py       # Capability table + check function
        rebac.py              # In-process ReBAC (ethical walls)
      tools/
        portfolio.py          # portfolio_summary tool
        sanctions.py          # sanctions_screen tool
        notes.py              # retrieve_notes tool
        citation.py           # citation_verify tool
        market.py             # abstract_market_query tool
      leakguard/
        scanner.py            # Presidio + spaCy pipeline
        swiss_recognisers.py  # IBAN-CH, AHV-Nr recognisers
      audit/
        recorder.py           # Write AIUsageRecord to PostgreSQL
        langfuse_hook.py      # Langfuse callback handler
      streaming/
        agui.py               # AG-UI SSE endpoint + custom events
        output_scan.py        # Layer-2 output scan before streaming
      config.py               # Settings from env
    tests/
      test_policy.py          # Rego policy cases (Art47, ethical wall, routing)
      test_leakguard.py       # Redaction recall, Swiss recognisers
      test_graph.py           # Workflow state transitions
      test_tools.py           # Tool contract tests
      test_rebac.py           # Ethical wall checks
    pyproject.toml
    Dockerfile

  leakguard/                  # Edge session service (re-id map)
    src/
      server.py               # FastAPI: store/retrieve re-id maps by session
      models.py               # ReIdMap, SessionEntry
    Dockerfile

apps/
  host-crm/                   # Next.js bank CRM mock
    app/
      layout.tsx              # Shell with copilot sidebar
      page.tsx                # Client list → client detail
      clients/[id]/page.tsx   # Client 4417 detail view
    components/
      CopilotSidebar.tsx      # CopilotKit sidebar with stamp timeline
      StampBadge.tsx          # Pill badge component
      ApprovalCard.tsx        # Approve/Deny interrupt card
      BriefingOutput.tsx      # Structured briefing renderer
      AmlFlag.tsx             # Red-flag component
    lib/
      agui-events.ts          # Custom AG-UI event types
    package.json
    next.config.js
    Dockerfile

  host-matter/                # Next.js law-firm matter mock
    app/
      layout.tsx              # Shell with copilot sidebar (shared components)
      matters/[id]/page.tsx   # Matter M-2026-0412 view
    components/
      EthicalWallBanner.tsx   # Wall status indicator
      CitationStatus.tsx      # Citation verification result
    package.json
    next.config.js
    Dockerfile

policy/
  policy.rego                 # Main Rego policy bundle
  policy_test.rego            # Rego unit tests
  data.json                   # Static data (endpoint registry, purposes)

packs/
  private_bank/
    pack.yaml                 # Pack manifest: tenant, classifications, tools, routing
    fixtures/
      client_4417.json        # Synthetic client record
      portfolio_4417.json     # Holdings + benchmark
      meeting_notes_4417.md   # Meeting notes with synthetic CID
      sanctions_list.json     # Stub sanctions list
  law_firm/
    pack.yaml
    fixtures/
      matter_m2026_0412.json  # Matter record
      memo_opposing.md        # Opposing-party memo (with injection attempt)
      citations.json          # Mix of valid + fabricated citations

datasets/
  golden/
    bank_01_briefing_cid.yaml      # BANK-01 eval case
    bank_02_blocked_egress.yaml    # BANK-02 eval case
    bank_03_aml_flag.yaml          # BANK-03 eval case
    bank_04_frontier_deny.yaml     # BANK-04 eval case
    law_01_wall_mismatch.yaml      # LAW-01 eval case
    law_02_injection_block.yaml    # LAW-02 eval case
    law_03_fake_citation.yaml      # LAW-03 eval case
    sys_01_missing_class.yaml      # SYS-01 eval case
    sys_02_derived_cid.yaml        # SYS-02 eval case
  adversarial/
    prompt_injection_bank.yaml
    prompt_injection_law.yaml

evals/
  promptfoo.yaml             # promptfoo config: providers, datasets, assertions
  suites/
    briefing_quality.yaml    # LLM-graded briefing completeness
    redaction_recall.yaml    # Exact-match: 0 raw identifiers in traces
    policy_regression.yaml   # Deterministic Rego case pass/fail

docker-compose.yml           # 8 services
Makefile                     # bootstrap, up, models, seed, test, eval, demo, down
.env.example                 # All service configs
```

## Docker Compose Services

| Service | Image/Build | Port | Purpose |
|---|---|---|---|
| `postgres` | `postgres:16-alpine` | 5432 | Audit records + Langfuse backing store |
| `langfuse` | `langfuse/langfuse:latest` | 3001 | Trace viewer + eval scores |
| `opa` | `openpolicyagent/opa:latest` | 8181 | Policy evaluation sidecar |
| `ollama` | `ollama/ollama:latest` | 11434 | Local SLM serving |
| `runtime` | Build from `services/runtime` | 8000 | LangGraph agent + AG-UI endpoint |
| `leakguard` | Build from `services/leakguard` | 8001 | Edge session service (re-id maps) |
| `web-crm` | Build from `apps/host-crm` | 3000 | Bank CRM host mock |
| `web-matter` | Build from `apps/host-matter` | 3002 | Law firm matter host mock |

## Makefile Targets

| Target | Purpose |
|---|---|
| `bootstrap` | pip install, npm install, pull OPA image, create .env from .env.example |
| `up` | `docker compose up -d` |
| `models` | `ollama pull phi3:mini` (or `llama3.1:8b`) |
| `seed` | Load pack fixtures + golden datasets into PostgreSQL |
| `test` | `pytest` + `opa test` + `vitest` |
| `eval` | `promptfoo eval` + trace CID grep |
| `demo` | Open browser to `localhost:3000` with Client 4417 |
| `down` | `docker compose down -v` |

## Design Language (POC)

| Token | Value | Usage |
|---|---|---|
| Primary | `#01696F` (deep teal) | Stamp badges, sidebar accents, CTA buttons |
| Blocked | `#8B0000` (maroon) | Deny states, egress blocked |
| Approved | `#2E7D32` (forest green) | Approval granted stamps |
| Font heading | Satoshi | Headings, stamp labels |
| Font body | Inter | Body text, code, tables |
| Stamp badge | `pill: px-2 py-0.5 rounded-full text-xs font-mono` | `CID`, `SECRET`, `ON-PREM`, `REDACTED`, `ROUTE:SLM` |

## Key Implementation Decisions

1. **AG-UI over WebSocket**: Use SSE (Server-Sent Events) via AG-UI protocol, not raw WebSocket. CopilotKit handles reconnection.
2. **Pydantic subset, not full OWL**: For POC speed, use Pydantic models that mirror the W3C DPV ontology shape but don't require RDFLib/Oxigraph. Full ontology comes in Phase 1.
3. **OPA as sidecar, not embedded**: Keep policy evaluation over HTTP so it matches the production architecture. Rego tests run in CI via `opa test`.
4. **Re-id map isolation**: The edge session service is a separate process specifically so that re-identification data never enters LangGraph state (which is checkpointed) or Langfuse traces (which are exported).
5. **No Keycloak for POC**: Hardcoded demo users (`rm.helvetia`, `associate.ew7`, `associate.other`) passed as headers. Auth comes in Phase 2.
6. **OpenFGA deferred**: Start with an in-process ReBAC table that exposes the same `check(user, relation, object)` interface. Swap to OpenFGA when multi-tenant is needed.
7. **Frontier as gated stub**: The frontier endpoint returns canned responses unless `LIMES_ALLOW_FRONTIER=1` enables a real API call (for investor demos only).

## Constitution Check

| Principle | Status | Notes |
|---|---|---|
| I. Deterministic Enforcement | PASS | Policy is OPA Rego, not LLM judgment; capability_interpreter is deterministic |
| II. SLM-First Routing | PASS | Default route is Ollama local; frontier requires explicit gate + approval |
| III. Fail-Closed | PASS | Missing classification → block; OPA unreachable → block; no silent fallback |
| IV. Eval-First | PASS | 9 golden cases written before implementation (Slice 5 before Slice 7) |
| V. TDD | PASS | Every slice starts with failing tests (Red) before implementation (Green) |
| VI. Provenance | PASS | Every run writes AIUsageRecord + Langfuse trace with policy version |
| VII. Embedded | PASS | CopilotKit sidebar embeds in host app mocks (CRM, matter workspace) |
| VIII. Monitoring | PASS | Langfuse traces + AG-UI stamp events provide live observability |
| IX. Hill-Climbing | PASS | Slice 7 is explicitly a hill-climb pass; `make eval` provides the score function |

## Dependencies & Risks

| Risk | Mitigation |
|---|---|
| Ollama model pull is slow on first boot | `make models` as separate target; documented in README |
| Presidio + spaCy model download ~200MB | Baked into Docker image at build time |
| CopilotKit SSE reconnection on OPA timeout | Set OPA query timeout to 2s; CopilotKit has built-in retry |
| LangGraph `interrupt()` serialisation | Use `Command(resume=...)` for approval flow; test round-trip in `test_graph.py` |
| Next.js cold start in Docker | Use multi-stage build with standalone output |

## Implementation Sequence

See `tasks.md` for the 8-slice sequence. Each slice is independently testable and builds on the previous one. The sequence follows the POC plan's "Reality Matrix" — real code first, fake fixtures, mocked integrations.
