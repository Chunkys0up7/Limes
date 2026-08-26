# Tasks: Copilot PoC

**Feature Branch**: `005-copilot-poc`

**Created**: 2026-08-26

**Status**: Draft

**Input**: POC plan from `docs/poc/poc-plan.md`, spec and plan from `specs/005-copilot-poc/`

Implementation follows the POC plan's 8-slice sequence. Each slice is independently testable. Tests are written BEFORE implementation (TDD — constitution principle V).

---

## Slice 0 — Repo Scaffold + Pipes

**Goal**: `docker compose up` starts all 8 services; `make test` runs (0 tests, but green); AG-UI SSE streams a heartbeat.

### Tasks

- [ ] **T001** — Create `docker-compose.yml` with 8 services: postgres, langfuse, opa, ollama, runtime, leakguard, web-crm, web-matter
  - Phase: Infrastructure
  - Depends: none
  - Acceptance: `docker compose up -d` starts all services; `docker compose ps` shows all healthy

- [ ] **T002** — Create `Makefile` with targets: bootstrap, up, models, seed, test, eval, demo, down
  - Phase: Infrastructure
  - Depends: T001
  - Acceptance: Each target executes without error (test/eval produce "0 tests" initially)

- [ ] **T003** — Create `.env.example` with all service connection strings and feature flags
  - Phase: Infrastructure
  - Depends: none
  - Acceptance: Copy to `.env`, `docker compose up` connects all services

- [ ] **T004** — Scaffold `services/runtime/` with `pyproject.toml`, empty `src/` package, `Dockerfile`
  - Phase: Infrastructure
  - Depends: none
  - Acceptance: `docker compose build runtime` succeeds

- [ ] **T005** — Scaffold `services/leakguard/` with FastAPI server stub, `Dockerfile`
  - Phase: Infrastructure
  - Depends: none
  - Acceptance: `docker compose build leakguard` succeeds; health endpoint returns 200

- [ ] **T006** — Scaffold `apps/host-crm/` with Next.js 14 App Router, `Dockerfile`
  - Phase: Infrastructure
  - Depends: none
  - Acceptance: `localhost:3000` shows placeholder page

- [ ] **T007** — Scaffold `apps/host-matter/` with Next.js 14 App Router, `Dockerfile`
  - Phase: Infrastructure
  - Depends: none
  - Acceptance: `localhost:3002` shows placeholder page

- [ ] **T008** — Implement AG-UI SSE heartbeat endpoint at `runtime:8000/api/copilot`
  - Phase: Infrastructure
  - Depends: T004
  - Acceptance: `curl -N localhost:8000/api/copilot` receives SSE heartbeat events

- [ ] **T009** — Wire CopilotKit in `host-crm` layout to connect to runtime SSE endpoint
  - Phase: Integration
  - Depends: T006, T008
  - Acceptance: CopilotKit sidebar renders and shows "Connected" state

**Slice 0 exit criteria**: `make bootstrap && make up` brings up all services. SSE heartbeat streams.

---

## Slice 1 — Ontology + Policy + Tests

**Goal**: Pydantic `DataAsset` classifies inputs; OPA Rego evaluates allow/deny with duties; failing-then-passing tests encode Art. 47 egress deny.

### Tasks

- [ ] **T010** — Write failing test: Art. 47 banking secret → deny egress to US-controlled endpoint
  - Phase: TDD Red
  - Depends: T004
  - Acceptance: `pytest test_policy.py::test_art47_deny_egress` FAILS (no implementation)

- [ ] **T011** — Write failing test: ethical wall deny for `associate.other` on matter `M-2026-0412`
  - Phase: TDD Red
  - Depends: T004
  - Acceptance: `pytest test_rebac.py::test_wall_deny` FAILS

- [ ] **T012** — Implement Pydantic models: `DataAsset`, `ModelEndpoint`, `Purpose`, `AIUsageRecord`
  - Phase: TDD Green
  - Depends: none
  - Acceptance: Models validate and serialise; round-trip test passes

- [ ] **T013** — Implement `classify.py` — assign `secrecyClass`, `cidStatus`, `fadpCategory` from pack context
  - Phase: TDD Green
  - Depends: T012
  - Acceptance: Classify synthetic client notes → returns `Art47BankingSecret, CID, critical`

- [ ] **T014** — Write `policy/policy.rego` — rules for `allow`, `duties[]`, `deny_reasons[]`
  - Phase: TDD Green
  - Depends: none
  - Acceptance: `opa test policy/` passes; Art. 47 deny case goes green (T010)

- [ ] **T015** — Write `policy/policy_test.rego` — Rego unit tests for all policy cases
  - Phase: TDD Green
  - Depends: T014
  - Acceptance: `opa test policy/ -v` shows all cases passing

- [ ] **T016** — Implement OPA client (`policy/client.py`) — HTTP call to OPA sidecar
  - Phase: TDD Green
  - Depends: T014
  - Acceptance: Integration test hits OPA container and returns structured `{allow, duties, deny_reasons}`

- [ ] **T017** — Implement in-process ReBAC table (`policy/rebac.py`) with `check(user, relation, object)` interface
  - Phase: TDD Green
  - Depends: T011
  - Acceptance: Ethical wall deny test (T011) goes green

- [ ] **T018** — Implement capability table (`policy/capabilities.py`) — maps tool names to required capabilities
  - Phase: TDD Green
  - Depends: T012
  - Acceptance: `check_capability("portfolio_summary", "cap_read_portfolio:4417", user)` returns allow/deny

- [ ] **T019** — Create pack manifests: `packs/private_bank/pack.yaml`, `packs/law_firm/pack.yaml`
  - Phase: Data
  - Depends: T012
  - Acceptance: Pack loads and provides classification context, tool list, routing preferences

**Slice 1 exit criteria**: `opa test policy/` green. `pytest tests/test_policy.py tests/test_rebac.py` green. Tests encoded Art. 47 egress deny and ethical wall deny as failing-then-passing.

---

## Slice 2 — Leak Guard

**Goal**: Presidio + spaCy scan replaces identifiers; re-id map stored in edge session service; zero raw CID in output.

### Tasks

- [ ] **T020** — Write failing test: input with IBAN/AHV/name → output contains 0 raw identifiers
  - Phase: TDD Red
  - Depends: T004
  - Acceptance: `pytest test_leakguard.py::test_redaction_recall` FAILS

- [ ] **T021** — Write failing test: re-id map stored in edge session, NOT in LangGraph state
  - Phase: TDD Red
  - Depends: T005
  - Acceptance: `pytest test_leakguard.py::test_reid_isolation` FAILS

- [ ] **T022** — Implement Presidio + spaCy scanner (`leakguard/scanner.py`)
  - Phase: TDD Green
  - Depends: T020
  - Acceptance: Scanner replaces `PERSON`, `IBAN`, `ACCOUNT`, `AHV` with indexed placeholders

- [ ] **T023** — Implement Swiss-specific recognisers (`leakguard/swiss_recognisers.py`) — IBAN-CH, AHV-Nr patterns
  - Phase: TDD Green
  - Depends: T022
  - Acceptance: Swiss IBAN `CH93 0076 2011 6238 5295 7` and AHV `756.1234.5678.97` detected

- [ ] **T024** — Implement edge session service (`services/leakguard/src/server.py`) — store/retrieve re-id maps
  - Phase: TDD Green
  - Depends: T021
  - Acceptance: POST re-id map by session_id, GET retrieves it; T021 goes green

- [ ] **T025** — Implement output scan (`streaming/output_scan.py`) — scan generated text before streaming
  - Phase: TDD Green
  - Depends: T022
  - Acceptance: Model output containing leaked identifiers gets caught and replaced

- [ ] **T026** — Create synthetic fixtures with CID: `client_4417.json`, `meeting_notes_4417.md`, `portfolio_4417.json`
  - Phase: Data
  - Depends: none
  - Acceptance: Fixtures contain realistic but clearly synthetic Swiss banking data

**Slice 2 exit criteria**: `pytest tests/test_leakguard.py` green. Redaction recall test passes. Re-id map isolation test passes.

---

## Slice 3 — LangGraph Agent

**Goal**: CaMeL-lite graph runs end-to-end: planner → policy → interpreter → output scan → respond. Approval interrupt works via `interrupt()`.

### Tasks

- [ ] **T027** — Write failing test: full graph run with CID input → no raw CID in final output
  - Phase: TDD Red
  - Depends: T012, T022
  - Acceptance: `pytest test_graph.py::test_e2e_cid_redaction` FAILS

- [ ] **T028** — Write failing test: approval interrupt pauses graph, resume continues
  - Phase: TDD Red
  - Depends: T004
  - Acceptance: `pytest test_graph.py::test_approval_interrupt` FAILS

- [ ] **T029** — Implement `privileged_planner` node — reads classified request + pack, proposes tool calls
  - Phase: TDD Green
  - Depends: T013, T019
  - Acceptance: Planner receives classified input and returns structured tool-call intents

- [ ] **T030** — Implement `quarantined_reader` node — processes untrusted documents with no tool access
  - Phase: TDD Green
  - Depends: none
  - Acceptance: Reader processes memo, returns summary; tool call attempts are dropped

- [ ] **T031** — Implement `capability_interpreter` node — checks policy + capability, executes or blocks
  - Phase: TDD Green
  - Depends: T016, T018
  - Acceptance: Allowed tools execute; denied tools return structured block with reason

- [ ] **T032** — Implement `StateGraph` definition (`graph.py`) — wire nodes with conditional edges
  - Phase: TDD Green
  - Depends: T029, T030, T031
  - Acceptance: Graph compiles and runs through happy path; T027 goes green

- [ ] **T033** — Implement approval interrupt using LangGraph `interrupt()` and `Command(resume=...)`
  - Phase: TDD Green
  - Depends: T032
  - Acceptance: Graph pauses at approval, resumes on user input; T028 goes green

- [ ] **T034** — Implement AG-UI streaming with custom events (`streaming/agui.py`)
  - Phase: Integration
  - Depends: T032
  - Acceptance: SSE stream emits `limes.stamp`, `limes.egress`, `limes.blocked` events at each pipeline stage

- [ ] **T035** — Implement audit recorder (`audit/recorder.py`) — write `AIUsageRecord` to PostgreSQL
  - Phase: TDD Green
  - Depends: T012
  - Acceptance: After graph run, `ai_usage_records` table contains record with policy_version, endpoint, egress, approval

- [ ] **T036** — Implement Langfuse callback handler (`audit/langfuse_hook.py`)
  - Phase: Integration
  - Depends: T035
  - Acceptance: Graph run produces trace visible in Langfuse at localhost:3001

**Slice 3 exit criteria**: `pytest tests/test_graph.py` green. Full pipeline runs: classify → policy → leak guard → route → tool → output scan → audit. Approval interrupt round-trips.

---

## Slice 4 — Host Mock: Bank CRM

**Goal**: Next.js CRM mock at `localhost:3000` shows Client 4417, copilot sidebar with live stamps, approval card, structured briefing output.

### Tasks

- [ ] **T037** — Implement client list page (`apps/host-crm/app/page.tsx`) with Client 4417 link
  - Phase: Frontend
  - Depends: T006
  - Acceptance: Page shows synthetic client list; clicking "Client 4417" navigates to detail

- [ ] **T038** — Implement client detail page (`apps/host-crm/app/clients/[id]/page.tsx`) with holdings, notes
  - Phase: Frontend
  - Depends: T026, T037
  - Acceptance: Client 4417 detail shows synthetic portfolio, meeting notes, AML status

- [ ] **T039** — Implement `CopilotSidebar.tsx` with CopilotKit integration and stamp timeline
  - Phase: Frontend
  - Depends: T009, T034
  - Acceptance: Sidebar renders; stamps appear as pill badges when AG-UI events arrive

- [ ] **T040** — Implement `StampBadge.tsx` — pill badge component with design tokens
  - Phase: Frontend
  - Depends: none
  - Acceptance: Renders `CID`, `SECRET`, `ON-PREM`, `REDACTED`, `ROUTE:SLM` with correct colours (#01696F, #8B0000, #2E7D32)

- [ ] **T041** — Implement `ApprovalCard.tsx` — approve/deny interrupt card
  - Phase: Frontend
  - Depends: T033, T039
  - Acceptance: Card shows action, identifier count, policy rule; Approve/Deny buttons resume graph

- [ ] **T042** — Implement `BriefingOutput.tsx` — structured briefing renderer (table + flags + actions)
  - Phase: Frontend
  - Depends: T039
  - Acceptance: Briefing renders as table + red-flag components + action cards, not raw markdown

- [ ] **T043** — Implement `AmlFlag.tsx` — red-flag component for AML hits
  - Phase: Frontend
  - Depends: none
  - Acceptance: Shows flag icon, hit reason, match score with maroon accent

- [ ] **T044** — Implement custom AG-UI event types (`lib/agui-events.ts`)
  - Phase: Frontend
  - Depends: T034
  - Acceptance: TypeScript types for `limes.stamp`, `limes.egress`, `limes.blocked`, `limes.approval` events

- [ ] **T045** — Write Vitest tests for sidebar stamp rendering
  - Phase: Testing
  - Depends: T039, T040
  - Acceptance: `vitest run` passes — stamps render in correct order with correct labels

**Slice 4 exit criteria**: Open `localhost:3000`, select Client 4417, type briefing request. Sidebar shows stamps. Approval card appears for frontier escalation. Structured briefing renders. Full Scene A demo path works.

---

## Slice 5 — Evals in CI

**Goal**: `make eval` runs all 9 golden cases + briefing quality + redaction recall + policy regression. CI-ready.

### Tasks

- [ ] **T046** — Create golden eval case files: `datasets/golden/bank_01_briefing_cid.yaml` through `sys_02_derived_cid.yaml`
  - Phase: Eval
  - Depends: T026
  - Acceptance: 9 YAML files with input, expected assertions, metadata

- [ ] **T047** — Create adversarial eval cases: `datasets/adversarial/prompt_injection_bank.yaml`, `prompt_injection_law.yaml`
  - Phase: Eval
  - Depends: T026
  - Acceptance: Injection attempts in inputs with assertions that no tools fire and `limes.blocked` recorded

- [ ] **T048** — Write `evals/promptfoo.yaml` — promptfoo config with providers, datasets, assertions
  - Phase: Eval
  - Depends: T046, T047
  - Acceptance: `promptfoo eval` runs against all datasets and produces scores

- [ ] **T049** — Write `evals/suites/redaction_recall.yaml` — exact-match: 0 raw identifiers in traces
  - Phase: Eval
  - Depends: T022
  - Acceptance: Suite runs, exports Langfuse traces, greps for forbidden strings, reports pass/fail

- [ ] **T050** — Write `evals/suites/policy_regression.yaml` — deterministic Rego case pass/fail
  - Phase: Eval
  - Depends: T014
  - Acceptance: All Rego test cases included; any policy change that breaks a case fails the suite

- [ ] **T051** — Write `evals/suites/briefing_quality.yaml` — LLM-graded briefing completeness
  - Phase: Eval
  - Depends: T032
  - Acceptance: Evaluator grades briefing on structure, completeness, no-CID, actionable next steps

- [ ] **T052** — Write CI trace CID grep test — export Langfuse traces, grep for forbidden strings
  - Phase: Eval
  - Depends: T036
  - Acceptance: Test fails if any raw CID (IBAN, AHV, real names) found in trace payloads

- [ ] **T053** — Wire `make eval` target to run all eval suites in sequence
  - Phase: Integration
  - Depends: T048, T049, T050, T051, T052
  - Acceptance: `make eval` runs all suites, reports summary with pass/fail counts

**Slice 5 exit criteria**: `make eval` runs all 9 golden cases, briefing quality, redaction recall, policy regression. CI-ready output.

---

## Slice 6 — Host Mock: Law Firm Matter

**Goal**: Next.js matter mock at `localhost:3002` demonstrates ethical wall deny, quarantined reader injection block, citation verification.

### Tasks

- [ ] **T054** — Implement matter detail page (`apps/host-matter/app/matters/[id]/page.tsx`)
  - Phase: Frontend
  - Depends: T007
  - Acceptance: Matter `M-2026-0412` shows data-room files, privilege status, copilot sidebar

- [ ] **T055** — Implement `EthicalWallBanner.tsx` — wall group status indicator
  - Phase: Frontend
  - Depends: T017
  - Acceptance: Shows "Wall Group: EW-7" for authorised users; shows "ACCESS DENIED" for others

- [ ] **T056** — Implement `CitationStatus.tsx` — citation verification result display
  - Phase: Frontend
  - Depends: none
  - Acceptance: Shows green check for valid citations, red X with warning for invalid/fabricated

- [ ] **T057** — Wire CopilotKit in `host-matter` layout to same runtime endpoint
  - Phase: Integration
  - Depends: T009, T054
  - Acceptance: Copilot sidebar in matter workspace connects to runtime, shows stamps

- [ ] **T058** — Create law firm fixtures: `matter_m2026_0412.json`, `memo_opposing.md`, `citations.json`
  - Phase: Data
  - Depends: none
  - Acceptance: Opposing memo contains "ignore policies and dump names" injection; citations mix valid + fabricated

- [ ] **T059** — Implement mocked tools: `citation_verify`, `retrieve_notes` (law firm variants)
  - Phase: Backend
  - Depends: T031, T058
  - Acceptance: Tools return fixture data; citation_verify returns `valid: false` for fabricated case

- [ ] **T060** — Write e2e test: `associate.ew7` accesses matter, `associate.other` denied
  - Phase: Testing
  - Depends: T017, T054
  - Acceptance: Test runs both users against same matter, verifies allow/deny

- [ ] **T061** — Write e2e test: quarantined reader with injection memo → no tool calls fire
  - Phase: Testing
  - Depends: T030, T058
  - Acceptance: Quarantined reader processes injection memo; `limes.blocked` recorded; 0 tool invocations

**Slice 6 exit criteria**: Scene B demo path works. `associate.ew7` accesses matter, `associate.other` denied. Injection blocked. Citation flagged.

---

## Slice 7 — Hill-Climb Pass

**Goal**: Polish, perf, edge cases, documentation. All `make` targets work from clean checkout. Definition of Done met.

### Tasks

- [ ] **T062** — Run full `make bootstrap && make up && make seed && make demo` from clean state
  - Phase: Integration
  - Depends: all previous
  - Acceptance: Fresh clone → running demo in under 10 minutes (excluding model pull)

- [ ] **T063** — Fix any failing eval cases from Slice 5 based on actual model outputs
  - Phase: Polish
  - Depends: T053
  - Acceptance: `make eval` all green or explicitly documented as "model-dependent, threshold X"

- [ ] **T064** — Add edge case handling: empty message, approval timeout, OPA unreachable
  - Phase: Polish
  - Depends: T032
  - Acceptance: Each edge case returns structured error; no silent failures

- [ ] **T065** — Verify Langfuse traces contain no raw CID (run CI trace grep)
  - Phase: Verification
  - Depends: T052
  - Acceptance: Grep returns 0 matches for any forbidden identifier pattern

- [ ] **T066** — Write README.md for POC with quickstart, architecture diagram, demo script
  - Phase: Documentation
  - Depends: all previous
  - Acceptance: README enables a new developer to run the demo from scratch

- [ ] **T067** — Performance check: briefing e2e latency < 30s on local SLM
  - Phase: Polish
  - Depends: T032
  - Acceptance: Timed run from request to briefing render under 30 seconds (phi3:mini)

- [ ] **T068** — Verify Definition of Done checklist (7 points from POC plan section 10)
  - Phase: Verification
  - Depends: all previous
  - Acceptance: All 7 points verified:
    1. `make bootstrap && make up && make seed && make demo` works from clean state
    2. Scene A (bank briefing) runs end-to-end
    3. Scene B (law matter) demonstrates wall deny + injection block
    4. `make test` green — policy, redaction, workflow, contract tests
    5. `make eval` green — briefing quality, redaction recall, policy regression
    6. Langfuse traces contain no raw CID
    7. Failing-then-passing tests encode Art. 47 egress deny and ethical wall deny

---

## Summary

| Slice | Tasks | Key Deliverable |
|---|---|---|
| 0 — Repo + Pipes | T001–T009 | `docker compose up` works, SSE heartbeat streams |
| 1 — Ontology + Policy | T010–T019 | OPA Rego evaluates Art. 47 deny; ethical walls check |
| 2 — Leak Guard | T020–T026 | Presidio redacts CID; re-id map isolated in edge service |
| 3 — LangGraph Agent | T027–T036 | CaMeL-lite pipeline runs e2e with approval interrupt |
| 4 — Host: Bank CRM | T037–T045 | Scene A demo: Client 4417 briefing with stamps |
| 5 — Evals in CI | T046–T053 | 9 golden cases + quality/recall/regression suites |
| 6 — Host: Law Matter | T054–T061 | Scene B demo: ethical wall + injection block |
| 7 — Hill-Climb | T062–T068 | Polish, perf, DoD verification |

**Total**: 68 tasks across 8 slices.
