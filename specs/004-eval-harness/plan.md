# Implementation Plan: Eval Harness

**Branch**: `004-eval-harness` | **Date**: 2026-08-26 | **Spec**: `specs/004-eval-harness/spec.md`

**Input**: Feature specification from `specs/004-eval-harness/spec.md`

## Summary

The Eval Harness is a cross-cutting subsystem that enforces the project's eval-first development principle. It provides a unified framework for running offline eval suites (policy regression, redaction precision/recall, generation quality, prompt-injection adversarial, agent workflow), managing versioned golden sets and synthetic test cases, enforcing CI eval gates that block merges when quality regresses, and powering online scorecards from production traces via Langfuse. The harness integrates promptfoo for prompt/LLM evaluation, DeepEval for output quality scoring, Ragas for retrieval and grounded generation, and pytest for deterministic tests.

## Technical Context

**Language/Version**: Python 3.11+

**Primary Dependencies**:

| Package | Version | Purpose |
|---------|---------|---------|
| promptfoo | >=0.95 | Prompt/LLM evaluation framework (CLI + Python API) |
| deepeval | >=1.5 | LLM output quality metrics (faithfulness, relevance, toxicity) |
| ragas | >=0.2 | Retrieval and grounded generation evaluation |
| pytest | >=8.3 | Deterministic test runner and eval suite executor |
| pytest-asyncio | >=0.24 | Async test support |
| langfuse | >=2.50 | Online scorecard data source (production traces) |
| clickhouse-connect | >=0.8 | Eval analytics storage and querying |
| pydantic | >=2.9 | Eval configuration and result models |
| pyyaml | >=6.0 | YAML configuration for eval suites |
| typer | >=0.12 | CLI for eval runner commands |
| rich | >=13.9 | CLI output formatting and progress display |

**Storage**: ClickHouse for eval run analytics and time-series score tracking; filesystem (JSONL/YAML) for golden sets and synthetic cases; Langfuse for production trace data

**Testing**: pytest (the harness itself is tested with pytest; it also uses pytest as the runner for deterministic eval suites)

**Target Platform**: Developer machines (local eval runs), CI/CD (GitHub Actions gate), production (online scorecards)

**Project Type**: Library + CLI tool

**Performance Goals**: Single eval suite run < 5 minutes for 500-case golden set; CI gate decision < 10 minutes; online scorecard refresh < 60 seconds

**Constraints**: Eval results must be versioned and reproducible; golden sets are governed data assets with change review requirements

## Constitution Check

| Principle | Status | Notes |
|-----------|--------|-------|
| I. Deterministic Enforcement | PASS | Eval gates are deterministic pass/fail based on threshold comparison |
| II. SLM-First Routing | N/A | Eval harness evaluates routes, does not perform routing |
| III. Fail-Closed | PASS | CI gate blocks merge when eval fails — no override without governance |
| IV. Eval-First | PASS | This IS the eval-first subsystem |
| V. TDD | PASS | Harness itself built under TDD |
| VI. Provenance | PASS | Every eval run records dataset version, prompt version, model version |
| VII. Embedded | N/A | Developer/CI tool, no end-user UI |
| VIII. Monitoring | PASS | Online scorecards are the monitoring layer for quality |
| IX. Hill-Climbing | PASS | Golden set versioning and regression tracking enable continuous improvement |

## Project Structure

### Documentation

```text
specs/004-eval-harness/
├── spec.md
├── plan.md
└── tasks.md
```

### Source Code

```text
evals/
├── framework/
│   ├── __init__.py
│   ├── config.py                    # EvalConfig, SuiteConfig, GateConfig models
│   ├── models.py                    # EvalRun, EvalResult, EvalMetric, EvalVerdict
│   ├── runner.py                    # EvalRunner — orchestrates suite execution
│   ├── gate.py                      # EvalGate — threshold comparison, pass/fail decision
│   ├── reporters/
│   │   ├── __init__.py
│   │   ├── console_reporter.py      # Rich CLI output
│   │   ├── json_reporter.py         # JSON report file
│   │   └── ci_reporter.py           # GitHub Actions annotations
│   ├── loaders/
│   │   ├── __init__.py
│   │   ├── golden_set_loader.py     # Load and validate golden set JSONL files
│   │   └── synthetic_loader.py      # Load synthetic test cases
│   ├── scorecards/
│   │   ├── __init__.py
│   │   ├── langfuse_source.py       # Pull production traces from Langfuse
│   │   ├── scorecard_builder.py     # Compute online metrics from traces
│   │   └── clickhouse_sink.py       # Write scorecard metrics to ClickHouse
│   └── cli.py                       # Typer CLI: `limes-eval run`, `limes-eval gate`, `limes-eval scorecard`
├── suites/
│   ├── policy_regression/
│   │   ├── suite.yaml               # Suite configuration
│   │   └── test_policy_regression.py # pytest-based policy regression tests
│   ├── redaction/
│   │   ├── suite.yaml
│   │   └── test_redaction_quality.py
│   ├── generation/
│   │   ├── suite.yaml
│   │   └── test_generation_quality.py
│   ├── adversarial/
│   │   ├── suite.yaml
│   │   └── test_prompt_injection.py
│   └── retrieval/
│       ├── suite.yaml
│       └── test_retrieval_quality.py
├── golden-sets/
│   ├── README.md                    # Golden set governance and versioning rules
│   ├── policy-regression-v1.jsonl
│   ├── swiss-pii-v1.jsonl
│   └── generation-quality-v1.jsonl
├── synthetic/
│   └── README.md
├── red-team/
│   └── README.md
├── benchmarks/
│   └── README.md
├── pyproject.toml
└── tests/
    ├── unit/
    │   ├── test_runner.py
    │   ├── test_gate.py
    │   ├── test_golden_set_loader.py
    │   └── test_reporters.py
    └── integration/
        ├── test_cli.py
        └── test_scorecard_pipeline.py
```

### CI Integration

```text
.github/workflows/
└── eval-gate.yml                    # GitHub Actions workflow: run eval suites on PR, block merge on failure
```

**Structure Decision**: Library + CLI in `evals/framework/` with eval suites as sibling directories. Golden sets stored as versioned JSONL alongside the suites. The framework is importable by other services for programmatic eval execution.

## Complexity Tracking

No constitution violations. The multiple eval backends (promptfoo, DeepEval, Ragas, pytest) are justified because each covers a distinct eval class that the others cannot.
