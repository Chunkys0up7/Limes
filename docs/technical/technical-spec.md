# Limes Technical Spec

## Purpose

This document defines the technical architecture, subsystem boundaries, engineering principles, functional requirements, and operational requirements for building Limes as a sovereignty control plane for AI and agentic workflows in Swiss secrecy-bound professions and SMEs [file:1][file:2].

## System definition

Limes is a layered AI control plane beneath host applications, copilots, and agents. It classifies data, evaluates policy, enforces deterministic controls at boundaries, routes work across local, sovereign, and permitted external model tiers, records regulator-grade provenance, and presents a user-facing copilot surface as a thin untrusted client [file:1][file:2].

## Technical principles

- AI-native classification, deterministic enforcement [file:1][file:2].
- SLM-first, quality-gated routing [file:1][file:2].
- Embedded surface, trusted runtime [file:1][file:2].
- Provenance by default [file:1][file:2].
- Fail-closed at sensitive boundaries [file:1][file:2].
- Eval-first and monitoring-native engineering [file:1][file:2].
- Continuous hill-climbing and data creation as permanent operating loops [file:1][file:2].

## Reference architecture

### Layer 0: Sovereign substrate

On-prem or Swiss-sovereign compute, storage, secrets, and networking for protected workloads, with optional use of hyperscaler Swiss regions only where policy allows and jurisdictional constraints are explicitly modeled [file:1][file:2].

### Layer 1: Ontology and policy

The machine-readable ontology, policy store, reasoning layer, compiled rules, and relationship controls such as ethical walls and matter compartments [file:1][file:2].

### Layer 2: Classification and leak guard

Semantic and deterministic detection of PII, CID, secrecy-bearing and sensitive data, payload minimization, placeholder substitution, de-identification, output scanning, and re-identification only at the permitted edge [file:1][file:2].

### Layer 3: Models and routing

Local and sovereign model serving, route selection, quality-gated escalation, endpoint eligibility checks, and route decision logging [file:1][file:2].

### Layer 4: Agent runtime

Checkpointed workflow orchestration, privileged and quarantined execution modes, tool-capability enforcement, approval interrupts, and connector mediation [file:1][file:2].

### Layer 5: Audit and evidence

PROV-O style lineage, policy-version stamping, approval lineage, audit exports, retention support, and legal-hold-ready storage patterns [file:1][file:2].

### Layer 6: Credentials and attestations

Consent, sharability, KYC, sanctions, PEP, privilege, and related verifiable claims where pack-relevant, with ledger usage optional and off-chain by default for personal data [file:1][file:2].

### Layer 7: Copilot surface

AG-UI based embedded client surfaces, approval cards, live state and stamp rendering, generative UI, and channel adapters, all treated as untrusted clients of the runtime [file:1][file:2].

## Engineering philosophy

Limes must be built as an evaluation-first and test-driven AI system rather than a prototype hardened after the fact. The source materials already assume measured quality bars, benchmarking, red-teaming, provenance, and gated escalation, so the technical implementation must turn those ideas into explicit architecture and delivery controls [file:1][file:2].

### Evaluation-first development

Every major workflow, pack, route, classifier, prompt, and output path must have offline eval suites, release gates, and online scorecards [file:1][file:2]. No change to routing logic, prompts, pack rules, redaction models, or workflow logic should ship without passing the relevant evaluation harness [file:1][file:2].

### Test-driven development

All deterministic systems must be developed under TDD or equivalent executable-spec practices. This includes policy compilation, boundary decisions, workflow states, connectors, audit exports, capability tokens, citation checks, sanctions logic, and data-lineage functions [file:1][file:2]. Production regressions must first become tests or eval cases before fixes are accepted [file:1][file:2].

### Monitoring as native platform capability

Monitoring is a first-class product feature, not just infrastructure hygiene. The platform must expose runtime health, route behavior, guardrail behavior, policy outcomes, reviewer load, trace quality, redaction performance, retrieval performance, and safety incidents from the first working release [file:1][file:2].

### Continuous hill-climbing and data creation

Hill-climbing and data creation are permanent operating loops. Golden sets, synthetic edge cases, multilingual corpora, red-team cases, reviewer labels, and production-derived anonymized failure examples must be maintained as governed assets and continuously reused to improve prompts, policies, routes, classifiers, and workflow logic [file:1][file:2].

## Subsystems

### Ontology and policy subsystem

Responsibilities:

- Maintain ontology entities and pack schemas [file:1][file:2].
- Evaluate permissions, prohibitions, and duties [file:1][file:2].
- Compile human-authored policy into machine-enforceable form [file:1][file:2].
- Support relation-based controls such as ethical walls and compartments [file:1][file:2].

### Classification and leak-guard subsystem

Responsibilities:

- Detect structured and contextual identifiers [file:1][file:2].
- Apply ontology tags to input, retrieved content, and outputs [file:1][file:2].
- Replace sensitive spans with stable placeholders when required [file:1][file:2].
- Prevent impermissible content from reaching tools, logs, models, or connectors [file:1][file:2].

### Routing subsystem

Responsibilities:

- Maintain route catalog by endpoint class and policy eligibility [file:1][file:2].
- Select smallest permissible model that meets quality thresholds [file:1][file:2].
- Escalate only when eval-backed thresholds and policy permit it [file:1][file:2].
- Emit route decisions into trace and audit systems [file:1][file:2].

### Agent runtime subsystem

Responsibilities:

- Orchestrate workflows with explicit states [file:1][file:2].
- Isolate privileged and quarantined execution contexts [file:1][file:2].
- Enforce tool capabilities and approval boundaries [file:1][file:2].
- Treat MCP and external tools as untrusted boundaries [file:1][file:2].

### Audit and provenance subsystem

Responsibilities:

- Create immutable or tamper-evident run records [file:1][file:2].
- Persist lineage across data, policy, route, approval, and output decisions [file:1][file:2].
- Support customer-safe and regulator-ready exports [file:1][file:2].
- Capture version lineage for prompts, models, policies, workflows, and datasets [file:1][file:2].

### Eval and monitoring subsystem

Responsibilities:

- Manage offline evals and online scorecards [file:1][file:2].
- Link traces to prompt, policy, model, route, and dataset versions [file:1][file:2].
- Expose dashboards, alerts, and reviewer queues [file:1][file:2].
- Support regression discovery and hill-climbing loops [file:1][file:2].

## Evals architecture

### Eval classes

- Unit and property tests for deterministic code.
- Contract tests for APIs, events, and connectors.
- Policy regression suites.
- Retrieval relevance and leakage evals.
- Redaction precision and recall evals.
- Generation quality and formatting evals.
- Agent workflow and tool-abuse evals.
- Prompt-injection and adversarial evals.
- Human-review decision evals.
- Online live scorecards from production traces.

### Eval gates

- Policy changes must pass policy regression suites.
- Prompt and workflow changes must pass quality and safety evals.
- Model upgrades must pass route-specific benchmarks.
- Retrieval changes must pass relevance and leakage tests.
- Redaction changes must pass severity-weighted false-negative thresholds.
- Pack releases must pass golden-set regressions.

### Native tooling direction

Likely core tooling includes Langfuse for tracing and prompt lineage, promptfoo and DeepEval for eval harnessing, Ragas for retrieval and grounded generation, pytest for deterministic tests, and adversarial suites aligned with AgentDojo-style testing patterns, consistent with the source stack direction [file:1][file:2].

## Monitoring requirements

The platform must expose:

- System health: latency, throughput, queue depth, error rates.
- Model health: route frequency, cost, timeout rate, fallback rate.
- Guardrail health: block rate, redaction rate, false-positive and false-negative review signals.
- Policy health: deny trends, override trends, approval-required trends.
- Retrieval health: empty-result rate, freshness lag, leakage incidents.
- Workflow health: completion rate, abandonment, interruption, human-review turnaround.
- Quality health: eval-score drift, reviewer disagreement, golden-set regression changes.
- Security health: prompt-injection attempts, tool-misuse patterns, suspicious connector behavior.

## Continuous improvement loop

1. Capture traces, incidents, reviewer input, and user corrections.
2. Convert them into labeled cases, synthetic cases, adversarial examples, or anonymized failure sets.
3. Re-run offline eval suites and compare to baselines.
4. Promote changes only when quality, safety, and policy metrics improve without unacceptable regressions.
5. Record full lineage of dataset version, prompt version, policy version, model version, and workflow version.

## Functional requirements

- The system shall classify input, retrieved, and output data against ontology dimensions before high-risk actions [file:1][file:2].
- The system shall enforce deterministic controls at tool, model, retrieval, logging, and egress boundaries [file:1][file:2].
- The system shall support pack-specific rules and duties [file:1][file:2].
- The system shall support human approval interrupts for high-risk actions [file:1][file:2].
- The system shall create audit records for each consequential run [file:1][file:2].
- The system shall persist prompt, model, workflow, policy, and dataset lineage for evaluability [file:1][file:2].
- The system shall expose eval suites and online scorecards as native platform features [file:1][file:2].
- The system shall support continuous data creation and benchmark maintenance [file:1][file:2].

## Initial implementation sequence

### Phase 1

- Ontology and policy core.
- Leak-guard gateway.
- Trace and audit spine.
- Eval harness and CI test framework.
- Embedded copilot proof of concept.

### Phase 2

- Local routing and quality-gated escalation.
- Agent runtime with capability interpreter.
- Law-firm and banking pack extensions.
- Native monitoring dashboards and reviewer queues.
- Continuous scorecards from real traces.

### Phase 3

- Credential primitives.
- Professional and SME tiers.
- Expanded pack coverage.
- More formal release gating and continuous-improvement operations.

## Repo recommendation

Suggested top-level repository structure:

- `docs/intent/`
- `docs/technical/`
- `research/`
- `ontology/`
- `packs/`
- `services/`
- `apps/`
- `evals/`
- `datasets/`
- `ops/`
