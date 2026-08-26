# Implementation Plan: Leak Guard Gateway

**Branch**: `002-leak-guard-gateway` | **Date**: 2026-08-26 | **Spec**: `specs/002-leak-guard-gateway/spec.md`

**Input**: Feature specification from `specs/002-leak-guard-gateway/spec.md`

## Summary

The Leak Guard Gateway is Layer 2 of the Limes control plane. It provides a FastAPI service that classifies inbound text for PII and CID, replaces sensitive spans with stable placeholder tokens, scans model outputs for leaks and policy violations, enforces fail-closed blocking when classification confidence is below threshold, and performs re-identification only at the permitted boundary. The pipeline uses Presidio for structured PII detection, GLiNER for named entity recognition, spaCy for NLP tokenization and language detection, LLM Guard for prompt/output scanning, and NeMo Guardrails for conversational policy enforcement. A fine-tuned Apertus 8B classifier handles Swiss-specific secrecy classification and contextual CID detection.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**:

| Package | Version | Purpose |
|---------|---------|---------|
| fastapi | >=0.115 | Gateway API framework |
| uvicorn | >=0.32 | ASGI server |
| pydantic | >=2.9 | Request/response models and validation |
| presidio-analyzer | >=2.2 | Structured PII detection (names, IBANs, AHV, etc.) |
| presidio-anonymizer | >=2.2 | PII anonymization/pseudonymization engine |
| gliner | >=0.2 | Named entity recognition for contextual CID |
| spacy | >=3.8 | NLP tokenization, language detection, linguistic features |
| llm-guard | >=0.3 | Prompt and output scanning for leaks and policy violations |
| nemoguardrails | >=0.10 | Conversational guardrails and policy enforcement |
| deepeval | >=1.5 | Evaluation framework for detection precision/recall |
| pytest | >=8.3 | Test framework |
| pytest-asyncio | >=0.24 | Async test support for FastAPI |
| httpx | >=0.27 | Async HTTP client for tests and internal service calls |
| redis | >=5.2 | RedactionMap storage (production) |
| fakeredis | >=2.25 | Redis mock for testing |
| unicode-tr | >=1.0 | Unicode normalization for adversarial evasion defense |
| structlog | >=24.4 | Structured logging for audit events |
| prometheus-client | >=0.21 | Metrics exposition |

**Storage**: Redis for `RedactionMap` persistence with configurable TTL. In-memory `dict` with TTL wrapper for local development. No relational database required for this subsystem.

**Testing**: pytest + pytest-asyncio for unit and integration tests, DeepEval for classifier precision/recall evaluation, httpx `AsyncClient` for API contract tests.

**Target Platform**: Linux server (Swiss-sovereign cloud or on-prem). Development on Windows/macOS.

**Project Type**: Internal microservice (FastAPI web service).

**Performance Goals**: p95 latency <= 200ms for texts up to 4,000 tokens; p95 <= 500ms for texts up to 16,000 tokens; 100 concurrent requests sustained.

**Constraints**: Fail-closed at all sensitive boundaries (Constitution Principle III). All audit events must be emitted synchronously before response (Constitution Principle VI). No PII in logs (Constitution Principle I).

**Scale/Scope**: Single-service deployment, expected 10-50 concurrent users in initial deployment, scaling to 500+ with horizontal pod autoscaling.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | How Addressed |
|-----------|--------|---------------|
| I. Deterministic Enforcement | PASS | Classification is AI-native; boundary decisions (block/pass/redact) are deterministic based on confidence thresholds and policy rules from OPA/Cedar. No probabilistic output directly controls an egress decision. |
| II. SLM-First Routing | N/A | This subsystem does not perform model routing. It prepares data for the routing subsystem (Layer 3). |
| III. Fail-Closed | PASS | US4 explicitly implements fail-closed behavior. Below-threshold confidence blocks the request with an explicit reason code. No silent fallback. |
| IV. Eval-First | PASS | DeepEval suites for precision/recall on golden sets. Eval gates on classifier changes. SC-001 through SC-007 define measurable bars. |
| V. TDD | PASS | All deterministic logic (placeholder generation, redaction mapping, threshold comparison, policy evaluation) built under tests. Tests written before implementation per task ordering. |
| VI. Provenance | PASS | AuditEvent entities emitted for every pipeline action. Structured JSON logs with policy version, entity counts, decision rationale. |
| VII. Embedded Not Portal | N/A | This is a backend service, not a UI. |
| VIII. Monitoring | PASS | Prometheus metrics for latency, throughput, block rate, redaction rate, false-positive signals. Structured logs for downstream dashboards. |
| IX. Continuous Hill-Climbing | PASS | Golden sets, synthetic edge cases, multilingual corpora maintained as governed assets. Eval results feed improvement loop. |

## Project Structure

### Documentation (this feature)

```text
specs/002-leak-guard-gateway/
├── spec.md              # Feature specification
├── plan.md              # This file
└── tasks.md             # Task list
```

### Source Code (repository root)

```text
services/leak_guard/
├── __init__.py
├── main.py                        # FastAPI app entry point, lifespan, middleware
├── config.py                      # Settings, thresholds, TTLs, feature flags
├── api/
│   ├── __init__.py
│   ├── router.py                  # Top-level API router
│   ├── endpoints/
│   │   ├── __init__.py
│   │   ├── classify.py            # POST /v1/classify
│   │   ├── redact.py              # POST /v1/redact
│   │   ├── scan.py                # POST /v1/scan
│   │   ├── reidentify.py          # POST /v1/reidentify
│   │   └── health.py              # GET /v1/health, GET /v1/ready
│   ├── models/
│   │   ├── __init__.py
│   │   ├── requests.py            # Pydantic request models
│   │   └── responses.py           # Pydantic response models
│   └── middleware/
│       ├── __init__.py
│       ├── audit.py               # Audit event emission middleware
│       └── error_handler.py       # Fail-closed error handling
├── core/
│   ├── __init__.py
│   ├── classifier.py              # Detection pipeline orchestrator
│   ├── detectors/
│   │   ├── __init__.py
│   │   ├── presidio_detector.py   # Presidio-based PII detection
│   │   ├── gliner_detector.py     # GLiNER-based NER for CID
│   │   ├── apertus_detector.py    # Apertus 8B Swiss secrecy classifier
│   │   ├── regex_detector.py      # Swiss-specific regex patterns (AHV, PLZ, etc.)
│   │   └── base.py                # Abstract detector interface
│   ├── redactor.py                # Redaction engine and placeholder generation
│   ├── scanner.py                 # Output scanning pipeline
│   ├── reidentifier.py            # Re-identification at permitted boundary
│   ├── normalizer.py              # Unicode normalization and evasion defense
│   └── confidence.py              # Threshold evaluation and fail-closed logic
├── storage/
│   ├── __init__.py
│   ├── base.py                    # Abstract RedactionMap store interface
│   ├── redis_store.py             # Redis-backed RedactionMap store
│   └── memory_store.py            # In-memory RedactionMap store (dev/test)
├── models/
│   ├── __init__.py
│   ├── entities.py                # ClassificationResult, DetectedEntity, etc.
│   ├── redaction.py               # RedactionMap, PlaceholderToken
│   ├── scanning.py                # ScanResult, ScanViolation
│   ├── session.py                 # LeakGuardSession
│   └── audit.py                   # AuditEvent
├── policy/
│   ├── __init__.py
│   ├── client.py                  # Policy service client (Layer 1 integration)
│   └── local_config.py            # Local policy fallback configuration
└── metrics/
    ├── __init__.py
    └── prometheus.py              # Prometheus metric definitions

tests/
├── conftest.py                    # Shared fixtures (test client, fake Redis, etc.)
├── unit/
│   ├── test_classifier.py
│   ├── test_redactor.py
│   ├── test_scanner.py
│   ├── test_reidentifier.py
│   ├── test_normalizer.py
│   ├── test_confidence.py
│   ├── test_placeholder_token.py
│   └── test_models.py
├── integration/
│   ├── test_classify_endpoint.py
│   ├── test_redact_endpoint.py
│   ├── test_scan_endpoint.py
│   ├── test_reidentify_endpoint.py
│   ├── test_full_pipeline.py
│   └── test_session_isolation.py
├── contract/
│   ├── test_api_contracts.py
│   └── test_policy_client_contract.py
└── evals/
    ├── test_pii_precision_recall.py
    ├── test_cid_precision_recall.py
    ├── test_multilingual_detection.py
    ├── test_critical_entity_recall.py
    └── golden_sets/
        ├── pii_golden_de.jsonl
        ├── pii_golden_fr.jsonl
        ├── pii_golden_it.jsonl
        ├── pii_golden_en.jsonl
        ├── cid_golden.jsonl
        └── critical_entities.jsonl
```

**Structure Decision**: Single-service layout under `services/leak_guard/` following the repository recommendation in the technical spec. Tests at the repository root under `tests/` with subdirectories for unit, integration, contract, and eval test classes.

## Pipeline Architecture

### Request Flow

```
Inbound Text
     │
     ▼
[1. Normalize]  ── Unicode normalization, homoglyph defense, encoding validation
     │
     ▼
[2. Classify]   ── Presidio (structured PII) + GLiNER (NER) + Apertus (Swiss CID)
     │               + Regex (AHV, IBAN, PLZ) → merged DetectedEntity list
     │
     ▼
[3. Evaluate]   ── Confidence threshold check (fail-closed gate)
     │               If below threshold → BLOCK with reason code
     │
     ▼
[4. Redact]     ── Replace spans with PlaceholderTokens, create RedactionMap
     │               Store RedactionMap with TTL in Redis/memory
     │
     ▼
[Redacted text sent to model via Layer 3 routing]
     │
     ▼
[5. Scan]       ── LLM Guard + leak detection + policy check on model output
     │               If violation → BLOCK/SANITIZE/FLAG
     │
     ▼
[6. Re-identify] ── Lookup RedactionMap, check policy, restore original values
     │                Only at permitted boundary, only for originating user
     │
     ▼
Response to User
```

### Detector Merge Strategy

Multiple detectors run in parallel on the same input. Results are merged using:

1. **Span deduplication**: Overlapping spans from different detectors are merged. The span with the highest confidence wins. If confidence is equal, the more specific entity type wins (e.g., AHV_NUMBER over OTHER_PII).
2. **Nested entity handling**: When one span fully contains another, the outer span becomes the parent and the inner span is recorded as a child in the `DetectedEntity.children` list.
3. **Conflict resolution**: If two detectors disagree on entity type for the same span, the detector with higher historical precision for that entity type wins.

### Placeholder Generation

Placeholder tokens follow the format `[{ENTITY_TYPE}_{SEQUENCE:02d}]`:

- Sequence numbers are scoped per entity type within a session.
- A deterministic hash of the original span text is used as the lookup key, ensuring the same input always maps to the same placeholder within a session.
- The placeholder format is designed to be unambiguous -- square brackets + uppercase + underscore + digits will not appear in natural Swiss professional text.

### RedactionMap Storage

- **Production**: Redis with key prefix `limes:redmap:{session_id}`, TTL configurable per pack (default 3600s). Values are JSON-serialized dictionaries.
- **Development/Test**: In-memory `dict` with a TTL wrapper that evicts expired entries on access and via a periodic sweep.
- **Interface**: Abstract `RedactionMapStore` with `store(session_id, map, ttl)`, `retrieve(session_id)`, `delete(session_id)`, and `exists(session_id)` methods.

### Integration Points

| Integration | Direction | Protocol | Notes |
|-------------|-----------|----------|-------|
| Layer 1 Policy Service | Outbound | HTTP/gRPC | Fetch pack thresholds, allowed data classes, re-identification policy. Falls back to local config if unavailable. |
| Layer 3 Routing | Inbound | HTTP | Routing service calls leak guard before model dispatch. |
| Layer 5 Audit | Outbound | Structured log / Event bus | Emit AuditEvent records. Initially via structured JSON logs; later via event bus when Layer 5 is operational. |
| Redis | Outbound | Redis protocol | RedactionMap storage. |
| Apertus 8B | Outbound | HTTP (local inference) | Swiss secrecy classification. Endpoint on localhost or sovereign inference cluster. |

## Complexity Tracking

No constitution violations to justify. The architecture follows all nine constitutional principles directly.
