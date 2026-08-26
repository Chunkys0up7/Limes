# Tasks: Leak Guard Gateway

**Input**: Design documents from `specs/002-leak-guard-gateway/`

**Prerequisites**: plan.md (required), spec.md (required for user stories)

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization, dependencies, and base structure

- [ ] T001 Create `services/leak-guard/` directory structure per plan.md: `src/`, `src/classifiers/`, `src/pipeline/`, `src/models/`, `src/api/`, `tests/`, `tests/unit/`, `tests/integration/`, `tests/eval/`
- [ ] T002 Initialize Python project with `pyproject.toml` — pin fastapi, uvicorn, pydantic, presidio-analyzer, presidio-anonymizer, gliner, spacy, llm-guard, nemoguardrails, pytest, pytest-asyncio, deepeval, httpx
- [ ] T003 [P] Download and configure spaCy multilingual models (`de_core_news_lg`, `fr_core_news_lg`, `it_core_news_lg`, `en_core_web_lg`) via setup script in `scripts/setup-spacy-models.sh`
- [ ] T004 [P] Create `services/leak-guard/src/config.py` — environment-based configuration (confidence thresholds, pipeline stages, Redis URL, service URLs)
- [ ] T005 [P] Create `services/leak-guard/src/models/__init__.py` — export all Pydantic models

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core data models and pipeline skeleton that ALL user stories depend on

**CRITICAL**: No user story work can begin until this phase is complete

- [ ] T006 Create `services/leak-guard/src/models/classification.py` — `ClassificationResult`, `EntitySpan`, `ConfidenceScore`, `OntologyTag` Pydantic models
- [ ] T007 Create `services/leak-guard/src/models/redaction.py` — `RedactionMap`, `PlaceholderToken`, `RedactionRequest`, `RedactionResponse` Pydantic models
- [ ] T008 Create `services/leak-guard/src/models/scan.py` — `ScanResult`, `ScanVerdict`, `ViolationType`, `OutputScanRequest`, `OutputScanResponse` Pydantic models
- [ ] T009 [P] Create `services/leak-guard/src/pipeline/base.py` — abstract `PipelineStage` class with `process(payload) -> StageResult` interface and stage chaining
- [ ] T010 [P] Create `services/leak-guard/src/pipeline/pipeline.py` — `LeakGuardPipeline` orchestrator: detect → classify → redact → scan, with fail-closed error handling
- [ ] T011 Create `services/leak-guard/src/api/app.py` — FastAPI application factory with health check, CORS, and OpenTelemetry middleware
- [ ] T012 Create `services/leak-guard/src/api/routes.py` — route stubs for `/classify`, `/redact`, `/scan`, `/re-identify`, `/health`
- [ ] T013 [P] Create `services/leak-guard/src/clients/policy_client.py` — async HTTP client for ontology/policy service (fetch classification rules, policy decisions)
- [ ] T014 [P] Write unit tests for all Pydantic models in `tests/unit/test_models.py`

**Checkpoint**: Pipeline skeleton and API routes functional with stub implementations

---

## Phase 3: User Story 1 — Classify Inbound Text for PII and CID (Priority: P1) MVP

**Goal**: Detect structured PII and contextual CID in multilingual text

**Independent Test**: POST multilingual text to `/classify`, verify entity spans with correct types, locations, and confidence scores

### Tests for User Story 1

- [ ] T015 [P] [US1] Write contract test for `/classify` endpoint in `tests/integration/test_classify_endpoint.py` — verify request/response schema
- [ ] T016 [P] [US1] Write eval test in `tests/eval/test_classification_precision.py` — measure precision/recall against golden set of Swiss PII/CID examples

### Implementation for User Story 1

- [ ] T017 [US1] Implement `services/leak-guard/src/classifiers/presidio_classifier.py` — Presidio-based structured PII detector with Swiss recognizers (AHV, IBAN CH, Swiss phone formats)
- [ ] T018 [US1] Implement `services/leak-guard/src/classifiers/gliner_classifier.py` — GLiNER-based contextual CID detector (account references, matter numbers, relationship codes)
- [ ] T019 [P] [US1] Implement `services/leak-guard/src/classifiers/spacy_language.py` — spaCy language detection and tokenization preprocessing
- [ ] T020 [US1] Implement `services/leak-guard/src/pipeline/classify_stage.py` — classification pipeline stage combining Presidio + GLiNER results, merging overlapping spans, computing aggregate confidence
- [ ] T021 [US1] Wire `/classify` endpoint in `services/leak-guard/src/api/routes.py` to pipeline classify stage
- [ ] T022 [US1] Write unit tests for Presidio Swiss recognizers in `tests/unit/test_presidio_classifier.py`
- [ ] T023 [US1] Write unit tests for GLiNER CID detection in `tests/unit/test_gliner_classifier.py`

**Checkpoint**: `/classify` returns correct entity spans for DE/FR/IT/EN text with PII and CID

---

## Phase 4: User Story 2 — Redact and Pseudonymize with Stable Placeholders (Priority: P1)

**Goal**: Replace sensitive spans with deterministic, reversible placeholder tokens

**Independent Test**: POST classified text to `/redact`, verify placeholders replace all flagged spans and the mapping is stored

### Tests for User Story 2

- [ ] T024 [P] [US2] Write contract test for `/redact` endpoint in `tests/integration/test_redact_endpoint.py`
- [ ] T025 [P] [US2] Write eval test in `tests/eval/test_redaction_completeness.py` — verify no flagged spans leak through

### Implementation for User Story 2

- [ ] T026 [US2] Implement `services/leak-guard/src/pipeline/redact_stage.py` — placeholder substitution using Presidio anonymizer with custom operators, stable placeholder generation (`<<PERSON_001>>`, `<<IBAN_001>>`)
- [ ] T027 [US2] Implement `services/leak-guard/src/pipeline/placeholder_store.py` — in-memory placeholder-to-original mapping store with TTL expiry, keyed by session ID
- [ ] T028 [US2] Wire `/redact` endpoint in routes.py — accept text + classification result, return redacted text + redaction map
- [ ] T029 [US2] Write unit tests for placeholder generation and stability in `tests/unit/test_redact_stage.py`

**Checkpoint**: Text goes in with PII, comes out with placeholders; mapping is retrievable by session

---

## Phase 5: User Story 3 — Scan Model Outputs Before Return (Priority: P1)

**Goal**: Scan LLM outputs for leaked sensitive data, hallucinated PII, and policy violations before returning to the user

**Independent Test**: POST model output text to `/scan`, verify detection of re-inserted PII and policy violations

### Tests for User Story 3

- [ ] T030 [P] [US3] Write contract test for `/scan` endpoint in `tests/integration/test_scan_endpoint.py`
- [ ] T031 [P] [US3] Write eval test in `tests/eval/test_output_scan_recall.py` — measure detection rate for leaked PII in model outputs

### Implementation for User Story 3

- [ ] T032 [US3] Implement `services/leak-guard/src/pipeline/output_scan_stage.py` — re-run classification on output, check for placeholder reversals, run LLM Guard output scanners
- [ ] T033 [US3] Integrate LLM Guard scanners in `services/leak-guard/src/classifiers/llm_guard_scanner.py` — prompt injection detection, output toxicity, PII leakage
- [ ] T034 [US3] Wire `/scan` endpoint in routes.py — accept output text + original classification context, return ScanResult with verdict
- [ ] T035 [US3] Write unit tests in `tests/unit/test_output_scan.py`

**Checkpoint**: Model outputs are scanned and blocked/flagged when they contain leaked sensitive data

---

## Phase 6: User Story 4 — Fail-Closed Blocking (Priority: P2)

**Goal**: Block requests when classification confidence is below threshold or policy denies

**Independent Test**: Submit ambiguous text where confidence is below threshold, verify the gateway returns a block with reason code

### Implementation for User Story 4

- [ ] T036 [US4] Implement confidence threshold evaluation in `services/leak-guard/src/pipeline/confidence_gate.py` — configurable per-entity-type thresholds, fail-closed default
- [ ] T037 [US4] Integrate policy client call in classify stage — query policy engine for allow/deny before proceeding
- [ ] T038 [US4] Implement block response model and error handler in `services/leak-guard/src/api/errors.py` — structured block response with reason code, policy rule reference, and trace ID
- [ ] T039 [US4] Write unit tests for confidence gating in `tests/unit/test_confidence_gate.py`
- [ ] T040 [US4] Write integration test for blocked request flow in `tests/integration/test_block_flow.py`

**Checkpoint**: Ambiguous or policy-denied requests return structured blocks, never silent pass-through

---

## Phase 7: User Story 5 — Re-identification at Permitted Boundary (Priority: P2)

**Goal**: Reverse placeholder substitution only at the final permitted edge, after all scanning passes

**Independent Test**: Submit a session ID with valid redaction map to `/re-identify`, verify original values are restored only when policy allows

### Implementation for User Story 5

- [ ] T041 [US5] Implement `services/leak-guard/src/pipeline/reidentify_stage.py` — placeholder reversal with policy check (only re-identify if the output destination is within the permitted boundary)
- [ ] T042 [US5] Wire `/re-identify` endpoint in routes.py — accept redacted text + session ID, verify policy, return re-identified text
- [ ] T043 [US5] Write unit tests for re-identification in `tests/unit/test_reidentify.py`
- [ ] T044 [US5] Write integration test verifying re-identification is denied for cross-border destinations in `tests/integration/test_reidentify_policy.py`

**Checkpoint**: Placeholders reverse only at the permitted edge; cross-border requests stay redacted

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T045 [P] Add OpenTelemetry tracing spans to every pipeline stage in `services/leak-guard/src/pipeline/tracing.py`
- [ ] T046 [P] Add structured JSON logging across all modules
- [ ] T047 [P] Create `services/leak-guard/Dockerfile` and `infra/docker/docker-compose.leak-guard.yml`
- [ ] T048 Create eval golden set for Swiss PII/CID in `evals/golden-sets/leak-guard-swiss-pii.jsonl` — at least 200 labeled examples across DE/FR/IT/EN
- [ ] T049 [P] Add rate limiting middleware to FastAPI app
- [ ] T050 Run full eval suite and document baseline metrics in `specs/002-leak-guard-gateway/eval-baseline.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — can start immediately
- **Foundational (Phase 2)**: Depends on Setup — BLOCKS all user stories
- **US1 Classification (Phase 3)**: Depends on Foundational — BLOCKS US2, US3
- **US2 Redaction (Phase 4)**: Depends on US1 (needs classification results)
- **US3 Output Scan (Phase 5)**: Depends on US1 (needs classification pipeline)
- **US4 Blocking (Phase 6)**: Depends on US1 (needs confidence scores)
- **US5 Re-identify (Phase 7)**: Depends on US2 (needs redaction maps)
- **Polish (Phase 8)**: Depends on all user stories being complete

### Parallel Opportunities

- T003, T004, T005 can run in parallel (setup tasks)
- T009, T010 can run in parallel (pipeline skeleton)
- T013, T014 can run in parallel (client + tests)
- US4 and US5 can run in parallel after US1+US2 complete
- All Polish tasks marked [P] can run in parallel

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
