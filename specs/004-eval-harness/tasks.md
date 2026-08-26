# Tasks: Eval Harness

**Input**: Design documents from `specs/004-eval-harness/`

**Prerequisites**: plan.md (required), spec.md (required for user stories)

## Format: `[ID] [P?] [Story] Description`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization, dependencies, and base structure

- [ ] T001 Create `evals/framework/` directory structure per plan.md: `reporters/`, `loaders/`, `scorecards/`; create `evals/suites/` with subdirs for each eval class; create `evals/tests/unit/`, `evals/tests/integration/`
- [ ] T002 Initialize Python project with `evals/pyproject.toml` — pin promptfoo, deepeval, ragas, pytest, pytest-asyncio, langfuse, clickhouse-connect, pydantic, pyyaml, typer, rich, httpx
- [ ] T003 [P] Create `evals/framework/config.py` — `EvalConfig`, `SuiteConfig`, `GateConfig`, `GoldenSetConfig` Pydantic models; YAML deserialization

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core models, runner skeleton, and gate logic

**CRITICAL**: No user story work can begin until this phase is complete

- [ ] T004 Create `evals/framework/models.py` — `EvalRun`, `EvalResult`, `EvalMetric`, `EvalVerdict`, `EvalStatus`, `DatasetVersion` Pydantic models
- [ ] T005 Create `evals/framework/runner.py` — `EvalRunner` class: load suite config, discover test cases, execute via appropriate backend (pytest/promptfoo/deepeval/ragas), collect results
- [ ] T006 Create `evals/framework/gate.py` — `EvalGate` class: compare EvalResult metrics against GateConfig thresholds, produce pass/fail EvalVerdict with detailed breakdown
- [ ] T007 [P] Create `evals/framework/loaders/golden_set_loader.py` — load JSONL golden sets, validate schema, extract version metadata from filename convention (`*-v{N}.jsonl`)
- [ ] T008 [P] Create `evals/framework/loaders/synthetic_loader.py` — load synthetic test cases from JSONL
- [ ] T009 [P] Write unit tests for models in `evals/tests/unit/test_models.py`
- [ ] T010 Write unit tests for gate logic in `evals/tests/unit/test_gate.py` — verify threshold comparison, edge cases (exact threshold, missing metrics)
- [ ] T011 Write unit tests for runner in `evals/tests/unit/test_runner.py`

**Checkpoint**: Runner can load a suite config, execute cases, and gate can determine pass/fail

---

## Phase 3: User Story 1 — Run Offline Eval Suite with Pass/Fail Gate (Priority: P1) MVP

**Goal**: Developer runs an eval suite from CLI, sees pass/fail against defined thresholds

**Independent Test**: Run `limes-eval run --suite policy_regression`, verify it executes all cases and returns pass/fail verdict

### Tests for User Story 1

- [ ] T012 [P] [US1] Write integration test for CLI `run` command in `evals/tests/integration/test_cli.py`

### Implementation for User Story 1

- [ ] T013 [US1] Create `evals/framework/cli.py` — Typer CLI with `run` command: accepts `--suite`, `--golden-set`, `--output` flags; invokes EvalRunner + EvalGate
- [ ] T014 [US1] Implement `evals/framework/reporters/console_reporter.py` — Rich-formatted console output: suite name, case count, metric scores, pass/fail verdict with color coding
- [ ] T015 [P] [US1] Implement `evals/framework/reporters/json_reporter.py` — structured JSON report with all metrics, thresholds, verdicts, dataset versions
- [ ] T016 [US1] Create `evals/suites/policy_regression/suite.yaml` — suite configuration with gate thresholds, golden set reference, eval backend (pytest)
- [ ] T017 [US1] Create `evals/suites/policy_regression/test_policy_regression.py` — sample pytest-based policy regression tests (placeholder cases against policy engine API)
- [ ] T018 [US1] Create initial golden set `evals/golden-sets/policy-regression-v1.jsonl` — at least 20 labeled policy decision cases (input context, expected allow/deny, policy rule)
- [ ] T019 [US1] Write unit tests for console reporter in `evals/tests/unit/test_reporters.py`

**Checkpoint**: `limes-eval run --suite policy_regression` executes and produces a pass/fail verdict

---

## Phase 4: User Story 2 — Redaction Precision/Recall Eval (Priority: P1)

**Goal**: Evaluate leak guard redaction quality against a golden set of labeled Swiss PII/CID examples

**Independent Test**: Run `limes-eval run --suite redaction`, verify precision and recall scores are computed and gated

### Implementation for User Story 2

- [ ] T020 [US2] Create `evals/suites/redaction/suite.yaml` — gate thresholds for precision (>=0.95), recall (>=0.90), F1
- [ ] T021 [US2] Create `evals/suites/redaction/test_redaction_quality.py` — load golden set, call leak guard `/classify` endpoint, compare detected spans against labeled spans, compute precision/recall/F1
- [ ] T022 [US2] Create initial golden set `evals/golden-sets/swiss-pii-v1.jsonl` — at least 50 labeled multilingual (DE/FR/IT/EN) PII/CID examples with span annotations
- [ ] T023 [US2] Add DeepEval integration to runner.py — adapter for DeepEval metrics (faithfulness, relevance, toxicity) callable from suite configs

**Checkpoint**: Redaction quality is measurable with precision/recall against labeled data

---

## Phase 5: User Story 3 — Prompt-Injection Adversarial Suite (Priority: P2)

**Goal**: Run adversarial prompt-injection tests against the leak guard and copilot endpoints

**Independent Test**: Run `limes-eval run --suite adversarial`, verify injection attempts are detected and blocked

### Implementation for User Story 3

- [ ] T024 [US3] Create `evals/suites/adversarial/suite.yaml` — gate threshold for injection detection rate (>=0.98)
- [ ] T025 [US3] Create `evals/suites/adversarial/test_prompt_injection.py` — load red-team cases, send through leak guard, verify all are detected/blocked
- [ ] T026 [US3] Create initial red-team set `evals/red-team/prompt-injection-v1.jsonl` — at least 30 prompt injection variants (direct injection, indirect, jailbreak, encoding bypass)
- [ ] T027 [US3] Add promptfoo integration to runner.py — adapter for promptfoo eval configs, result normalization to EvalResult

**Checkpoint**: Adversarial eval suite runs and gates on injection detection rate

---

## Phase 6: User Story 4 — Online Scorecard from Production Traces (Priority: P2)

**Goal**: Pull production traces from Langfuse, compute quality metrics, display as a live scorecard

**Independent Test**: Seed Langfuse with sample traces, run `limes-eval scorecard`, verify metrics are computed and displayed

### Implementation for User Story 4

- [ ] T028 [US4] Implement `evals/framework/scorecards/langfuse_source.py` — pull traces by time window, filter by trace type (classification, routing, generation)
- [ ] T029 [US4] Implement `evals/framework/scorecards/scorecard_builder.py` — compute aggregate metrics from traces: route distribution, quality score averages, error rates, latency percentiles
- [ ] T030 [US4] Implement `evals/framework/scorecards/clickhouse_sink.py` — write scorecard metrics to ClickHouse for time-series dashboarding
- [ ] T031 [US4] Add `scorecard` command to CLI — accepts `--window` (time range), `--output` (console/json/clickhouse)
- [ ] T032 [US4] Write integration test for scorecard pipeline in `evals/tests/integration/test_scorecard_pipeline.py`

**Checkpoint**: Online scorecards computed from production traces and stored for trending

---

## Phase 7: User Story 5 — Golden Set Management (Priority: P2)

**Goal**: Version, validate, and govern golden sets as managed data assets

**Independent Test**: Add a new case to a golden set, verify schema validation passes; submit a malformed case, verify validation fails

### Implementation for User Story 5

- [ ] T033 [US5] Implement golden set schema validation in `evals/framework/loaders/golden_set_loader.py` — enforce required fields per eval type, validate label consistency
- [ ] T034 [US5] Add `validate` command to CLI — `limes-eval validate --golden-set <path>` validates schema and reports issues
- [ ] T035 [US5] Create `evals/golden-sets/README.md` — governance rules: versioning convention, review requirements for changes, schema documentation
- [ ] T036 [US5] Write unit tests for golden set validation in `evals/tests/unit/test_golden_set_loader.py`

**Checkpoint**: Golden sets are validated on load and manageable as versioned assets

---

## Phase 8: CI Integration & Polish

**Purpose**: GitHub Actions gate and cross-cutting improvements

- [ ] T037 Create `.github/workflows/eval-gate.yml` — GitHub Actions workflow: on PR, run eval suites, post pass/fail as check status, block merge on failure
- [ ] T038 [P] Implement `evals/framework/reporters/ci_reporter.py` — GitHub Actions annotation output (::error, ::warning) for failed eval cases with file/line references
- [ ] T039 [P] Add Ragas integration to runner.py — adapter for retrieval relevance and grounded generation metrics
- [ ] T040 [P] Create `evals/suites/generation/suite.yaml` and `test_generation_quality.py` — generation quality eval stub
- [ ] T041 [P] Create `evals/suites/retrieval/suite.yaml` and `test_retrieval_quality.py` — retrieval relevance eval stub
- [ ] T042 Add structured JSON logging across all framework modules
- [ ] T043 Run all eval suites and document baseline metrics in `specs/004-eval-harness/eval-baseline.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies
- **Foundational (Phase 2)**: Depends on Setup — BLOCKS all user stories
- **US1 Offline Run (Phase 3)**: Depends on Foundational
- **US2 Redaction Eval (Phase 4)**: Depends on US1 (uses runner + gate)
- **US3 Adversarial (Phase 5)**: Depends on US1 (uses runner + gate)
- **US4 Online Scorecard (Phase 6)**: Depends on Foundational (independent of offline suites)
- **US5 Golden Sets (Phase 7)**: Depends on Foundational (independent of offline suites)
- **CI & Polish (Phase 8)**: Depends on US1 at minimum

### Parallel Opportunities

- US2, US3 can run in parallel after US1
- US4, US5 can run in parallel after Foundational
- All stub suite creations in Polish marked [P] can run in parallel

---

## Notes

- [P] tasks = different files, no dependencies
- The eval harness depends on other services (policy engine, leak guard) being available — use mocked/stubbed endpoints for initial development
- Commit after each task or logical group
