# Implementation Plan: Ontology and Policy Core

**Branch**: `001-ontology-policy-core` | **Date**: 2026-08-26 | **Spec**: [specs/001-ontology-policy-core/spec.md](spec.md)

## Summary

Build the foundational ontology and policy subsystem (Layer 1) for Limes. The ontology encodes seven orthogonal data-sovereignty dimensions as RDF/OWL classes using W3C DPV, ODRL 2.2, PROV-O, FIBO, and Gaia-X vocabularies. Profession-specific obligation packs layer ODRL policies, duties, and retention rules on top of the core schema. A policy evaluation engine queries the ontology and compiled OPA/Rego policies to produce deterministic allow/deny decisions. OpenFGA provides relationship-based controls for ethical walls and matter compartments. A FastAPI endpoint exposes the policy engine to other Limes subsystems. All policy evaluations are logged to an append-only audit store.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**:
- `rdflib` (>=7.0) -- RDF graph store, SPARQL queries, Turtle/JSON-LD parsing
- `owlrl` (>=7.0) -- OWL-RL reasoning over RDFLib graphs
- `fastapi` (>=0.110) -- REST API surface
- `uvicorn` -- ASGI server for FastAPI
- `pydantic` (>=2.0) -- Request/response models and validation
- `opa-python-client` or subprocess calls to `opa` binary -- OPA Rego evaluation
- `openfga-sdk` (>=0.6) -- OpenFGA relationship checks
- `PyYAML` -- YAML policy source parsing
- `jsonschema` -- Pack and policy schema validation

**Storage**:
- RDFLib in-memory graph (initial); Oxigraph or Jena Fuseki as future optimization
- Append-only audit log: JSON Lines file or SQLite (Phase 1)
- OpenFGA local store (in-memory or file-backed for dev/test)

**Testing**: pytest with pytest-asyncio for async FastAPI tests

**Target Platform**: Linux server (development on Windows/macOS)

**Project Type**: Library + web service (Python package with FastAPI application)

**Performance Goals**: Policy evaluation under 50ms p95 with compiled Rego; ontology load under 2 seconds

**Constraints**: Fail-closed on any error per Constitution Principle III; all policy decisions deterministic; no probabilistic model output in the decision path

**Scale/Scope**: Single-tenant for Phase 1; multi-pack support from day one

## Constitution Check

| Principle | Compliance | Notes |
|-----------|-----------|-------|
| I. Deterministic Enforcement | PASS | Policy decisions use OPA/Cedar compiled rules and OpenFGA relationship checks; no ML in the decision path |
| II. SLM-First Routing | N/A | Layer 1 does not route to models; it provides the policy that Layer 3 uses for route eligibility |
| III. Fail-Closed | PASS | Every error path (missing labels, timeout, evaluation failure) returns deny with reason code |
| IV. Eval-First Development | PASS | Comprehensive pytest suite with failure-mode coverage; policy regression suite built into the test structure |
| V. Test-Driven Engineering | PASS | All policy compilation, evaluation, and boundary logic built under TDD |
| VI. Provenance by Default | PASS | Every evaluation produces a PROV-O-compatible audit record |
| VII. Embedded, Not Portal | N/A | Layer 1 is a backend service; no user-facing surface |
| VIII. Monitoring as Native | PARTIAL | Audit logging covers decision monitoring; full dashboards are Layer 5 scope |
| IX. Continuous Hill-Climbing | PARTIAL | Policy regression suites are the seed; production-derived test cases are a Phase 2 concern |

## Project Structure

### Documentation (this feature)

```text
specs/001-ontology-policy-core/
  spec.md              # Feature specification
  plan.md              # This file
  tasks.md             # Task breakdown
```

### Source Code (repository root)

```text
services/policy-engine/
  pyproject.toml                   # Package config, dependencies
  README.md                        # Developer quickstart (minimal)

  src/
    limes_policy/
      __init__.py
      config.py                    # Settings, env vars, paths

      ontology/
        __init__.py
        schema.py                  # OntologyStore: load, query, validate
        dimensions.py              # Dimension enums and constants
        loader.py                  # TTL/JSON-LD file loading into RDFLib
        reasoner.py                # OWL-RL reasoning wrapper
        inheritance.py             # Derived-asset strictest-class propagation

      packs/
        __init__.py
        pack_loader.py             # ObligationPack loading and validation
        pack_registry.py           # Multi-pack registry and conflict detection
        pack_schema.py             # Pydantic models for pack structure

      policy/
        __init__.py
        evaluator.py               # PolicyEvaluator: combined ODRL + OPA + OpenFGA
        odrl_evaluator.py          # ODRL-native evaluation via SPARQL
        opa_client.py              # OPA integration (Rego evaluation)
        cedar_client.py            # Cedar integration (future, stub)
        decision.py                # PolicyDecision model and reason codes
        request.py                 # PolicyEvaluationRequest model

      compiler/
        __init__.py
        compiler.py                # YAML -> Rego/Cedar compiler orchestrator
        yaml_parser.py             # YAML policy source parser
        rego_emitter.py            # Rego code generation
        cedar_emitter.py           # Cedar code generation
        validator.py               # Schema validation of YAML against ontology

      fga/
        __init__.py
        model.py                   # OpenFGA authorization model definition
        client.py                  # OpenFGA client wrapper
        walls.py                   # Ethical wall and matter compartment logic

      audit/
        __init__.py
        logger.py                  # Append-only audit log writer
        models.py                  # AIUsageRecord and audit event models

      api/
        __init__.py
        app.py                     # FastAPI application factory
        routes.py                  # /api/v1/policy/evaluate endpoint
        middleware.py              # Request logging, error handling
        schemas.py                 # API request/response Pydantic models

  tests/
    conftest.py                    # Shared fixtures: ontology graph, packs, OpenFGA
    unit/
      test_schema.py               # Ontology loading and SPARQL queries
      test_dimensions.py           # Dimension enums and validation
      test_reasoner.py             # OWL-RL inference
      test_inheritance.py          # Derived-asset propagation
      test_pack_loader.py          # Pack loading and validation
      test_pack_registry.py        # Multi-pack conflict detection
      test_odrl_evaluator.py       # ODRL-native evaluation
      test_opa_client.py           # OPA Rego evaluation
      test_compiler.py             # YAML -> Rego compilation
      test_yaml_parser.py          # YAML parsing
      test_rego_emitter.py         # Rego code generation
      test_cedar_emitter.py        # Cedar code generation (stub tests)
      test_fga_client.py           # OpenFGA client
      test_walls.py                # Ethical wall logic
      test_decision.py             # Decision model and reason codes
      test_audit_logger.py         # Audit log writing
    integration/
      test_evaluator.py            # End-to-end policy evaluation
      test_pack_evaluation.py      # Pack-loaded evaluation scenarios
      test_fga_integration.py      # OpenFGA + policy evaluation combined
      test_api.py                  # FastAPI endpoint tests
    regression/
      test_policy_regression.py    # Policy regression suite (golden-set decisions)

ontology/
  schemas/
    limes-core.ttl                 # Core ontology: DataAsset, SecrecyClass, dimensions
    limes-odrl-profile.ttl         # ODRL profile for Limes permissions/prohibitions
    limes-endpoints.ttl            # ModelEndpoint, deployment types
    limes-parties.ttl              # Party, roles, jurisdictions
    limes-purposes.ttl             # Purpose taxonomy
    limes-provenance.ttl           # AIUsageRecord, PROV-O alignment

  packs/
    private-bank/
      pack.yaml                    # Pack metadata and configuration
      policies.ttl                 # ODRL policies for banking secrecy
      policies.yaml                # Human-authored policy source (compiles to Rego)
    law-firm/
      pack.yaml
      policies.ttl
      policies.yaml
    medical-practice/
      pack.yaml
      policies.ttl
      policies.yaml
    fiduciary/
      pack.yaml
      policies.ttl
      policies.yaml
    sme-retail/
      pack.yaml
      policies.ttl
      policies.yaml

  compiled/
    rego/
      private_bank.rego            # Compiled Rego from private-bank pack
      law_firm.rego                # Compiled Rego from law-firm pack
      common.rego                  # Shared Rego rules (fail-closed defaults)
    cedar/
      .gitkeep                     # Cedar compilation is a secondary target

  fga/
    model.fga                      # OpenFGA authorization model (DSL)
    tuples-test.json               # Test tuples for dev/test
```

**Structure Decision**: The policy engine lives under `services/policy-engine/` as a standalone Python package with its own `pyproject.toml`, following the existing repo structure (`services/policy-engine/.gitkeep` already exists). Ontology schema and pack files live under `ontology/` at the repo root (matching the existing `ontology/schemas/.gitkeep` and `ontology/packs/.gitkeep`). This separation allows the ontology files to be consumed by other services without importing the policy engine.

## OPA Integration Approach

OPA is run as a sidecar process or embedded via the `opa eval` CLI. The `opa_client.py` module wraps subprocess calls for Phase 1; a gRPC or REST integration is a Phase 2 optimization. Rego files are loaded from `ontology/compiled/rego/`. The OPA data document is populated from the ontology graph at evaluation time (data asset labels, endpoint properties).

## OpenFGA Integration Approach

OpenFGA runs as a local process for development (Docker container or direct binary). The `fga/client.py` module uses the official `openfga-sdk` Python package. The authorization model (`model.fga`) defines types for `user`, `agent`, `matter_group`, `data_asset`, and relations for `member`, `walled_from`, and `can_access`. Ethical wall enforcement is a `Check` call: deny if the requesting party's matter group has a `walled_from` relation with the asset's matter group.

## Policy Compilation Pipeline

```
YAML source (human-authored)
  -> yaml_parser.py: parse and validate structure
  -> validator.py: validate ontology references against loaded schema
  -> rego_emitter.py: generate Rego rules
  -> cedar_emitter.py: generate Cedar policies (secondary target)
  -> version stamp + audit record
  -> write to ontology/compiled/rego/ and ontology/compiled/cedar/
```

## Policy Evaluation Pipeline

```
PolicyEvaluationRequest (JSON)
  -> request.py: validate and parse
  -> evaluator.py: orchestrate evaluation
    1. Check OpenFGA relationships (ethical walls, compartments)
       -> If denied: return deny + reason code
       -> If timeout/error: return deny + FAIL_CLOSED reason
    2. Evaluate OPA/Rego compiled policy (if available)
       -> If denied: return deny + reason code
    3. Fall back to ODRL evaluation via SPARQL (if no compiled policy)
       -> If denied: return deny + reason code
    4. Collect duties from all applicable rules
  -> decision.py: construct PolicyDecision
  -> audit/logger.py: write audit record
  -> Return PolicyDecision
```

## Complexity Tracking

No constitution violations identified. The architecture uses only standard open-source components (RDFLib, OPA, OpenFGA, FastAPI) composed in a straightforward pipeline.
