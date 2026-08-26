# Feature Specification: Audit and Trace Spine

**Feature Branch**: `003-audit-trace-spine`

**Created**: 2026-08-26

**Status**: Draft

**Input**: Layer 5 of the Limes reference architecture -- immutable, regulator-grade provenance and audit records for every consequential AI action in secrecy-bound workflows.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Record a Complete AI Action Trace with PROV-O Lineage (Priority: P1)

A Limes-powered AI action completes (e.g., a copilot summarizes a client portfolio). The audit subsystem captures the full trace: input data classifications, policy version evaluated, route decision, model endpoint used, approval chain, output disposition, and all intermediate steps. The trace is modeled as a PROV-O provenance graph linking entities, activities, and agents, and is persisted as an immutable record.

**Why this priority**: Without trace capture, no downstream audit, export, or integrity feature has data to operate on. This is the foundational write path that every other story depends on.

**Independent Test**: Submit a synthetic AI action through the audit API and verify that a complete AuditRecord with linked TraceSpans and a PROV-O ProvenanceGraph is persisted to both PostgreSQL and immudb. Retrieve it by run ID and confirm all required fields are present.

**Acceptance Scenarios**:

1. **Given** a completed AI action with policy evaluation, route selection, and output generation, **When** the action completes, **Then** the system persists an AuditRecord containing: run ID, timestamp, policy version, data classifications, endpoint jurisdiction, route decision rationale, approval chain, and output hash.
2. **Given** a multi-step agent workflow with three tool invocations, **When** the workflow completes, **Then** the system persists one TraceSpan per step linked to the parent AuditRecord, each with OpenTelemetry trace and span IDs.
3. **Given** an AI action trace, **When** it is persisted, **Then** a PROV-O ProvenanceGraph is generated linking prov:Entity (data assets), prov:Activity (processing steps), and prov:Agent (model, user, policy engine) nodes with wasGeneratedBy, used, wasAssociatedWith, and wasDerivedFrom edges.
4. **Given** a Langfuse-instrumented prompt call, **When** the call completes, **Then** the trace includes the Langfuse trace ID, prompt name, prompt version, model ID, token counts, and latency.

---

### User Story 2 - Export Audit Records in Regulator-Ready Format (Priority: P2)

A compliance officer needs to produce audit evidence for a FINMA examination or a professional-bar inquiry. They request an export for a specific client, matter, or time range. The system produces a self-contained ExportBundle containing structured audit records, provenance graphs serialized as PROV-O JSON-LD, integrity proofs, and human-readable summaries. The export format aligns with FINMA Guidance 08/2024 record-keeping expectations.

**Why this priority**: Regulatory export is the primary external-facing deliverable of the audit system. Without it, the stored records have no compliance utility.

**Independent Test**: Create several audit records via the API, request an export for a date range, and verify the returned ExportBundle contains valid PROV-O JSON-LD, integrity hashes, a manifest, and a human-readable summary PDF placeholder.

**Acceptance Scenarios**:

1. **Given** 50 audit records spanning a two-week period for client "Acme AG", **When** a compliance officer requests an export filtered by client ID and date range, **Then** the system produces an ExportBundle containing all matching records, a PROV-O JSON-LD graph, and an integrity manifest with per-record SHA-256 hashes.
2. **Given** an ExportBundle, **When** a regulator or auditor opens it, **Then** each record includes: action type, timestamp (UTC), policy version, data classifications applied, endpoint jurisdiction, route decision, approval chain, and output disposition.
3. **Given** an export request, **When** the export completes, **Then** the ExportBundle includes a cryptographic root hash over all included records that can be independently verified against immudb.

---

### User Story 3 - Query Audit Trail by Client, Matter, or Time Range (Priority: P2)

An internal reviewer, risk officer, or authorized administrator queries the audit trail to investigate what AI actions were performed for a specific client, matter, user, or time window. The system returns paginated results with filtering, sorting, and drill-down to individual trace details.

**Why this priority**: Day-to-day operational use of the audit system depends on efficient querying. Shares P2 with exports because both are critical consumers of the stored records.

**Independent Test**: Populate the audit store with 1000 records across 10 clients and 5 time periods. Execute queries by client ID, matter ID, time range, and action type. Verify correct filtering, pagination, and sub-200ms response times.

**Acceptance Scenarios**:

1. **Given** a populated audit store, **When** a reviewer queries by client ID "client-123", **Then** the system returns only records associated with that client, paginated at 50 records per page, sorted by timestamp descending.
2. **Given** a query with filters for matter ID, action type, and date range, **When** executed, **Then** the system returns the intersection of all filters with correct result counts.
3. **Given** a query result, **When** the reviewer selects an individual record, **Then** the system returns the full AuditRecord with linked TraceSpans and the PROV-O ProvenanceGraph.

---

### User Story 4 - Verify Tamper-Evidence of Stored Records (Priority: P3)

A security auditor or automated integrity-check process verifies that stored audit records have not been altered since creation. The system performs cryptographic verification against immudb's tamper-evident store and reports whether each record's integrity holds.

**Why this priority**: Tamper-evidence is a regulatory expectation but verification is less frequently invoked than write/query/export paths. It must exist for compliance but is exercised periodically, not per-request.

**Independent Test**: Write 100 records to the audit store, run the integrity verification endpoint, and confirm all records pass. Then simulate a tampered record (modified outside immudb) and confirm the verification detects and reports the discrepancy.

**Acceptance Scenarios**:

1. **Given** 100 audit records stored in immudb, **When** an integrity verification is requested for a date range, **Then** the system verifies each record's hash against immudb's Merkle proof and returns a verification report with pass/fail per record.
2. **Given** a record whose PostgreSQL copy has been modified outside the audit API, **When** integrity verification runs, **Then** the system flags the record as tampered, reports the discrepancy, and logs a security incident.
3. **Given** a single record ID, **When** point verification is requested, **Then** the system returns the immudb inclusion proof and the verification result within 100ms.

---

### User Story 5 - Apply Legal Hold to Prevent Record Deletion (Priority: P3)

A legal or compliance officer applies a legal hold to a set of audit records (by client, matter, date range, or explicit record IDs). Held records are exempt from any retention-based deletion and cannot be purged until the hold is released by an authorized user.

**Why this priority**: Legal holds are essential for litigation and regulatory proceedings but are an infrequent administrative action layered on top of the core audit store.

**Independent Test**: Create records, apply a legal hold by matter ID, attempt deletion of held records (confirm rejection), release the hold, then confirm records return to normal retention policy.

**Acceptance Scenarios**:

1. **Given** audit records for matter "M-2026-0042", **When** a compliance officer applies a legal hold specifying matter ID "M-2026-0042", **Then** a LegalHold entity is created linking the hold to all matching records, and the hold is logged as an audit event itself.
2. **Given** records under legal hold, **When** a retention policy attempts to purge records older than the retention window, **Then** the system skips all held records and logs that they were retained due to hold ID.
3. **Given** an active legal hold, **When** an authorized user releases the hold, **Then** the system marks the hold as released with timestamp and releasing user, and held records return to standard retention evaluation.
4. **Given** a non-authorized user, **When** they attempt to create or release a legal hold, **Then** the system denies the action with an authorization error.

---

### User Story 6 - Capture Version Lineage for Prompts, Models, Policies, and Workflows (Priority: P2)

Every audit record must include version identifiers for every artifact that influenced the AI action: the prompt template version, model version, policy version, workflow definition version, and dataset version (if retrieval was involved). This enables precise reproducibility analysis and regression investigation.

**Why this priority**: Version lineage is a cross-cutting concern required by Constitution Principle VI (Provenance by Default) and is essential for the eval and hill-climbing loop. Without it, audit records lack the specificity needed for root-cause analysis.

**Independent Test**: Execute an AI action where the prompt, model, and policy each have known version identifiers. Verify the resulting AuditRecord's PolicySnapshot contains all version references and that they match the versions active at execution time.

**Acceptance Scenarios**:

1. **Given** an AI action using prompt "summarize-portfolio" v3, model "mistral-7b-swiss" v2.1, and policy "banking-cid" v1.4, **When** the action completes, **Then** the AuditRecord includes a PolicySnapshot with all three version identifiers plus the workflow definition version.
2. **Given** a policy change from v1.4 to v1.5 between two consecutive runs, **When** both runs are queried, **Then** each shows its respective policy version and the delta is identifiable.
3. **Given** a Langfuse-traced prompt, **When** the trace is recorded, **Then** the prompt version, prompt name, and Langfuse generation ID are stored in the AuditRecord and linked in the ProvenanceGraph.

---

### Edge Cases

- What happens when the audit write path fails (immudb or PostgreSQL unavailable)? The system MUST fail the parent AI action (fail-closed per Constitution Principle III) rather than silently dropping the audit record.
- What happens when a trace contains PII or CID that should not appear in audit logs? The audit subsystem MUST apply the same leak-guard classifications as the parent workflow, storing redacted versions where required.
- How does the system handle clock skew across distributed services? All timestamps MUST use UTC with microsecond precision sourced from a monotonic clock where available, with NTP sync requirements documented.
- What happens when an export request matches zero records? The system returns an empty ExportBundle with a manifest indicating zero matches, not an error.
- How does the system handle concurrent legal holds on the same records? Multiple holds may apply to the same record; the record is retained until ALL holds are released.
- What happens when immudb is available but PostgreSQL is not (or vice versa)? The system queues the write to the unavailable store and retries with exponential backoff, but the AI action is blocked until both stores confirm receipt.
- What happens when an audit record references a prompt or policy version that has since been deleted? The PolicySnapshot stores a frozen copy of version metadata at write time, so deletions of upstream artifacts do not affect historical records.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST create an immutable AuditRecord for every consequential AI action, containing at minimum: run ID, timestamp (UTC), action type, initiating user, client/matter context, data classifications applied, policy version, route decision, endpoint jurisdiction, approval chain, and output hash.
- **FR-002**: The system MUST persist each AuditRecord to both PostgreSQL (for queryability) and immudb (for tamper-evidence), and MUST NOT confirm the action as complete until both writes succeed.
- **FR-003**: The system MUST model provenance using W3C PROV-O, generating prov:Entity, prov:Activity, and prov:Agent nodes with standard PROV-O relations (wasGeneratedBy, used, wasAssociatedWith, wasDerivedFrom, wasInformedBy) for each trace.
- **FR-004**: The system MUST capture OpenTelemetry-compatible trace and span IDs for every TraceSpan, enabling correlation with distributed tracing infrastructure.
- **FR-005**: The system MUST integrate with Langfuse to capture prompt lineage: prompt name, prompt version, model ID, generation ID, token counts (input/output), and latency for every LLM call within a traced action.
- **FR-006**: The system MUST support regulator-ready exports as self-contained ExportBundles containing PROV-O JSON-LD serialization, per-record integrity hashes, an integrity manifest, and human-readable record summaries, aligned with FINMA Guidance 08/2024.
- **FR-007**: The system MUST support paginated queries over audit records with filters for client ID, matter ID, user ID, action type, date range, and policy version, with sub-200ms p95 latency for result pages.
- **FR-008**: The system MUST support tamper-evidence verification by comparing PostgreSQL records against immudb Merkle proofs, reporting pass/fail per record with discrepancy details.
- **FR-009**: The system MUST support legal holds that prevent retention-based deletion of specified records, with holds identifiable by client, matter, date range, or explicit record IDs, and with hold creation/release logged as audit events.
- **FR-010**: The system MUST stamp every AuditRecord with a PolicySnapshot capturing frozen version identifiers for the prompt template, model, policy ruleset, workflow definition, and dataset (if applicable) that were active at execution time.
- **FR-011**: The system MUST fail-closed: if the audit write path is unavailable, the parent AI action MUST be denied rather than proceeding without audit coverage.
- **FR-012**: The system MUST apply leak-guard redaction rules to audit record content, ensuring that PII or CID present in trace data is stored only in its redacted form unless the audit context explicitly permits full storage.

### Key Entities

- **AuditRecord**: The primary audit artifact for a single consequential AI action. Contains run ID, timestamps, action type, user context, client/matter identifiers, data classifications, policy version, route decision, endpoint metadata, approval chain, output hash, and references to linked TraceSpans and PolicySnapshot.
- **TraceSpan**: A single step within a multi-step AI action (e.g., one tool call, one model invocation, one policy evaluation). Contains span ID, trace ID (OpenTelemetry-compatible), parent span ID, operation name, start/end timestamps, attributes, status, and Langfuse generation ID where applicable.
- **ProvenanceGraph**: A PROV-O compliant directed acyclic graph linking Entities (data assets, outputs), Activities (processing steps, model calls, policy evaluations), and Agents (users, models, policy engine, workflow engine) with standard PROV-O relations. Serializable to JSON-LD.
- **PolicySnapshot**: A frozen record of all version identifiers active at the time of an AI action: prompt template name and version, model ID and version, policy ruleset version, workflow definition version, dataset version. Stored inline with the AuditRecord to ensure historical accuracy independent of upstream artifact lifecycle.
- **ExportBundle**: A self-contained export package for regulatory or compliance consumption. Contains a manifest, a collection of serialized AuditRecords, PROV-O JSON-LD provenance graphs, per-record SHA-256 integrity hashes, a cryptographic root hash verifiable against immudb, and a human-readable summary.
- **LegalHold**: An administrative entity that prevents retention-based deletion of specified audit records. Contains hold ID, creation timestamp, creating user, scope (client/matter/date range/record IDs), status (active/released), and release metadata when applicable.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Audit record write latency (from action completion to dual-store confirmation in PostgreSQL and immudb) MUST be under 50ms at p95 for single-step actions and under 150ms at p95 for multi-step traces with up to 20 spans.
- **SC-002**: Audit query response time MUST be under 200ms at p95 for paginated queries with up to three filter predicates over a store containing 10 million records.
- **SC-003**: Tamper-evidence verification MUST process at least 1000 records per second and return per-record pass/fail results with zero false negatives (a tampered record is never reported as valid).
- **SC-004**: Regulator-ready export generation MUST complete within 30 seconds for bundles containing up to 10,000 records with full PROV-O JSON-LD serialization.
- **SC-005**: 100% of consequential AI actions produce a complete AuditRecord -- no silent drops. Measured by comparing action completion counts against audit record counts over any 24-hour window.
- **SC-006**: Legal hold enforcement MUST have zero bypass incidents -- no held record is ever deleted by retention policy while any hold is active.

## Assumptions

- PostgreSQL 15+ is available as the structured query store, deployed on Swiss-sovereign infrastructure.
- immudb 1.9+ is available as the tamper-evident store, co-located with PostgreSQL in the same sovereign zone.
- Langfuse is deployed and accessible for LLM trace ingestion; the audit subsystem consumes Langfuse trace data via its SDK, not by polling the Langfuse API.
- OpenTelemetry SDK (Python) is available and other Limes services are already instrumented or will be instrumented to propagate trace context.
- The leak-guard subsystem (Layer 2) provides a redaction API that the audit subsystem can invoke before persisting trace content.
- FINMA Guidance 08/2024 export format requirements are interpreted as structured JSON with human-readable summaries; no specific PDF template is mandated by the regulator at this time.
- Authentication and authorization for audit API access is handled by an existing or concurrently developed auth subsystem; the audit service validates JWT tokens and role claims but does not implement its own identity provider.
