# Feature Specification: Leak Guard Gateway

**Feature Branch**: `002-leak-guard-gateway`

**Created**: 2026-08-26

**Status**: Draft

**Input**: Layer 2 of the Limes reference architecture -- classification and leak guard subsystem per `docs/technical/technical-spec.md` and `docs/intent/intent-spec.md`.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Classify Inbound Text for PII and CID (Priority: P1)

A professional submits a prompt or document through the copilot surface. Before any downstream processing (model routing, tool invocation, retrieval), the leak guard gateway classifies the text to detect structured PII (names, addresses, AHV numbers, IBANs, phone numbers, email addresses) and contextual CID (client-identifying data such as account references, matter numbers, relationship codes, and indirect identifiers that together reveal a client identity).

**Why this priority**: Classification is the prerequisite for every other leak guard action. Without detection, redaction, blocking, and scanning have nothing to act on. This is the foundation of the entire subsystem.

**Independent Test**: Submit a multilingual (DE/FR/IT/EN) text payload containing known PII and CID spans via the `/classify` endpoint. Verify that the response contains a `ClassificationResult` with correctly typed and located entity spans, confidence scores, and ontology tags.

**Acceptance Scenarios**:

1. **Given** a German-language banking prompt containing a client name, IBAN, and AHV number, **When** the text is submitted to the classification endpoint, **Then** the response contains a `ClassificationResult` with three detected entities, each with entity type, character offsets, confidence score >= 0.0, and the correct ontology secrecy dimension tag.
2. **Given** a mixed DE/FR text containing contextual CID (a portfolio reference adjacent to a canton name), **When** classified, **Then** the CID entity is detected with `entity_class: "CID"` and a confidence score reflecting the contextual nature of the identification.
3. **Given** a text containing no sensitive data, **When** classified, **Then** the response returns an empty entity list with `is_clean: true`.

---

### User Story 2 - Redact and Pseudonymize Sensitive Spans (Priority: P1)

After classification, the gateway replaces each detected sensitive span with a stable, typed placeholder token (e.g., `[PERSON_01]`, `[IBAN_01]`). The mapping between original text and placeholder is stored in a `RedactionMap` with a TTL. The same input span always produces the same placeholder within a session, enabling downstream consistency (the model sees the same placeholder if a name appears three times).

**Why this priority**: Redaction is the core protective mechanism. Without it, classified data would still flow to models, tools, and logs. Co-priority with US1 because classification without redaction provides no protection.

**Independent Test**: Submit a text with known PII, receive a redacted version, and verify that (a) every detected span is replaced, (b) the same span produces the same placeholder across multiple occurrences, (c) the `RedactionMap` is retrievable by session ID, and (d) no original sensitive text appears in the redacted output.

**Acceptance Scenarios**:

1. **Given** a classified text with three PII entities (a name appearing twice and an IBAN), **When** redaction is applied, **Then** the output text contains `[PERSON_01]` in both positions where the name appeared and `[IBAN_01]` where the IBAN appeared, and the `RedactionMap` contains two entries.
2. **Given** a text with overlapping or nested PII (a name embedded in an address), **When** redaction is applied, **Then** the broader span takes precedence and a single placeholder replaces the outer entity, with the nested entity recorded as a child in the `RedactionMap`.
3. **Given** a redaction map with a configured TTL of 3600 seconds, **When** the TTL expires, **Then** the map is no longer retrievable and re-identification is impossible.

---

### User Story 3 - Scan Model Outputs Before Returning to User (Priority: P2)

Before any model-generated output reaches the user, the output scanning pipeline inspects it for (a) leaked original PII/CID that should have been redacted in the prompt but appears in the response (model hallucinating or memorizing sensitive data), (b) newly generated PII/CID that was not in the original input, and (c) policy-violating content as defined by the active pack rules (e.g., investment advice in a banking context without disclaimer, medical diagnoses without review flag). Violations trigger block, flag, or sanitize actions depending on the policy severity level.

**Why this priority**: Output scanning is the second boundary -- without it, a model could re-introduce sensitive data or produce prohibited content even if the input was properly redacted. Slightly lower priority than input classification/redaction because those are upstream prerequisites.

**Independent Test**: Submit a synthetic model output containing a known original PII span (simulating a model leak) and a policy-violating phrase. Verify the `ScanResult` flags both violations, and the response is either blocked or sanitized depending on policy configuration.

**Acceptance Scenarios**:

1. **Given** a model output containing a client name that was redacted from the input, **When** output scanning runs, **Then** the `ScanResult` contains a `LEAK_DETECTED` violation with the leaked span, and the output is blocked with reason code `LG-OUTPUT-LEAK`.
2. **Given** a model output containing newly generated PII not present in the input (e.g., a hallucinated phone number), **When** scanned, **Then** the new PII is detected, flagged as `NEW_PII`, and redacted from the output before delivery.
3. **Given** a clean model output with no violations, **When** scanned, **Then** the `ScanResult` returns `is_clean: true` and the output passes through unmodified.

---

### User Story 4 - Block Requests Exceeding Classification Confidence Thresholds (Priority: P2)

When classification confidence for a detected entity falls below the configured threshold (indicating uncertainty about whether data is sensitive), the system MUST fail closed per the constitution. The request is blocked with an explicit reason code, and the user sees a clear message explaining why the action was denied. This applies to both inbound classification (US1) and output scanning (US3).

**Why this priority**: Fail-closed behavior is a constitutional requirement (Principle III). It must be enforced at every boundary but depends on classification (US1) being operational first.

**Independent Test**: Submit a text where the classifier returns a borderline entity (confidence between the configured low threshold and high threshold). Verify the request is blocked with reason code `LG-CONFIDENCE-BELOW-THRESHOLD` and the response includes the policy rule that triggered the block.

**Acceptance Scenarios**:

1. **Given** a text where the classifier detects a potential CID entity with confidence 0.45 and the pack threshold is 0.60, **When** the classification result is evaluated, **Then** the gateway blocks the request with reason code `LG-CONFIDENCE-BELOW-THRESHOLD` and returns the threshold value and detected confidence in the error response.
2. **Given** a text where all entities are classified with confidence above the threshold, **When** evaluated, **Then** the request proceeds to the redaction stage without blocking.
3. **Given** a configuration with `fail_open_override: false` (the only permitted default), **When** any classification confidence is below threshold, **Then** the system never silently passes the data through, even if downstream processing could handle it.

---

### User Story 5 - Re-identify Placeholders at the Permitted Boundary (Priority: P3)

At the final permitted edge -- when a response is returning to the user through the copilot surface and re-identification is allowed by policy -- the gateway looks up the `RedactionMap` for the session and replaces placeholder tokens with the original values. Re-identification is only permitted when (a) the response is going to the originating user, (b) the active policy allows re-identification for this data class, and (c) the audit record confirms the full processing chain was compliant.

**Why this priority**: Re-identification is the final step in the round trip. It requires all upstream stages (classify, redact, process, scan) to be operational and compliant. Lower priority because the system is useful even without re-identification (users can understand responses with placeholders).

**Independent Test**: After a full round trip (classify, redact, model call, output scan), request re-identification at the permitted edge. Verify that placeholders are replaced with original values only when policy allows, and that the audit record captures the re-identification event.

**Acceptance Scenarios**:

1. **Given** a scanned output containing `[PERSON_01]` and `[IBAN_01]` with a valid `RedactionMap` and a policy allowing re-identification for the originating user, **When** re-identification is requested, **Then** the output is returned with original values restored, and an audit event `REIDENTIFICATION_PERFORMED` is recorded with the session ID, entity count, and policy version.
2. **Given** a scanned output with placeholders but a policy that prohibits re-identification for this data class (e.g., third-party PII), **When** re-identification is requested, **Then** the placeholders remain in the output and the audit records `REIDENTIFICATION_DENIED` with the policy rule reference.
3. **Given** an expired `RedactionMap` (TTL exceeded), **When** re-identification is requested, **Then** the system returns the output with placeholders intact and logs `REIDENTIFICATION_MAP_EXPIRED`.

---

### User Story 6 - Multilingual Swiss Content Handling (Priority: P2)

The leak guard gateway must handle content in all four Swiss national languages (DE, FR, IT, RM) plus English, including mixed-language documents. Entity detection models, placeholder generation, and ontology tagging must work correctly across languages, including Swiss-specific formats (AHV-Nr, Swiss phone formats, canton abbreviations, Swiss address formats with PLZ).

**Why this priority**: Swiss multilingual support is a core market requirement. Without it, the system fails for a significant portion of real-world Swiss professional content.

**Independent Test**: Submit texts in each supported language containing the same logical PII (a person name, a Swiss address, and an AHV number). Verify consistent detection and tagging across all languages.

**Acceptance Scenarios**:

1. **Given** a French-language legal document containing a client name, a Zurich address, and a Swiss phone number in the format `+41 44 xxx xx xx`, **When** classified, **Then** all three entities are detected with language-aware entity types and correct character offsets.
2. **Given** a mixed DE/IT text where a sentence switches language mid-paragraph, **When** classified, **Then** entities in both language segments are detected without cross-contamination or missed spans.
3. **Given** a Swiss AHV number in the format `756.XXXX.XXXX.XX`, **When** classified in any of the five supported languages, **Then** it is detected as `AHV_NUMBER` with confidence >= 0.95 regardless of surrounding language.

---

### Edge Cases

- **Nested PII**: A client name embedded within a street address (e.g., "Dr. Mueller-Strasse 12, 8001 Zurich") -- the address is PII, and the embedded name fragment may or may not be a separate entity. The system must decide precedence and avoid double-redaction artifacts.
- **Partial matches**: An IBAN with a transposition error -- close enough to be suspicious but not a valid IBAN. The system must classify this as `POSSIBLE_PII` with reduced confidence rather than ignoring it.
- **Code-switched content**: A sentence that begins in German, switches to French for a quoted clause, and returns to German. Entity detection must not lose context at language boundaries.
- **Adversarial evasion**: PII intentionally obfuscated with Unicode homoglyphs, zero-width characters, or character substitution (e.g., "M u e l l e r" with spaces). The pipeline must normalize before classification.
- **High-cardinality placeholder sessions**: A document with 500+ distinct PII entities. Placeholder generation must remain stable and the `RedactionMap` must handle the volume without performance degradation.
- **Concurrent sessions with overlapping content**: Two users submit the same document simultaneously. Each must get an independent `RedactionMap` and session-scoped placeholders; cross-session leakage is a critical failure.
- **Re-identification race condition**: A re-identification request arrives just as the `RedactionMap` TTL expires. The system must handle this atomically -- either re-identify fully or deny fully, never partially.
- **Empty or whitespace-only input**: The pipeline must handle gracefully without errors.
- **Binary or non-text content**: The gateway must reject non-text payloads with a clear error rather than attempting classification.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: The system MUST classify input text to detect PII entities (names, addresses, phone numbers, email addresses, dates of birth, AHV numbers, IBANs, passport numbers) and CID entities (account references, matter numbers, portfolio codes, relationship identifiers) with character-level offset positions.
- **FR-002**: The system MUST support detection in German, French, Italian, Romansh, and English, including mixed-language documents where multiple languages appear in the same text.
- **FR-003**: The system MUST replace each detected sensitive span with a typed, stable placeholder token that is deterministic within a session (same input span always produces the same placeholder).
- **FR-004**: The system MUST maintain a session-scoped `RedactionMap` that maps placeholder tokens to original values, stored with a configurable TTL, and isolated per session to prevent cross-session leakage.
- **FR-005**: The system MUST scan model outputs for (a) leaked original PII/CID, (b) newly generated PII/CID, and (c) policy-violating content, and apply block, flag, or sanitize actions based on policy severity.
- **FR-006**: The system MUST fail closed when classification confidence falls below the configured threshold, blocking the request with an explicit reason code traceable to the policy rule, per Constitution Principle III.
- **FR-007**: The system MUST perform re-identification of placeholder tokens only at the permitted boundary, only when policy allows, and only for the originating user's session, recording an audit event for each re-identification action.
- **FR-008**: The system MUST normalize input text before classification to defend against Unicode homoglyph attacks, zero-width character insertion, and character-substitution evasion techniques.
- **FR-009**: The system MUST expose a FastAPI gateway with versioned endpoints for classify, redact, scan, re-identify, and health check operations.
- **FR-010**: The system MUST emit structured audit events for every classification, redaction, scan, block, and re-identification action, including policy version, entity counts, confidence scores, and decision rationale, per Constitution Principle VI.
- **FR-011**: The system MUST apply ontology tags from the Layer 1 policy service to each detected entity, mapping PII/CID types to the ontology's secrecy, privacy, and profiling-risk dimensions.
- **FR-012**: The system MUST reject non-text payloads (binary, image, audio) with a clear error code rather than attempting classification.

### Key Entities

- **ClassificationResult**: The output of the detection pipeline. Contains the original text hash (never the original text itself in logs), a list of `DetectedEntity` objects, a boolean `is_clean` flag, the classifier version, the language(s) detected, and the timestamp. Each `DetectedEntity` has: `entity_type` (enum: PERSON, ADDRESS, PHONE, EMAIL, DOB, AHV_NUMBER, IBAN, PASSPORT, ACCOUNT_REF, MATTER_NUMBER, PORTFOLIO_CODE, RELATIONSHIP_ID, OTHER_PII, OTHER_CID), `entity_class` (PII or CID), `start_offset`, `end_offset`, `confidence`, `ontology_tags`, and optional `children` for nested entities.
- **RedactionMap**: A session-scoped mapping from `PlaceholderToken` to original sensitive text. Keyed by `session_id`. Stores creation timestamp, TTL, entity count, and a dictionary of `{placeholder_token: original_value}` pairs. Must be serializable for storage (Redis or in-memory) and must support atomic lookup-and-delete for TTL enforcement.
- **PlaceholderToken**: A typed token string with format `[{ENTITY_TYPE}_{SEQUENCE:02d}]`, e.g., `[PERSON_01]`, `[IBAN_03]`. Sequence numbers are scoped to entity type within a session. The token must be recognizable by regex for downstream processing and must not collide with natural text patterns.
- **ScanResult**: The output of the output scanning pipeline. Contains the scanned text hash, a list of `ScanViolation` objects, a boolean `is_clean` flag, the scanner version, and the action taken (PASS, BLOCK, SANITIZE, FLAG). Each `ScanViolation` has: `violation_type` (LEAK_DETECTED, NEW_PII, POLICY_VIOLATION), `span_start`, `span_end`, `severity` (CRITICAL, HIGH, MEDIUM, LOW), `reason_code`, and `policy_rule_ref`.
- **LeakGuardSession**: The top-level container for a single request's lifecycle through the leak guard pipeline. Contains `session_id`, `user_id`, `pack_id`, `policy_version`, `created_at`, `classification_result`, `redaction_map`, `scan_result`, and `audit_events`. Provides the transactional boundary for the pipeline.
- **AuditEvent**: A single immutable record of a leak guard action. Contains `event_id`, `session_id`, `event_type` (CLASSIFICATION, REDACTION, OUTPUT_SCAN, BLOCK, REIDENTIFICATION_PERFORMED, REIDENTIFICATION_DENIED, REIDENTIFICATION_MAP_EXPIRED), `timestamp`, `policy_version`, `entity_count`, `decision`, `reason_code`, and `metadata` dictionary.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: PII detection precision >= 0.95 and recall >= 0.92 on the Swiss multilingual golden set (DE/FR/IT/EN), measured per entity type, with no entity type falling below 0.88 recall. Evaluated using the redaction precision and recall eval class defined in the technical spec.
- **SC-002**: CID detection precision >= 0.90 and recall >= 0.85 on the contextual CID golden set, acknowledging the inherently higher ambiguity of contextual identifiers.
- **SC-003**: End-to-end gateway latency (classify + redact + scan) at p95 <= 200ms for texts up to 4,000 tokens, and p95 <= 500ms for texts up to 16,000 tokens, measured under a load of 100 concurrent requests.
- **SC-004**: Zero false negatives on the critical entity set (AHV numbers, IBANs, passport numbers) -- these must never pass through undetected. Measured as recall = 1.00 on the critical entity golden set.
- **SC-005**: Placeholder stability: 100% of identical input spans within the same session produce the same placeholder token across repeated invocations.
- **SC-006**: Session isolation: zero cross-session placeholder leakage across 10,000 concurrent session simulation runs.
- **SC-007**: Output scan catch rate >= 0.98 for injected known-PII in synthetic model outputs (simulating model memorization leaks).

## Assumptions

- The Layer 1 ontology and policy service is available and exposes an API for looking up pack-specific thresholds, allowed data classes, and re-identification policies. If not yet available, the leak guard gateway will use a local policy configuration file as a stand-in.
- Presidio, GLiNER, and spaCy models for Swiss German, French, Italian, and English are available or can be fine-tuned to meet the precision/recall targets. Romansh support may initially rely on the German model with reduced accuracy.
- The Apertus 8B classifier is available as a local model endpoint for Swiss-specific secrecy classification and CID detection.
- Redis is available for `RedactionMap` storage in production. In-memory storage with TTL is acceptable for development and testing.
- The audit subsystem (Layer 5) provides an API or event bus for recording audit events. If not yet available, the leak guard gateway will write structured audit logs to stdout in JSON format.
- The gateway operates as an internal service behind the API gateway; authentication and authorization of external users is handled upstream.
- Text inputs are UTF-8 encoded. The gateway does not handle encoding conversion.
