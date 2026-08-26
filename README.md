# Limes

**Same borders, different travellers.**

Limes is a Swiss data-sovereignty control plane for AI and agentic workflows in secrecy-bound professions and SMEs. It sits beneath copilots and agents to classify data, enforce policy, route work to permitted models, and produce regulator-grade evidence — so organisations can use AI without losing control of what crosses which boundary.

Named after the Roman frontier: not a wall that stopped everything, but a guarded line with gates that let trade through under control.

## Architecture

Limes is a seven-layer control plane with an embedded copilot surface:

| Layer | Name | Purpose |
|-------|------|---------|
| 0 | Sovereign Substrate | Swiss-sovereign compute, storage, secrets |
| 1 | Ontology & Policy | W3C DPV/ODRL rules, OPA/Cedar enforcement, OpenFGA ethical walls |
| 2 | Classification & Leak Guard | PII/CID detection, redaction, placeholder substitution |
| 3 | Models & Routing | SLM-first serving, quality-gated escalation |
| 4 | Agent Runtime | LangGraph orchestration, capability-based tool enforcement |
| 5 | Audit & Evidence | PROV-O lineage, Langfuse tracing, immutable logs |
| 6 | Credentials & Attestations | Verifiable credentials, ZK proofs on swiyu/bLink rails |
| 7 | Copilot Surface | AG-UI protocol, embedded sidebar in host applications |

## Target Markets

- **Private banks & EAMs** — client reporting, portfolio summaries, AML/KYC
- **Law firms & in-house legal** — matter-bounded drafting, conflict checks, ethical walls
- **Fiduciaries & auditors** — bookkeeping, tax/compliance, sanctions screening
- **Medical practices** — documentation and admin with no patient-data egress
- **SMEs** — customer service, marketing, scheduling via simplified packs

## Project Structure

```
limes/
├── docs/
│   ├── intent/          # Product intent spec, pitch
│   ├── technical/        # Technical spec, architecture notes
│   └── source/           # Original proposal and PDF
├── ontology/
│   ├── schemas/          # W3C DPV/ODRL/PROV-O ontology definitions
│   └── packs/            # Profession-specific obligation packs
├── services/
│   ├── policy-engine/    # Layer 1 — OPA/Cedar policy evaluation
│   ├── leak-guard/       # Layer 2 — classification, redaction, scanning
│   ├── routing/          # Layer 3 — model selection and routing
│   ├── agent-runtime/    # Layer 4 — workflow orchestration
│   ├── audit/            # Layer 5 — provenance and evidence
│   ├── credentials/      # Layer 6 — VC/ZK attestations
│   └── copilot-surface/  # Layer 7 — AG-UI embedded client
├── evals/
│   ├── golden-sets/      # Reference test cases
│   ├── synthetic/        # Generated edge cases
│   ├── red-team/         # Adversarial test suites
│   └── benchmarks/       # Performance and quality benchmarks
├── apps/
│   ├── copilot/          # Copilot UI application
│   └── admin/            # Admin and monitoring dashboard
├── infra/
│   ├── k8s/              # Kubernetes manifests
│   └── docker/           # Dockerfiles and compose
├── research/             # External references and research notes
├── scripts/              # Build, deploy, and utility scripts
└── .github/workflows/    # CI/CD pipelines
```

## Copilot POC

The POC demonstrates the full pipeline end-to-end with two host app mocks:

### POC Architecture

```
Host Apps (Next.js)        AG-UI SSE         Runtime (FastAPI + LangGraph)
┌──────────────┐                            ┌──────────────────────────┐
│ Bank CRM     │──── POST /api/copilot ────▶│ classify → leak_guard   │
│ :3000        │◀─── SSE limes.stamp ───────│ → route → planner       │
├──────────────┤                            │ → interpreter            │
│ Law Matter   │──── POST /api/copilot ────▶│ → output_scan → respond │
│ :3002        │◀─── SSE limes.stamp ───────│                          │
└──────────────┘                            └─────┬────┬────┬──────────┘
                                                  │    │    │
                                             OPA  │ Ollama │ Langfuse
                                            :8181 │ :11434 │ :3001
```

**CaMeL-lite** — Three-node LangGraph StateGraph:

| Node | Trust | Role |
|---|---|---|
| `privileged_planner` | Trusted | Proposes tool calls from classified request |
| `quarantined_reader` | Untrusted | Processes documents — no tools, no mutation |
| `capability_interpreter` | Deterministic | Checks policy + capability, executes or blocks |

### Quickstart

```bash
# Prerequisites: Python 3.11+, Node.js 18+, Docker

git clone https://github.com/Chunkys0up7/Limes.git
cd Limes

make bootstrap    # Install Python + Node deps
make up           # Start Docker services
make models       # Pull Ollama phi3:mini (~2GB, first time only)
make seed         # Verify fixtures
```

### Demo Scenes

**Scene A — Bank CRM Briefing**

```bash
make demo
# Open http://localhost:3000/clients/4417
# Type: "Prepare a portfolio briefing for the upcoming client meeting"
# Watch passport stamps: classify → leak guard → route → policy → tools → output scan
# All CID (IBAN, AHV, name) redacted — only placeholders in output
```

**Scene B — Law Matter Workspace**

```bash
# Open http://localhost:3002/matters/M-2026-0412
# Ethical wall banner: AUTHORISED for associate.ew7
# Type: "Summarise the opposing party memo and verify the citations"
# Valid citations → green check, fabricated → red X
```

### Test & Eval

```bash
make test    # 67 tests: policy, redaction, workflow, contract, edge cases
make eval    # Policy regression, redaction recall, briefing quality suites
```

### POC File Structure

```
services/runtime/        # LangGraph agent + AG-UI endpoint (67 tests)
  src/graph.py           # StateGraph: classify → leak_guard → route → planner → interpreter → output_scan
  src/nodes/             # planner, reader, interpreter
  src/leakguard/         # Swiss PII scanner (IBAN-CH, AHV-Nr, person names)
  src/policy/            # OPA client, capabilities, ReBAC ethical walls
  src/audit/             # Usage recorder, Langfuse hook
  src/streaming/         # AG-UI SSE endpoint, output scan

apps/host-crm/           # Bank CRM mock (Next.js :3000)
apps/host-matter/        # Law matter workspace mock (Next.js :3002)
policy/                  # OPA Rego bundle
packs/                   # Pack manifests + synthetic fixtures
datasets/                # 9 golden + 2 adversarial eval cases
evals/                   # promptfoo config + 3 eval suites
```

### Key Design Decisions

- **Fail-closed** — Missing classification → block. OPA unreachable → block. No silent fallback.
- **Re-id map isolation** — Re-identification maps never enter LangGraph state or Langfuse traces.
- **Deterministic policy** — OPA Rego (or in-process mirror), not LLM judgment.
- **SLM-first routing** — Default to Ollama local. Frontier API requires gate + human approval.
- **Output scan** — Independent CID re-scan on all tool outputs before streaming to client.

## Implementation Phases

**Phase 1 (0–3 months):** Ontology/policy core, leak-guard gateway, trace/audit spine, eval harness, embedded copilot PoC

**Phase 2 (3–9 months):** SLM routing with quality-gated escalation, agent runtime, banking and law-firm packs, monitoring dashboards

**Phase 3 (9–18 months):** Credential primitives (ZK/VC), professional and SME tiers, expanded pack coverage

## Engineering Principles

- **Eval-first** — every workflow, route, and classifier ships with offline eval suites and release gates
- **Test-driven** — deterministic systems (policy, boundaries, connectors, audit) built under TDD
- **Monitoring-native** — runtime health, policy outcomes, quality drift visible from day one
- **Fail-closed** — sensitive boundaries deny by default
- **SLM-first** — smallest permissible model that clears the quality bar

## License

Proprietary. All rights reserved.
