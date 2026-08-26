# Tasks: Audit and Trace Spine

**Input**: Design documents from `specs/003-audit-trace-spine/`

**Prerequisites**: plan.md (required), spec.md (required for user stories)

## Format: `[ID] [P?] [Story] Description`

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization, dependencies, and base structure

- [ ] T001 Create `services/audit/` directory structure per plan.md: `src/`, `src/models/`, `src/db/`, `src/storage/`, `src/provenance/`, `src/export/`, `src/api/`, `src/tracing/`, `tests/unit/`, `tests/integration/`, `tests/contract/`
- [ ] T002 Initialize Python project with `pyproject.toml` — pin fastapi, uvicorn, pydantic, langfuse, immudb-py, opentelemetry-api, opentelemetry-sdk, sqlalchemy, asyncpg, alembic, rdflib, pytest, pytest-asyncio, httpx
- [ ] T003 [P] Create `services/audit/src/config.py` — environment configuration (PostgreSQL URL, immudb address, Langfuse keys, export paths, legal hold defaults)
- [ ] T004 [P] Create `services/audit/src/tracing/otel_setup.py` — OpenTelemetry provider setup with OTLP exporter

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Database schema, storage adapters, and core models

**CRITICAL**: No user story work can begin until this phase is complete

- [ ] T005 Create `services/audit/src/models/audit_record.py` — `AuditRecord`, `PolicySnapshot`, `RouteDecision`, `ApprovalEntry`, `DataClassification` Pydantic models
- [ ] T006 [P] Create `services/audit/src/models/trace.py` — `TraceSpan`, `TraceContext`, `SpanLink` models
- [ ] T007 [P] Create `services/audit/src/models/provenance.py` — `ProvenanceGraph`, `ProvenanceActivity`, `ProvenanceEntity`, `ProvenanceAgent` models (PROV-O aligned)
- [ ] T008 [P] Create `services/audit/src/models/export.py` — `ExportBundle`, `ExportFormat`, `ExportRequest`, `ExportStatus` models
- [ ] T009 [P] Create `services/audit/src/models/legal_hold.py` — `LegalHold`, `HoldScope`, `HoldStatus` models
- [ ] T010 Create `services/audit/src/db/tables.py` — SQLAlchemy table definitions for audit_records, trace_spans, legal_holds, export_jobs
- [ ] T011 Create `services/audit/src/db/session.py` — async session factory with connection pooling
- [ ] T012 Create initial Alembic migration in `services/audit/src/db/migrations/versions/001_initial_schema.py`
- [ ] T013 Create `services/audit/src/api/app.py` — FastAPI application factory with health check, CORS, OpenTelemetry middleware
- [ ] T014 Create route stubs in `services/audit/src/api/` — routes_record.py, routes_query.py, routes_export.py, routes_verify.py, routes_hold.py
- [ ] T015 [P] Write unit tests for all Pydantic models in `tests/unit/test_models.py`

**Checkpoint**: Database schema deployed, all models validated, API skeleton functional

---

## Phase 3: User Story 1 — Record AI Action Trace with PROV-O Lineage (Priority: P1) MVP

**Goal**: Write a complete audit record for every consequential AI action with full provenance graph

**Independent Test**: POST an audit record via `/records`, verify it persists in PostgreSQL with correct PROV-O graph structure

### Tests for User Story 1

- [ ] T016 [P] [US1] Write contract test for `POST /records` in `tests/contract/test_api_contracts.py`
- [ ] T017 [P] [US1] Write integration test for record persistence in `tests/integration/test_record_endpoint.py`

### Implementation for User Story 1

- [ ] T018 [US1] Implement `services/audit/src/storage/postgres_store.py` — async CRUD for audit records with SQLAlchemy
- [ ] T019 [US1] Implement `services/audit/src/provenance/prov_builder.py` — construct PROV-O graph from AuditRecord (Activity, Entity, Agent, wasGeneratedBy, used, wasAssociatedWith)
- [ ] T020 [US1] Implement `services/audit/src/provenance/prov_serializer.py` — serialize ProvenanceGraph to JSON-LD and Turtle using rdflib
- [ ] T021 [US1] Implement `services/audit/src/storage/langfuse_client.py` — push LLM-specific trace data (prompt, completion, model, tokens) to Langfuse
- [ ] T022 [US1] Wire `POST /records` endpoint — accept AuditRecord, build provenance graph, persist to PostgreSQL, push to Langfuse
- [ ] T023 [US1] Write unit tests for prov_builder in `tests/unit/test_prov_builder.py`
- [ ] T024 [US1] Write unit tests for prov_serializer in `tests/unit/test_prov_serializer.py`

**Checkpoint**: Every AI action produces a queryable audit record with PROV-O graph

---

## Phase 4: User Story 2 — Export Audit Records in Regulator-Ready Format (Priority: P1)

**Goal**: Generate export bundles for FINMA, bar associations, and FDPIC in standardized formats

**Independent Test**: Request export for a time range, verify output contains all records with correct FINMA-aligned structure

### Tests for User Story 2

- [ ] T025 [P] [US2] Write contract test for `POST /export` in `tests/contract/test_api_contracts.py`
- [ ] T026 [P] [US2] Write integration test for export generation in `tests/integration/test_export_endpoint.py`

### Implementation for User Story 2

- [ ] T027 [US2] Implement `services/audit/src/export/finma_exporter.py` — FINMA Guidance 08/2024 format: AI system identifier, decision type, data classes, jurisdiction, model used, human oversight flag
- [ ] T028 [P] [US2] Implement `services/audit/src/export/csv_exporter.py` — tabular CSV export with configurable column selection
- [ ] T029 [P] [US2] Implement `services/audit/src/export/json_exporter.py` — structured JSON export with embedded PROV-O graphs
- [ ] T030 [US2] Wire `POST /export` endpoint — accept ExportRequest (format, date range, filters), generate ExportBundle, return download link
- [ ] T031 [US2] Write unit tests for FINMA exporter in `tests/unit/test_finma_exporter.py`

**Checkpoint**: Regulator-ready exports generated on demand in multiple formats

---

## Phase 5: User Story 3 — Query Audit Trail (Priority: P2)

**Goal**: Search and filter audit records by client, matter, time range, policy outcome, route decision

**Independent Test**: Query by client ID and time range, verify correct filtered results with pagination

### Implementation for User Story 3

- [ ] T032 [US3] Implement query filters in `services/audit/src/storage/postgres_store.py` — add `query_records(filters: QueryFilters) -> Page[AuditRecord]` with client_id, matter_id, date_range, policy_outcome, route_endpoint, pagination
- [ ] T033 [US3] Wire `GET /records` endpoint with query parameters — pagination (limit/offset), sorting (created_at desc), and filter parameters
- [ ] T034 [US3] Write integration test for query and pagination in `tests/integration/test_query_endpoint.py`

**Checkpoint**: Audit records queryable by any combination of entity, time, and decision filters

---

## Phase 6: User Story 4 — Verify Tamper Evidence (Priority: P2)

**Goal**: Cryptographically verify that audit records have not been modified since storage

**Independent Test**: Write a record, verify it succeeds; tamper with stored data, verify the check fails

### Implementation for User Story 4

- [ ] T035 [US4] Implement `services/audit/src/storage/immudb_store.py` — write record hash to immudb on every audit record creation; verify hash on demand
- [ ] T036 [US4] Integrate immudb writes into the record creation flow in postgres_store.py — dual-write pattern (PostgreSQL + immudb hash)
- [ ] T037 [US4] Wire `POST /verify` endpoint — accept record ID, re-hash PostgreSQL record, compare against immudb stored hash
- [ ] T038 [US4] Write integration test for tamper detection in `tests/integration/test_verify_endpoint.py`
- [ ] T039 [US4] Write integration test against real immudb in `tests/integration/test_immudb_store.py`

**Checkpoint**: Every record is tamper-evident; verification detects any post-write modification

---

## Phase 7: User Story 5 — Legal Hold (Priority: P3)

**Goal**: Apply legal hold to prevent deletion of audit records for specific clients, matters, or time ranges

**Independent Test**: Apply hold on a matter, attempt to purge records, verify purge is blocked

### Implementation for User Story 5

- [ ] T040 [US5] Implement legal hold logic in `services/audit/src/storage/postgres_store.py` — `apply_hold`, `release_hold`, `check_hold` methods
- [ ] T041 [US5] Wire `POST /holds` and `DELETE /holds/{id}` endpoints in routes_hold.py
- [ ] T042 [US5] Add hold check to any record deletion or purge path — block with 409 Conflict if hold active
- [ ] T043 [US5] Write unit tests for hold logic in `tests/unit/test_legal_hold.py`
- [ ] T044 [US5] Write integration test for hold enforcement in `tests/integration/test_hold_endpoint.py`

**Checkpoint**: Legal holds prevent record deletion; holds can be applied and released via API

---

## Phase 8: Polish & Cross-Cutting Concerns

- [ ] T045 [P] Add OpenTelemetry tracing spans to all storage operations and API endpoints
- [ ] T046 [P] Add structured JSON logging across all modules
- [ ] T047 [P] Create `services/audit/Dockerfile` and `infra/docker/docker-compose.audit.yml`
- [ ] T048 [P] Create `infra/docker/docker-compose.immudb.yml` — local immudb for development
- [ ] T049 Add retention policy logic — configurable retention periods per record type, blocked by legal holds
- [ ] T050 Run contract test suite and document API surface in `specs/003-audit-trace-spine/api-contracts.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies
- **Foundational (Phase 2)**: Depends on Setup — BLOCKS all user stories
- **US1 Record (Phase 3)**: Depends on Foundational — BLOCKS US2, US3, US4
- **US2 Export (Phase 4)**: Depends on US1 (needs records to export)
- **US3 Query (Phase 5)**: Depends on US1 (needs records to query)
- **US4 Verify (Phase 6)**: Depends on US1 (needs records to verify)
- **US5 Legal Hold (Phase 7)**: Depends on US1 (needs records to hold)
- **Polish (Phase 8)**: Depends on all user stories

### Parallel Opportunities

- US2, US3, US4, US5 can all run in parallel once US1 is complete
- All foundational model tasks marked [P] can run in parallel
- All Polish tasks marked [P] can run in parallel

---

## Notes

- [P] tasks = different files, no dependencies
- Dual-write pattern (PostgreSQL + immudb) means audit write failures in either store must block the upstream action (fail-closed)
- Commit after each task or logical group
