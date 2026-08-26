# Implementation Plan: Audit and Trace Spine

**Branch**: `003-audit-trace-spine` | **Date**: 2026-08-26 | **Spec**: `specs/003-audit-trace-spine/spec.md`

**Input**: Feature specification from `specs/003-audit-trace-spine/spec.md`

## Summary

The Audit and Trace Spine is Layer 5 of the Limes control plane. It records every consequential AI action as an immutable, tamper-evident audit record with full PROV-O lineage — linking data classifications, policy versions, route decisions, approval chains, and output dispositions. The subsystem integrates Langfuse for LLM tracing, immudb for tamper-evident storage, OpenTelemetry for distributed tracing, and PostgreSQL for structured queryable records. It exposes a FastAPI service for recording, querying, and exporting audit data in regulator-ready formats aligned with FINMA Guidance 08/2024.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**:

| Package | Version | Purpose |
|---------|---------|---------|
| fastapi | >=0.115 | Audit API framework |
| uvicorn | >=0.32 | ASGI server |
| pydantic | >=2.9 | Data models and validation |
| langfuse | >=2.50 | LLM trace capture and prompt lineage |
| immudb-py | >=1.5 | Tamper-evident immutable record storage |
| opentelemetry-api | >=1.28 | Distributed tracing API |
| opentelemetry-sdk | >=1.28 | Tracing SDK and exporters |
| sqlalchemy | >=2.0 | PostgreSQL ORM for queryable audit records |
| asyncpg | >=0.30 | Async PostgreSQL driver |
| alembic | >=1.14 | Database migrations |
| rdflib | >=7.1 | PROV-O graph serialization |
| pytest | >=8.3 | Test framework |
| pytest-asyncio | >=0.24 | Async test support |

**Storage**: PostgreSQL for structured audit records and queries; immudb for tamper-evident hashes and verification; Langfuse for LLM-specific traces

**Testing**: pytest with pytest-asyncio; contract tests for API surface; integration tests against test PostgreSQL and immudb instances

**Target Platform**: Linux containers on Swiss-sovereign Kubernetes

**Project Type**: Microservice (FastAPI)

**Performance Goals**: Audit record write latency < 50ms p95; query response < 200ms p95 for single-entity lookups; export generation < 30s for 10,000 records

**Constraints**: All audit data must remain on Swiss-sovereign infrastructure; tamper evidence must be cryptographically verifiable; legal hold must prevent any record deletion

## Constitution Check

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Deterministic Enforcement | PASS | Audit recording is deterministic — every action produces a record |
| II. SLM-First Routing | N/A | Audit subsystem does not route to models |
| III. Fail-Closed | PASS | If audit write fails, the upstream action must be blocked |
| IV. Eval-First | PASS | Contract tests and integrity verification tests required |
| V. TDD | PASS | All record creation, query, export, and verification logic under TDD |
| VI. Provenance by Default | PASS | This IS the provenance subsystem |
| VII. Embedded | N/A | Backend service, no direct UI |
| VIII. Monitoring | PASS | OpenTelemetry instrumentation on all operations |
| IX. Hill-Climbing | PASS | Export format quality and coverage tracked via evals |

## Project Structure

### Documentation

```text
specs/003-audit-trace-spine/
├── spec.md              # Feature specification
├── plan.md              # This file
└── tasks.md             # Task breakdown
```

### Source Code

```text
services/audit/
├── src/
│   ├── __init__.py
│   ├── config.py                    # Environment configuration
│   ├── models/
│   │   ├── __init__.py
│   │   ├── audit_record.py          # AuditRecord, PolicySnapshot Pydantic models
│   │   ├── trace.py                 # TraceSpan, TraceContext models
│   │   ├── provenance.py            # ProvenanceGraph, ProvenanceActivity models
│   │   ├── export.py                # ExportBundle, ExportFormat models
│   │   └── legal_hold.py            # LegalHold, HoldScope models
│   ├── db/
│   │   ├── __init__.py
│   │   ├── tables.py                # SQLAlchemy table definitions
│   │   ├── session.py               # Async session factory
│   │   └── migrations/              # Alembic migrations
│   │       └── versions/
│   ├── storage/
│   │   ├── __init__.py
│   │   ├── postgres_store.py        # PostgreSQL audit record CRUD
│   │   ├── immudb_store.py          # immudb tamper-evident write/verify
│   │   └── langfuse_client.py       # Langfuse trace integration
│   ├── provenance/
│   │   ├── __init__.py
│   │   ├── prov_builder.py          # PROV-O graph construction
│   │   └── prov_serializer.py       # RDF/JSON-LD serialization
│   ├── export/
│   │   ├── __init__.py
│   │   ├── finma_exporter.py        # FINMA Guidance 08/2024 format
│   │   ├── csv_exporter.py          # CSV tabular export
│   │   └── json_exporter.py         # JSON structured export
│   ├── api/
│   │   ├── __init__.py
│   │   ├── app.py                   # FastAPI application factory
│   │   ├── routes_record.py         # POST /records — write audit records
│   │   ├── routes_query.py          # GET /records — query and filter
│   │   ├── routes_export.py         # POST /export — generate export bundles
│   │   ├── routes_verify.py         # POST /verify — tamper-evidence check
│   │   └── routes_hold.py           # POST/DELETE /holds — legal hold management
│   └── tracing/
│       ├── __init__.py
│       └── otel_setup.py            # OpenTelemetry provider configuration
├── tests/
│   ├── unit/
│   │   ├── test_models.py
│   │   ├── test_prov_builder.py
│   │   ├── test_prov_serializer.py
│   │   ├── test_finma_exporter.py
│   │   └── test_legal_hold.py
│   ├── integration/
│   │   ├── test_record_endpoint.py
│   │   ├── test_query_endpoint.py
│   │   ├── test_export_endpoint.py
│   │   ├── test_verify_endpoint.py
│   │   └── test_immudb_store.py
│   └── contract/
│       └── test_api_contracts.py
├── pyproject.toml
└── Dockerfile
```

**Structure Decision**: Microservice with separation between API layer, storage backends (PostgreSQL + immudb + Langfuse), provenance graph construction, and export formatters.

## Complexity Tracking

No constitution violations. The dual-storage approach (PostgreSQL for queries + immudb for tamper evidence) is justified by the requirement for both fast queryability and cryptographic integrity verification.
