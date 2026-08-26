# Tasks: Ontology and Policy Core

**Input**: Design documents from `/specs/001-ontology-policy-core/`

**Prerequisites**: plan.md (required), spec.md (required for user stories)

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization, dependency management, and basic structure

- [ ] T001 Create `services/policy-engine/pyproject.toml` with dependencies: rdflib>=7.0, owlrl>=7.0, fastapi>=0.110, uvicorn, pydantic>=2.0, PyYAML, jsonschema, openfga-sdk>=0.6, pytest, pytest-asyncio, httpx (test client)
- [ ] T002 [P] Create Python package structure: `services/policy-engine/src/limes_policy/__init__.py` and all subpackage `__init__.py` files (ontology/, packs/, policy/, compiler/, fga/, audit/, api/)
- [ ] T003 [P] Create test directory structure: `services/policy-engine/tests/conftest.py`, `tests/unit/`, `tests/integration/`, `tests/regression/` with `__init__.py` files
- [ ] T004 [P] Create `services/policy-engine/src/limes_policy/config.py` with settings class (Pydantic BaseSettings): ontology schema path, packs directory, OPA binary path, OpenFGA endpoint, audit log path
- [ ] T005 [P] Set up pytest configuration in `services/policy-engine/pyproject.toml` (test paths, asyncio mode, markers for unit/integration/regression)

**Checkpoint**: Project skeleton ready, `pip install -e .` works, `pytest` runs (0 tests collected)

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core ontology schema and RDF infrastructure that all user stories depend on

- [ ] T006 [US1] Create `services/policy-engine/src/limes_policy/ontology/dimensions.py` -- Define Python enums for all seven dimensions: `SecrecyClassEnum`, `FADPCategoryEnum`, `CIDStatusEnum`, `FINMACriticalityEnum`, `PrivilegeStatusEnum`, `ProfilingFlagEnum`, `CrossBorderStatusEnum`, `PurposeEnum` with values from proposal Section 4.2
- [ ] T007 [P] [US1] Write `services/policy-engine/tests/unit/test_dimensions.py` -- Tests that all dimension enums have the expected members, that enum values match ontology IRIs, and that invalid values raise errors
- [ ] T008 [US1] Create `ontology/schemas/limes-core.ttl` -- Core Turtle schema defining `limes:DataAsset`, `limes:SecrecyClass` hierarchy (Art47BankingSecret, Art321ProfessionalSecret with subclasses LawyerPrivilege, MedicalSecret, NotarySecret, AuditorSecret, etc.), and all seven dimension properties with domain/range constraints
- [ ] T009 [P] [US1] Create `ontology/schemas/limes-odrl-profile.ttl` -- ODRL 2.2 profile for Limes: custom action vocabulary (summarise, transfer, draft, access, analyse, generate), constraint left-operand vocabulary mapping to ontology dimensions
- [ ] T010 [P] [US1] Create `ontology/schemas/limes-endpoints.ttl` -- `limes:ModelEndpoint` class with properties: `hasDeploymentType`, `hasJurisdiction`, `isUSControlledEntity`, `hasZeroRetention`, `hasConfidentialComputing`, `hasDataResidency`
- [ ] T011 [P] [US1] Create `ontology/schemas/limes-parties.ttl` -- `limes:Party` class hierarchy aligned with FIBO/DPV: Bank, EAM, LawFirm, InHouseLegal, Fiduciary, MedicalPractice, RetailSME, with `hasJurisdiction` and `isUSControlledEntity`
- [ ] T012 [P] [US1] Create `ontology/schemas/limes-purposes.ttl` -- `limes:Purpose` taxonomy as DPV Purpose subclasses: PortfolioAdvice, AMLScreening, ClientReporting, DueDiligenceReview, ContractDrafting, ConflictCheck, ClinicalDocumentation, CustomerService, MarketingCampaign, StaffScheduling, SanctionsScreening
- [ ] T013 [P] [US1] Create `ontology/schemas/limes-provenance.ttl` -- `limes:AIUsageRecord` as prov:Activity subclass with properties: linkedDataAsset, linkedPurpose, linkedModelEndpoint, policyVersion, egressDecision, humanReviewer
- [ ] T014 [US1] Create `services/policy-engine/src/limes_policy/ontology/loader.py` -- `OntologyLoader` class: load one or more TTL files into an RDFLib `Graph`, with namespace binding for limes:, dpv:, odrl:, prov:, fibo:, gax:
- [ ] T015 [US1] Create `services/policy-engine/src/limes_policy/ontology/reasoner.py` -- `OntologyReasoner` class: apply OWL-RL reasoning to an RDFLib graph using owlrl, expose a method to run inference and return the expanded graph
- [ ] T016 [US1] Create `services/policy-engine/src/limes_policy/ontology/schema.py` -- `OntologyStore` class: high-level facade combining loader + reasoner, methods for `load_schema(paths)`, `query(sparql)`, `get_data_asset(uri)`, `get_endpoint(uri)`, `validate_instance(uri)`

**Checkpoint**: Core ontology files exist, OntologyStore can load them and answer SPARQL queries. Foundation ready for all user stories.

---

## Phase 3: User Story 1 - Define Ontology Schema with Core Dimensions (Priority: P1)

**Goal**: Complete ontology schema with all seven dimensions loadable and queryable with OWL-RL reasoning

**Independent Test**: `pytest tests/unit/test_schema.py tests/unit/test_reasoner.py` -- all pass

### Tests for User Story 1

- [ ] T017 [P] [US1] Write `services/policy-engine/tests/unit/test_schema.py` -- Tests: load core TTL into OntologyStore; create a DataAsset with all seven dimensions; SPARQL query returns correct values for each dimension; validate that SecrecyClass hierarchy is present
- [ ] T018 [P] [US1] Write `services/policy-engine/tests/unit/test_reasoner.py` -- Tests: after OWL-RL inference, LawyerPrivilege is inferred as Art321ProfessionalSecret subclass; Art47BankingSecret is inferred as SecrecyClass; ModelEndpoint with frontierAPI deployment type is queryable by class
- [ ] T019 [P] [US1] Write `services/policy-engine/tests/unit/test_inheritance.py` -- Tests: a DataAsset derived from two source assets with different secrecy classes gets the strictest class; derived from Art47BankingSecret + Art162BusinessSecret yields Art47BankingSecret

### Implementation for User Story 1

- [ ] T020 [US1] Create `services/policy-engine/src/limes_policy/ontology/inheritance.py` -- `InheritanceResolver`: given a DataAsset with `derivedFrom` links, compute the strictest secrecy class and FADP category by walking the class hierarchy and comparing severity ranks
- [ ] T021 [US1] Integrate all ontology schemas: update `OntologyStore.load_schema()` to load all six TTL files (limes-core, limes-odrl-profile, limes-endpoints, limes-parties, limes-purposes, limes-provenance) and run OWL-RL inference
- [ ] T022 [US1] Add convenience methods to `OntologyStore`: `list_secrecy_classes()`, `list_purposes()`, `list_deployment_types()`, `get_dimension_values(dimension_name)` for downstream use by classification queries (US6)

**Checkpoint**: User Story 1 complete. Ontology loads, reasons, and answers queries for all seven dimensions.

---

## Phase 4: User Story 2 - Load Profession-Specific Obligation Packs (Priority: P1)

**Goal**: Obligation packs load on top of core ontology, validated against schema, with multi-pack support

**Independent Test**: `pytest tests/unit/test_pack_loader.py tests/unit/test_pack_registry.py` -- all pass

### Tests for User Story 2

- [ ] T023 [P] [US2] Write `services/policy-engine/tests/unit/test_pack_loader.py` -- Tests: load a valid PrivateBank pack.yaml + policies.ttl; verify pack metadata parsed correctly; verify ODRL policies queryable; reject malformed pack (missing secrecyClasses); reject pack referencing nonexistent ontology class
- [ ] T024 [P] [US2] Write `services/policy-engine/tests/unit/test_pack_registry.py` -- Tests: register two packs (PrivateBank + LawFirm); query policies by pack name; detect conflict when two packs define contradictory policies for same operation/class; verify pack unloading does not corrupt other packs

### Implementation for User Story 2

- [ ] T025 [US2] Create `services/policy-engine/src/limes_policy/packs/pack_schema.py` -- Pydantic models: `PackMetadata` (name, version, secrecyClasses, requiredPurposes, retentionRules, auditFields), `PackPolicy` (ODRL policy reference)
- [ ] T026 [US2] Create `services/policy-engine/src/limes_policy/packs/pack_loader.py` -- `PackLoader` class: parse pack.yaml, validate against pack schema, validate ontology references against OntologyStore, load policies.ttl into the ontology graph with pack-namespaced graph context
- [ ] T027 [US2] Create `services/policy-engine/src/limes_policy/packs/pack_registry.py` -- `PackRegistry` class: register/unregister packs, list loaded packs, query policies by pack, detect cross-pack conflicts (most-restrictive-wins precedence)
- [ ] T028 [US2] Create initial obligation pack: `ontology/packs/private-bank/pack.yaml` and `ontology/packs/private-bank/policies.ttl` -- PrivateBank pack with ODRL policies for CID handling, FINMA 08/2024, AMLA screening, SBA cloud risk analysis
- [ ] T029 [P] [US2] Create initial obligation pack: `ontology/packs/law-firm/pack.yaml` and `ontology/packs/law-firm/policies.ttl` -- LawFirm pack with matter segregation, ethical walls, citation verification duty, ten-year retention, client hosting instruction
- [ ] T030 [P] [US2] Create initial obligation pack: `ontology/packs/medical-practice/pack.yaml` and `ontology/packs/medical-practice/policies.ttl` -- MedicalPractice pack with no-egress prohibition, humanReview duty, onPrem-only deployment constraint

**Checkpoint**: User Story 2 complete. Packs load, validate, coexist, and their policies are queryable.

---

## Phase 5: User Story 3 - Evaluate a Policy Decision for a Data Access Request (Priority: P1)

**Goal**: Deterministic allow/deny decisions from the policy engine with duties and reason codes, fail-closed on errors

**Independent Test**: `pytest tests/unit/test_odrl_evaluator.py tests/integration/test_evaluator.py` -- all pass

### Tests for User Story 3

- [ ] T031 [P] [US3] Write `services/policy-engine/tests/unit/test_odrl_evaluator.py` -- Tests: evaluate CID asset + onPrem endpoint -> allow; CID asset + US-controlled endpoint -> deny with PROHIBITION_CID_US_CONTROLLED; LawyerPrivilege asset + draft + ContractDrafting -> allow with duties; missing label -> deny with FAIL_CLOSED_MISSING_CLASSIFICATION
- [ ] T032 [P] [US3] Write `services/policy-engine/tests/unit/test_decision.py` -- Tests: PolicyDecision model serialization; reason code enum completeness; duty list handling
- [ ] T033 [P] [US3] Write `services/policy-engine/tests/integration/test_evaluator.py` -- End-to-end tests: load ontology + PrivateBank pack, evaluate full request, verify decision + duties + audit record written

### Implementation for User Story 3

- [ ] T034 [US3] Create `services/policy-engine/src/limes_policy/policy/request.py` -- `PolicyEvaluationRequest` Pydantic model: data asset labels (all seven dimensions + CID status + deidentified flag + matterId + ethicalWallGroup), operation, target endpoint properties, requesting party, purpose
- [ ] T035 [US3] Create `services/policy-engine/src/limes_policy/policy/decision.py` -- `PolicyDecision` Pydantic model: decision (allow/deny), duties list, reason codes list, policy version, audit record ID. `ReasonCode` enum: PROHIBITION_CID_US_CONTROLLED, FAIL_CLOSED_MISSING_CLASSIFICATION, FAIL_CLOSED_EVALUATION_ERROR, FAIL_CLOSED_RELATIONSHIP_TIMEOUT, ETHICAL_WALL_VIOLATION, UNKNOWN_PURPOSE, PROHIBITED_DEPLOYMENT_TYPE, and others
- [ ] T036 [US3] Create `services/policy-engine/src/limes_policy/policy/odrl_evaluator.py` -- `ODRLEvaluator` class: given a PolicyEvaluationRequest and an OntologyStore with loaded packs, evaluate ODRL permissions/prohibitions/duties via SPARQL queries, return allow/deny with matched rules
- [ ] T037 [US3] Create `services/policy-engine/src/limes_policy/audit/models.py` -- `AuditRecord` Pydantic model aligned with PROV-O AIUsageRecord: request hash, decision, reason codes, policy version, timestamp, data asset URI, operation, endpoint, party, purpose
- [ ] T038 [US3] Create `services/policy-engine/src/limes_policy/audit/logger.py` -- `AuditLogger` class: append-only JSON Lines writer, write AuditRecord, read records by time range or request hash
- [ ] T039 [US3] Create `services/policy-engine/src/limes_policy/policy/evaluator.py` -- `PolicyEvaluator` class: orchestrate evaluation pipeline (validate request -> check relationships -> evaluate ODRL -> collect duties -> write audit -> return decision). Fail closed on any exception with appropriate reason code

**Checkpoint**: User Story 3 complete. Policy engine evaluates requests deterministically with fail-closed behavior and audit logging.

---

## Phase 6: User Story 4 - Compile Human-Readable Policy into OPA/Cedar Form (Priority: P2)

**Goal**: YAML policy sources compile to valid Rego files, version-stamped and audit-logged

**Independent Test**: `pytest tests/unit/test_compiler.py tests/unit/test_yaml_parser.py tests/unit/test_rego_emitter.py` -- all pass

### Tests for User Story 4

- [ ] T040 [P] [US4] Write `services/policy-engine/tests/unit/test_yaml_parser.py` -- Tests: parse valid YAML policy source; reject YAML with missing required fields; reject YAML referencing unknown ontology class
- [ ] T041 [P] [US4] Write `services/policy-engine/tests/unit/test_rego_emitter.py` -- Tests: emit valid Rego from parsed policy; verify Rego syntax by parsing with opa binary; verify deny rule for CID + US-controlled; verify allow rule with duty collection
- [ ] T042 [P] [US4] Write `services/policy-engine/tests/unit/test_cedar_emitter.py` -- Stub tests: Cedar emitter returns NotImplementedError or produces placeholder output for Phase 1
- [ ] T043 [P] [US4] Write `services/policy-engine/tests/unit/test_compiler.py` -- Integration tests for compiler pipeline: YAML -> validate -> emit Rego -> version stamp; verify version monotonicity; verify audit record created

### Implementation for User Story 4

- [ ] T044 [US4] Create `services/policy-engine/src/limes_policy/compiler/yaml_parser.py` -- `YAMLPolicyParser`: parse YAML policy source into intermediate representation (list of PolicyRule objects with action, asset constraints, endpoint constraints, decision, duties)
- [ ] T045 [US4] Create `services/policy-engine/src/limes_policy/compiler/validator.py` -- `PolicyValidator`: validate parsed rules against OntologyStore (check all referenced classes, properties, purposes exist in the loaded ontology)
- [ ] T046 [US4] Create `services/policy-engine/src/limes_policy/compiler/rego_emitter.py` -- `RegoEmitter`: generate Rego package with deny/allow/duties rules from validated intermediate representation. Include default deny rule (fail-closed). Output to file with header comment (source hash, version, timestamp)
- [ ] T047 [US4] Create `services/policy-engine/src/limes_policy/compiler/cedar_emitter.py` -- `CedarEmitter`: stub implementation that raises NotImplementedError with message indicating Cedar is a Phase 2 target
- [ ] T048 [US4] Create `services/policy-engine/src/limes_policy/compiler/compiler.py` -- `PolicyCompiler`: orchestrate parse -> validate -> emit pipeline. Version management (monotonic counter stored in a version file). Audit record on successful compilation
- [ ] T049 [US4] Create human-authored policy source: `ontology/packs/private-bank/policies.yaml` -- YAML definitions for PrivateBank policies: CID transfer prohibition, on-prem summarisation permission, FINMA audit duties
- [ ] T050 [P] [US4] Create human-authored policy source: `ontology/packs/law-firm/policies.yaml` -- YAML definitions for LawFirm policies: privilege-preserving access, citation verification duty, ethical wall reference
- [ ] T051 [US4] Create `services/policy-engine/src/limes_policy/policy/opa_client.py` -- `OPAClient`: wrapper for OPA binary subprocess calls (`opa eval`). Load Rego files, evaluate input document, parse result into allow/deny/duties
- [ ] T052 [US4] Write `services/policy-engine/tests/unit/test_opa_client.py` -- Tests: OPAClient loads compiled Rego, evaluates test input, returns correct decision. Skip if OPA binary not available (pytest.mark.skipif)
- [ ] T053 [US4] Integrate OPA into `PolicyEvaluator`: update `evaluator.py` to check for compiled Rego availability and prefer OPA evaluation over ODRL SPARQL fallback

**Checkpoint**: User Story 4 complete. YAML policies compile to Rego, load into OPA, and integrate with the evaluation pipeline.

---

## Phase 7: User Story 5 - Enforce Ethical Walls via OpenFGA (Priority: P2)

**Goal**: OpenFGA relationship checks integrated into policy evaluation for ethical walls and matter compartments

**Independent Test**: `pytest tests/unit/test_fga_client.py tests/unit/test_walls.py tests/integration/test_fga_integration.py` -- all pass

### Tests for User Story 5

- [ ] T054 [P] [US5] Write `services/policy-engine/tests/unit/test_fga_client.py` -- Tests: create OpenFGA store, write tuples, check relationship, delete tuples. Mock OpenFGA for unit tests
- [ ] T055 [P] [US5] Write `services/policy-engine/tests/unit/test_walls.py` -- Tests: two matter groups walled -> cross-wall access denied; same group -> access allowed; user in two groups, one walled -> denied (fail-closed); wall removed -> access falls through to policy evaluation
- [ ] T056 [P] [US5] Write `services/policy-engine/tests/integration/test_fga_integration.py` -- End-to-end tests with real OpenFGA (skipped if unavailable): full evaluation with ethical wall check + ODRL policy check combined

### Implementation for User Story 5

- [ ] T057 [US5] Create `ontology/fga/model.fga` -- OpenFGA authorization model in DSL format: types `user`, `agent`, `matter_group`, `data_asset`; relations `member` (user/agent -> matter_group), `belongs_to` (data_asset -> matter_group), `walled_from` (matter_group -> matter_group), `can_access` (computed: member of a group not walled from asset's group)
- [ ] T058 [US5] Create `services/policy-engine/src/limes_policy/fga/model.py` -- Python constants and helpers for the OpenFGA model: type names, relation names, tuple builders
- [ ] T059 [US5] Create `services/policy-engine/src/limes_policy/fga/client.py` -- `FGAClient`: wrapper around openfga-sdk. Methods: `create_store()`, `write_model()`, `write_tuples()`, `check(user, relation, object)`, `list_objects()`. Timeout handling with fail-closed behavior
- [ ] T060 [US5] Create `services/policy-engine/src/limes_policy/fga/walls.py` -- `EthicalWallChecker`: given a requesting party and a data asset, check if any ethical wall prevents access. Returns allow/deny with reason code. Handles timeout with FAIL_CLOSED_RELATIONSHIP_TIMEOUT
- [ ] T061 [US5] Integrate OpenFGA into `PolicyEvaluator`: update `evaluator.py` to call `EthicalWallChecker` as the first step in the evaluation pipeline, before ODRL/OPA checks. If ethical wall denies, short-circuit with ETHICAL_WALL_VIOLATION
- [ ] T062 [US5] Create `ontology/fga/tuples-test.json` -- Test fixture: matter groups EW-1, EW-2, EW-3; users Alice (EW-1), Bob (EW-2), Carol (EW-1 + EW-3); walls EW-1<->EW-2, EW-1<->EW-3; data assets in each group

**Checkpoint**: User Story 5 complete. Ethical walls enforced via OpenFGA integrated with the policy evaluation pipeline.

---

## Phase 8: User Story 6 - Classification Requirements Query (Priority: P3)

**Goal**: Ontology answers "what dimensions and labels should classification apply?" for a given context

**Independent Test**: `pytest tests/unit/test_schema.py::test_classification_requirements` -- passes

### Implementation for User Story 6

- [ ] T063 [US6] Add method to `OntologyStore`: `get_classification_requirements(purpose, pack_name)` -> returns required dimensions, valid values per dimension, and pack-specific extra dimensions (matterId, ethicalWallGroup for LawFirm, finmaCriticality for PrivateBank)
- [ ] T064 [US6] Write tests in `services/policy-engine/tests/unit/test_schema.py` -- Tests: query requirements for PortfolioAdvice + PrivateBank pack -> seven core dimensions + CID + FINMA criticality; query for DueDiligenceReview + LawFirm pack -> core + matterId + ethicalWallGroup + clientHostingInstruction

**Checkpoint**: User Story 6 complete. Classification subsystem can query what labels to apply.

---

## Phase 9: User Story 7 - FastAPI Policy Evaluation Endpoint (Priority: P3)

**Goal**: REST API exposes policy evaluation to other Limes services

**Independent Test**: `pytest tests/integration/test_api.py` -- all pass

### Tests for User Story 7

- [ ] T065 [P] [US7] Write `services/policy-engine/tests/integration/test_api.py` -- Tests: POST valid request -> 200 with decision; POST missing field -> 422 with validation error; POST request that triggers deny -> 200 with deny decision and reason codes; verify audit record created per request

### Implementation for User Story 7

- [ ] T066 [US7] Create `services/policy-engine/src/limes_policy/api/schemas.py` -- Pydantic request/response models for the API: `EvaluateRequest` (mirrors PolicyEvaluationRequest), `EvaluateResponse` (mirrors PolicyDecision with audit record ID)
- [ ] T067 [US7] Create `services/policy-engine/src/limes_policy/api/routes.py` -- FastAPI router with `POST /api/v1/policy/evaluate` endpoint. Validates request, calls PolicyEvaluator, returns EvaluateResponse. Catches exceptions and returns structured error responses
- [ ] T068 [US7] Create `services/policy-engine/src/limes_policy/api/middleware.py` -- Request logging middleware: log every request with timestamp, path, status code, duration. Error handling middleware: catch unhandled exceptions, return 500 with structured error body
- [ ] T069 [US7] Create `services/policy-engine/src/limes_policy/api/app.py` -- FastAPI application factory: create app, mount router, add middleware, configure OntologyStore and PolicyEvaluator as app-level dependencies with lifespan events for startup loading

**Checkpoint**: User Story 7 complete. Full REST API available for policy evaluation.

---

## Phase 10: Polish and Cross-Cutting Concerns

**Purpose**: Regression suite, documentation, and cleanup

- [ ] T070 [P] Write `services/policy-engine/tests/regression/test_policy_regression.py` -- Golden-set regression suite: at least 20 policy evaluation scenarios covering all packs, all decision outcomes, all failure modes, all edge cases from spec. Each scenario is a dict with input + expected output, loaded from a JSON fixture
- [ ] T071 [P] Create `services/policy-engine/tests/regression/golden_decisions.json` -- JSON fixture with golden-set policy decisions: CID allow/deny scenarios, privilege scenarios, medical no-egress, ethical wall scenarios, fail-closed scenarios, derived-asset inheritance scenarios
- [ ] T072 [P] Create remaining obligation pack stubs: `ontology/packs/fiduciary/pack.yaml` + `policies.ttl`, `ontology/packs/sme-retail/pack.yaml` + `policies.ttl` -- Minimal valid packs with placeholder policies to demonstrate extensibility
- [ ] T073 Add CLI entry point in `services/policy-engine/src/limes_policy/__main__.py` -- `python -m limes_policy compile` (run compiler on all packs) and `python -m limes_policy serve` (start FastAPI server)
- [ ] T074 [P] Add type hints and docstrings to all public interfaces across the package
- [ ] T075 [P] Verify all fail-closed paths: review every exception handler and timeout path in evaluator.py, opa_client.py, fga/client.py, and api/routes.py to confirm they return deny with explicit reason codes
- [ ] T076 Run full test suite (`pytest services/policy-engine/tests/ -v --tb=short`) and verify 100% of tests pass with no warnings

---

## Dependencies and Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies -- can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion -- BLOCKS all user stories
- **User Story 1 (Phase 3)**: Depends on Phase 2; co-developed with Phase 2 tasks
- **User Story 2 (Phase 4)**: Depends on Phase 3 (ontology must load before packs can validate against it)
- **User Story 3 (Phase 5)**: Depends on Phase 4 (packs must load before evaluation can query policies)
- **User Story 4 (Phase 6)**: Depends on Phase 5 (evaluator must exist before OPA can be integrated into it); can start compilation tasks T044-T050 in parallel with Phase 5
- **User Story 5 (Phase 7)**: Depends on Phase 5 (evaluator must exist before OpenFGA can be integrated); can start FGA model and client tasks T057-T060 in parallel with Phase 5
- **User Story 6 (Phase 8)**: Depends on Phase 4 (packs must be loaded to query classification requirements)
- **User Story 7 (Phase 9)**: Depends on Phase 5 (PolicyEvaluator must exist to be called from the API)
- **Polish (Phase 10)**: Depends on all user stories being complete

### Within Each User Story

- Tests MUST be written and FAIL before implementation
- Models/schemas before logic
- Core logic before integration
- Integration before end-to-end tests

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel (T002, T003, T004, T005)
- All Foundational ontology schema files (T008-T013) marked [P] can be authored in parallel
- Tests for each user story marked [P] can be written in parallel within that phase
- User Stories 4 and 5 can start their standalone components (compiler, FGA model) in parallel with each other, once Phase 5 evaluator exists
- User Stories 6 and 7 can run in parallel with each other, once their dependencies are met
- All Polish tasks marked [P] can run in parallel

### Parallel Example: Foundational Phase

```
# These TTL schema files can be authored simultaneously:
T008: ontology/schemas/limes-core.ttl
T009: ontology/schemas/limes-odrl-profile.ttl (P)
T010: ontology/schemas/limes-endpoints.ttl (P)
T011: ontology/schemas/limes-parties.ttl (P)
T012: ontology/schemas/limes-purposes.ttl (P)
T013: ontology/schemas/limes-provenance.ttl (P)
```

---

## Implementation Strategy

### MVP First (User Stories 1-3 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational ontology schema + RDFLib infrastructure
3. Complete Phase 3: US1 -- ontology loads with reasoning
4. Complete Phase 4: US2 -- packs load and validate
5. Complete Phase 5: US3 -- policy evaluation works
6. **STOP AND VALIDATE**: The system can load an ontology, load packs, and evaluate policy decisions with fail-closed behavior. This is a functional MVP.

### Incremental Delivery

1. Setup + Foundational -> schema loads
2. + US1 -> reasoning works
3. + US2 -> packs load -> Demo: "load banking pack, show policies"
4. + US3 -> evaluation works -> Demo: "submit request, get allow/deny with duties"
5. + US4 -> compilation works -> Demo: "compile YAML to Rego, evaluate via OPA"
6. + US5 -> ethical walls -> Demo: "ethical wall blocks cross-matter access"
7. + US6 + US7 -> API + classification query -> Demo: "call REST API, get decision"
8. Polish -> regression suite green -> Feature complete

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- OPA binary must be installed separately; tests skip gracefully if absent
- OpenFGA must be running (Docker or binary) for integration tests; unit tests use mocks
- Total tasks: 76
- Commit after each task or logical group
- Stop at any checkpoint to validate independently
