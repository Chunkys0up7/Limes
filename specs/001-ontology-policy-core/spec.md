# Feature Specification: Ontology and Policy Core

**Feature Branch**: `001-ontology-policy-core`

**Created**: 2026-08-26

**Status**: Draft

## User Scenarios & Testing

### User Story 1 - Define Ontology Schema with Core Dimensions (Priority: P1)

A platform engineer defines the foundational ontology schema covering the seven orthogonal dimensions (secrecy, privacy, privilege, profiling risk, transfer status, supervisory criticality, and purpose) as RDF/OWL classes and properties. The schema reuses W3C DPV, ODRL 2.2, PROV-O, FIBO, and Gaia-X vocabularies and is loadable into an RDF store with OWL-RL reasoning. Once loaded, downstream systems (classification, leak guard, routing) can query the ontology to determine the applicable constraints for any data asset.

**Why this priority**: The ontology is the single source of truth for every other subsystem. Without the schema, no policy can be evaluated, no obligation pack loaded, and no boundary decision made. This is the absolute foundation of the Limes control plane.

**Independent Test**: Load the ontology schema into an in-memory RDFLib graph, instantiate a `DataAsset` with all seven dimensions populated, and verify that SPARQL queries return the correct dimension values. Run OWL-RL inference and confirm that subclass relationships (e.g., `LawyerPrivilege` is a `Art321ProfessionalSecret`) are materialized.

**Acceptance Scenarios**:

1. **Given** the Limes ontology TTL file is loaded into an RDFLib graph with OWL-RL reasoning, **When** a `DataAsset` is created with `hasSecrecyClass Art47BankingSecret`, `hasFADPCategory sensitivePersonalData`, `hasPrivilegeStatus none`, `profilingFlag highRisk`, `hasCrossBorderStatus inCH`, `hasFINMACriticality critical`, and `hasPurpose PortfolioAdvice`, **Then** SPARQL queries return exactly those seven dimension values and the reasoner infers that `Art47BankingSecret` is a subclass of `SecrecyClass`.
2. **Given** the ontology schema is loaded, **When** a `DataAsset` is created with `hasSecrecyClass LawyerPrivilege`, **Then** the reasoner infers that this asset also satisfies `hasSecrecyClass Art321ProfessionalSecret` via the class hierarchy.
3. **Given** the ontology schema is loaded, **When** a `ModelEndpoint` is created with `hasDeploymentType frontierAPI`, `hasJurisdiction US`, and `isUSControlledEntity true`, **Then** SPARQL queries confirm all three properties and the endpoint is queryable by deployment type.

---

### User Story 2 - Load Profession-Specific Obligation Packs (Priority: P1)

A tenant administrator loads a profession-specific obligation pack (e.g., PrivateBank, LawFirm, MedicalPractice) on top of the core ontology. The pack bundles ODRL policies, required purposes, mandatory audit fields, retention rules, and profession-specific duties. Multiple packs can coexist in a multi-tenant deployment. The system validates pack schema correctness on load and rejects malformed packs.

**Why this priority**: Obligation packs are the mechanism that turns the generic ontology into profession-specific enforcement. Without them, the system cannot differentiate between banking secrecy and medical secrecy requirements. This is co-equal with the schema as a P1 because the ontology without packs has no practical enforcement value.

**Independent Test**: Load the core ontology, then load the PrivateBank pack. Verify that the pack's ODRL policies are queryable, that the pack's required purposes (PortfolioAdvice, AMLScreening, ClientReporting) are registered, and that the pack's retention and audit rules are accessible. Then load the LawFirm pack alongside it and verify both coexist without conflict.

**Acceptance Scenarios**:

1. **Given** the core ontology is loaded, **When** the PrivateBank obligation pack is loaded, **Then** the system registers ODRL policies for CID handling, FINMA 08/2024 inventory requirements, AMLA screening duties, and SBA cloud risk analysis rules, and all are queryable by pack name.
2. **Given** the core ontology is loaded, **When** a malformed obligation pack (missing required `secrecyClasses` field) is loaded, **Then** the system raises a validation error with a message identifying the missing field and does not alter the existing ontology state.
3. **Given** both the PrivateBank and LawFirm packs are loaded, **When** querying policies by pack, **Then** each pack's policies are returned independently and there are no cross-pack conflicts in the policy graph.

---

### User Story 3 - Evaluate a Policy Decision for a Data Access Request (Priority: P1)

A requesting system (e.g., routing layer, agent runtime) submits a policy evaluation request containing a data asset's ontology labels, the requested operation, the target model endpoint, the requesting party, and the purpose. The policy engine evaluates all applicable ODRL permissions, prohibitions, and duties from the loaded ontology and obligation packs, and returns a deterministic allow/deny decision with the list of applicable duties. If the evaluation cannot complete (missing labels, ambiguous policy), the system fails closed with an explicit denial and reason code.

**Why this priority**: Policy evaluation is the core runtime function of Layer 1. Every boundary decision in the Limes architecture depends on this. Without deterministic allow/deny at the policy layer, no downstream enforcement is possible.

**Independent Test**: Construct a policy evaluation request for a CID-bearing `DataAsset` under `Art47BankingSecret` targeting a `frontierAPI` endpoint controlled by a US entity, with purpose `PortfolioAdvice`. Verify the decision is `deny` with reason code referencing the prohibition on transferring CID to US-controlled entities. Then repeat with `deidentified = true` and verify the decision is `allow` with duty `auditRecord`.

**Acceptance Scenarios**:

1. **Given** the PrivateBank pack is loaded and a `DataAsset` has `hasSecrecyClass Art47BankingSecret` and `hasCIDStatus CID`, **When** a policy evaluation is requested for operation `summarise` targeting a `ModelEndpoint` with `deploymentType onPrem` and `hasJurisdiction CH`, **Then** the decision is `allow` with duties `[auditRecord]`.
2. **Given** the same asset, **When** a policy evaluation is requested for operation `transfer` targeting a `ModelEndpoint` with `isUSControlledEntity true` and `asset.deidentified false`, **Then** the decision is `deny` with reason code `PROHIBITION_CID_US_CONTROLLED` and the deny is logged.
3. **Given** the LawFirm pack is loaded and a `DataAsset` has `hasSecrecyClass LawyerPrivilege` and `retentionMinimum 10y`, **When** a policy evaluation is requested for operation `draft` with purpose `ContractDrafting`, **Then** the decision is `allow` with duties `[auditRecord, citationVerification, retentionEnforce]`.
4. **Given** an evaluation request with a missing `hasFADPCategory` label on the asset, **When** the policy engine evaluates, **Then** the decision is `deny` with reason code `FAIL_CLOSED_MISSING_CLASSIFICATION` per Constitution Principle III.

---

### User Story 4 - Compile Human-Readable Policy into OPA/Cedar Form (Priority: P2)

A policy author writes or updates a policy rule in a structured human-readable format (YAML with natural-language descriptions and ODRL semantics). The policy compiler validates the rule against the ontology schema, translates it into both OPA Rego and Cedar policy language, and stores the compiled artifacts alongside the source. The compiled policies are version-stamped and the compilation is recorded in the audit trail. Compiled Rego/Cedar policies can be loaded directly by the OPA/Cedar runtime for sub-millisecond evaluation.

**Why this priority**: While policy evaluation (US3) can initially work against ODRL directly via RDFLib queries, compiled OPA/Cedar policies are essential for production-grade latency and for integration with industry-standard policy engines. This is P2 because the system is functional (if slower) without compilation.

**Independent Test**: Write a YAML policy rule that prohibits transferring CID to US-controlled endpoints. Compile it and verify that valid Rego and Cedar files are produced. Load the Rego into OPA and the Cedar into a Cedar evaluator, submit the same test request as US3, and confirm the decision matches.

**Acceptance Scenarios**:

1. **Given** a YAML policy source file defining a prohibition on CID transfer to US-controlled endpoints, **When** the compiler is invoked, **Then** it produces a valid `.rego` file and a valid `.cedar` file, both of which parse without errors in their respective runtimes.
2. **Given** a compiled Rego policy loaded into OPA, **When** the same evaluation request from US3 Scenario 2 is submitted, **Then** OPA returns `deny` with the same reason code.
3. **Given** a YAML policy source referencing an ontology class that does not exist (e.g., `hasFictionalClass`), **When** the compiler is invoked, **Then** it raises a validation error identifying the unknown class and does not produce output files.
4. **Given** a successful compilation, **When** the compiler finishes, **Then** the compiled artifacts are version-stamped with a monotonically increasing version number, and an audit record is created linking source hash, compiled hashes, compiler version, and timestamp.

---

### User Story 5 - Enforce Ethical Walls via OpenFGA (Priority: P2)

A law firm administrator defines ethical walls between matter groups to prevent conflicts of interest. An OpenFGA authorization model enforces these walls: users and agents are assigned to matter groups, and access to a data asset is denied if the requesting party belongs to a matter group that is walled off from the asset's matter group. The policy engine integrates OpenFGA relationship checks into its evaluation pipeline so that both attribute-based (ODRL/OPA/Cedar) and relationship-based (OpenFGA) controls are evaluated together for every access request.

**Why this priority**: Ethical walls and matter compartments are critical for law firms and banking (Chinese walls), but the core policy engine (US3) is functional without relationship-based controls. This is P2 because it extends rather than enables the core policy evaluation.

**Independent Test**: Create an OpenFGA model with two matter groups (EW-1, EW-2) that are walled from each other. Assign user Alice to EW-1 and user Bob to EW-2. Create a data asset in matter group EW-1. Verify that Alice can access the asset and Bob cannot. Then assign agent Agent-X to EW-1 and verify it can access the asset.

**Acceptance Scenarios**:

1. **Given** an OpenFGA model with matter groups EW-1 and EW-2 defined as mutually walled, and user Alice assigned to EW-1, **When** Alice requests access to a data asset in matter group EW-1, **Then** the combined policy evaluation (ODRL + OpenFGA) returns `allow`.
2. **Given** the same model, and user Bob assigned to EW-2, **When** Bob requests access to the same data asset in matter group EW-1, **Then** the combined policy evaluation returns `deny` with reason code `ETHICAL_WALL_VIOLATION`.
3. **Given** user Carol is assigned to both EW-1 and EW-3, and EW-3 is walled from EW-1, **When** Carol requests access to an asset in EW-1, **Then** the system denies access because any wall relationship between Carol's groups and the asset's group triggers denial (fail-closed).
4. **Given** an ethical wall is removed between EW-1 and EW-2 by an administrator, **When** Bob (in EW-2) requests access to an asset in EW-1, **Then** the relationship check passes and the decision falls through to ODRL/OPA policy evaluation for the final allow/deny.

---

### User Story 6 - Query Ontology for Data Asset Classification Requirements (Priority: P3)

A classification service queries the ontology to determine which dimensions and labels are applicable to a given data context (profession, purpose, data type). The ontology returns the full set of required classification dimensions, valid values per dimension, and any pack-specific classification rules. This enables the classification subsystem (Layer 2) to know what labels to apply without hardcoding profession-specific logic.

**Why this priority**: This is the integration surface between Layer 1 and Layer 2. It is P3 because Layer 2 is a separate Phase 1 feature, and this story defines the query contract rather than implementing classification itself.

**Independent Test**: With the PrivateBank pack loaded, query the ontology for classification requirements for a `PortfolioAdvice` purpose. Verify the response includes all seven core dimensions plus pack-specific requirements (FINMA criticality, CID status). Repeat with the LawFirm pack for `DueDiligenceReview` and confirm matter-specific dimensions (matterId, ethicalWallGroup) appear.

**Acceptance Scenarios**:

1. **Given** the PrivateBank pack is loaded, **When** the classification requirements are queried for purpose `PortfolioAdvice`, **Then** the response includes dimensions `secrecyClass`, `fadpCategory`, `cidStatus`, `finmaCriticality`, `privilegeStatus`, `profilingFlag`, `transferStatus`, and `purpose`, each with their valid value enumerations.
2. **Given** the LawFirm pack is loaded, **When** the classification requirements are queried for purpose `DueDiligenceReview`, **Then** the response additionally includes `matterId`, `ethicalWallGroup`, and `clientHostingInstruction` as required dimensions.

---

### User Story 7 - Expose Policy Evaluation via FastAPI Endpoint (Priority: P3)

An internal service calls a REST API endpoint to evaluate a policy decision. The endpoint accepts a JSON request body describing the data asset labels, operation, target endpoint, requesting party, and purpose. It returns a JSON response with the decision (allow/deny), applicable duties, reason codes, and a reference to the audit record. The endpoint enforces request validation, returns structured errors for malformed requests, and logs every evaluation.

**Why this priority**: A REST API surface makes the policy engine consumable by all other Limes subsystems and by external integrations. It is P3 because the core policy evaluation logic (US3) works as a Python library first; the API is a delivery mechanism.

**Independent Test**: Start the FastAPI service, POST a valid policy evaluation request, and verify the response contains the expected decision. POST a malformed request (missing required field) and verify a 422 response with field-level validation errors. Verify the evaluation is logged.

**Acceptance Scenarios**:

1. **Given** the policy engine is running with the PrivateBank pack loaded, **When** a POST request is sent to `/api/v1/policy/evaluate` with a valid evaluation payload, **Then** the response status is 200, the body contains `decision`, `duties`, `reasonCodes`, and `auditRecordId`, and the decision matches the expected outcome from US3.
2. **Given** a POST request with a missing `operation` field, **When** sent to the evaluate endpoint, **Then** the response status is 422 with a validation error identifying the missing field.
3. **Given** a valid evaluation request, **When** the endpoint processes it, **Then** the evaluation is recorded in the audit log with request hash, decision, timestamp, and policy version.

---

### Edge Cases

- What happens when two obligation packs define contradictory policies for the same operation on the same secrecy class? The system must detect the conflict at pack-load time and reject the second pack with an explicit conflict report, or apply a documented precedence rule (most restrictive wins).
- How does the system handle a `DataAsset` that has been derived from multiple source assets with different secrecy classes? The strictest class must propagate per the ontology's `derivedFrom` inheritance rule.
- What happens when an OpenFGA relationship check times out during a combined evaluation? The system must fail closed (deny) with reason code `FAIL_CLOSED_RELATIONSHIP_TIMEOUT` per Constitution Principle III.
- What happens when the OPA/Cedar compiled policy version is older than the current ODRL source? The system must detect the version mismatch and either recompile or fail closed, never silently evaluate against stale policy.
- How does the system handle ontology schema migrations when packs reference deprecated classes? The pack loader must validate against the current schema version and report deprecated references as warnings (or errors if the class has been removed).
- What happens when a policy evaluation request specifies a purpose not recognized by any loaded pack? The system must fail closed with reason code `UNKNOWN_PURPOSE`.

## Requirements

### Functional Requirements

- **FR-001**: System MUST load and validate the core ontology schema (TTL/JSON-LD) into an RDF store with OWL-RL reasoning enabled, covering all seven orthogonal dimensions: secrecy, privacy, privilege, profiling risk, transfer status, supervisory criticality, and purpose.
- **FR-002**: System MUST support loading multiple obligation packs concurrently, each validated against the core ontology schema, with pack-level isolation so that loading or unloading one pack does not corrupt another.
- **FR-003**: System MUST evaluate policy decisions deterministically for any combination of data asset labels, operation, target endpoint, requesting party, and purpose, returning an allow/deny decision with applicable duties and machine-readable reason codes.
- **FR-004**: System MUST fail closed (deny with explicit reason code) when classification labels are missing, policy evaluation encounters an error, or a required relationship check is unavailable, per Constitution Principle III.
- **FR-005**: System MUST compile human-authored YAML policy rules into valid OPA Rego and Cedar policy files, with schema validation against the ontology before compilation.
- **FR-006**: System MUST integrate OpenFGA relationship checks into the policy evaluation pipeline to support ethical walls, matter compartments, and similar relationship-based access controls.
- **FR-007**: System MUST version-stamp every compiled policy artifact and every obligation pack with a monotonically increasing version, and record compilation and load events in the audit trail.
- **FR-008**: System MUST expose a FastAPI endpoint (`POST /api/v1/policy/evaluate`) that accepts JSON evaluation requests and returns structured JSON decisions, with request validation and structured error responses.
- **FR-009**: System MUST enforce secrecy class inheritance through the ontology hierarchy, so that a `DataAsset` with `hasSecrecyClass LawyerPrivilege` is automatically recognized as having `Art321ProfessionalSecret` via OWL-RL reasoning.
- **FR-010**: System MUST propagate the strictest secrecy class and data category from source assets to derived assets via the `derivedFrom` PROV-O relationship.
- **FR-011**: System MUST log every policy evaluation (request, decision, reason codes, policy version, timestamp) to an append-only audit store, producing records compatible with PROV-O `AIUsageRecord` structure.
- **FR-012**: System MUST detect and report conflicts when multiple obligation packs define contradictory policies for the same operation/secrecy-class/endpoint combination, applying a documented most-restrictive-wins precedence rule.

### Key Entities

- **DataAsset**: A data item classified along seven orthogonal dimensions. Key properties: `hasSecrecyClass`, `hasCIDStatus`, `hasFADPCategory`, `hasFINMACriticality`, `hasPrivilegeStatus`, `profilingFlag`, `hasCrossBorderStatus`, `hasPurpose`, `matterId`, `ethicalWallGroup`, `derivedFrom`, `deidentified`, `retentionMinimum`.
- **SecrecyClass**: A hierarchical taxonomy of Swiss criminal-law and regulatory secrecy obligations. Root class with subclasses: `Art47BankingSecret`, `Art321ProfessionalSecret` (with sub-subclasses `LawyerPrivilege`, `MedicalSecret`, etc.), `Art162BusinessSecret`, `Art273TradeSecret`, and others per Section 4.2 of the proposal.
- **ObligationPack**: A profession-specific bundle of ODRL policies, required purposes, mandatory audit fields, retention rules, and disclosure duties. Each pack targets one or more secrecy classes and defines the rules that turn generic ontology enforcement into profession-specific compliance.
- **ModelEndpoint**: A description of a model deployment target. Key properties: `hasDeploymentType` (onPrem, swissSovereignCloud, hyperscalerCHRegion, frontierAPI), `hasJurisdiction`, `isUSControlledEntity`, `hasZeroRetention`, `hasConfidentialComputing`.
- **PolicyRule**: An individual permission, prohibition, or duty expressed in ODRL 2.2 semantics. Compiled to Rego and Cedar for deterministic enforcement. Has a version, a source hash, and references to the ontology classes it constrains.
- **EthicalWallGroup**: A relationship-based access control boundary enforced via OpenFGA. Parties (users, agents) are assigned to groups, and walls between groups prevent cross-group access to data assets.
- **PolicyEvaluationRequest**: The input to the policy engine: data asset labels, requested operation, target endpoint, requesting party, and purpose.
- **PolicyDecision**: The output of the policy engine: allow/deny, list of applicable duties, reason codes, policy version used, and audit record reference.
- **Party**: An actor in the system (user, agent, service) with jurisdiction, role, and group memberships. Aligned with FIBO and DPV entity concepts.
- **Purpose**: A controlled vocabulary of processing purposes aligned with DPV (e.g., `PortfolioAdvice`, `AMLScreening`, `ContractDrafting`, `ClinicalDocumentation`).

## Success Criteria

### Measurable Outcomes

- **SC-001**: The ontology schema loads and passes OWL-RL reasoning within 2 seconds for the core schema plus any single obligation pack, validated by a pytest benchmark test.
- **SC-002**: Policy evaluation for a single data-access request completes in under 50ms (p95) when using compiled OPA/Rego policies, measured by a load test with 1000 sequential evaluations.
- **SC-003**: 100% of policy evaluations that encounter missing classification labels, evaluation errors, or relationship-check failures result in a `deny` decision with an explicit reason code (fail-closed guarantee), validated by a dedicated test suite of at least 20 failure-mode scenarios.
- **SC-004**: The policy compiler produces valid Rego and Cedar output for 100% of well-formed YAML policy inputs, validated by parsing the output in OPA and Cedar runtimes within the test suite.
- **SC-005**: All seven core ontology dimensions are independently queryable via SPARQL and each dimension's value set is validated against the schema, with a test covering every dimension and every valid value.
- **SC-006**: OpenFGA ethical-wall checks integrate with the policy evaluation pipeline and correctly deny cross-wall access in 100% of test scenarios, with at least 10 distinct wall configurations tested.
- **SC-007**: Every policy evaluation produces an audit record with all required fields (request hash, decision, reason codes, policy version, timestamp), validated by inspecting audit output after each test evaluation.

## Assumptions

- Python 3.11+ is the implementation language for all Layer 1 components.
- RDFLib with the owlrl plugin is the initial RDF store and reasoner; migration to Oxigraph or Jena Fuseki is a future optimization, not a Phase 1 requirement.
- OPA is the primary compiled-policy runtime; Cedar support is a secondary target that may follow OPA implementation.
- OpenFGA is run as a local in-process or sidecar service for development and testing; production deployment topology is out of scope for this feature.
- The audit store for this feature is an append-only local file or SQLite database; integration with the full Audit and Provenance subsystem (Layer 5) is a separate Phase 1 feature.
- FastAPI is used for the REST API surface; authentication and authorization of API callers is handled by an upstream gateway and is out of scope for this feature.
- Obligation packs are authored as static files (TTL + YAML); a UI for pack authoring is out of scope.
- The ontology namespace is `limes:` with a base URI to be determined; the schema is authored in Turtle (TTL) format.
- Inter-service communication within Limes uses direct Python imports during Phase 1; gRPC or message-based integration is a Phase 2 concern.
