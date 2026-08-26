<!--
  Sync Impact Report
  Version change: 0.0.0 → 1.0.0
  Added sections: All (initial ratification)
  Removed sections: None
  Follow-up TODOs: None
-->

# Limes Constitution

## Core Principles

### I. Deterministic Enforcement at Every Boundary (NON-NEGOTIABLE)

AI handles semantic ambiguity (classification, routing quality, generation). Boundary decisions — allow/deny, redact/pass, route/block — MUST be deterministic and capability-based. No probabilistic model output may directly control an egress, tool invocation, or data-release decision. OPA/Cedar policies and OpenFGA relationship checks are the enforcement layer; they receive classifications as input but make decisions via compiled rules.

### II. SLM-First, Quality-Gated Routing

Every task MUST be routed to the smallest permissible model that clears a measured quality bar. Frontier APIs are permitted only for de-identified or abstracted payloads where policy explicitly allows cross-border processing. Route decisions MUST be logged with endpoint class, policy version, quality score, and escalation reason.

### III. Fail-Closed at Sensitive Boundaries

If classification confidence is below threshold, policy evaluation fails, or a required approval is missing, the system MUST deny the action. No silent fallback, no best-effort pass-through. The user sees an explicit block with a reason code traceable to the policy rule that fired.

### IV. Eval-First Development (NON-NEGOTIABLE)

No change to routing logic, prompts, pack rules, redaction models, or workflow logic ships without passing the relevant evaluation harness. Every workflow, pack, route, classifier, and output path MUST have offline eval suites, release gates, and online scorecards before it reaches production.

### V. Test-Driven Deterministic Engineering

All deterministic systems MUST be developed under TDD. This includes policy compilation, boundary decisions, workflow state machines, connectors, audit exports, capability tokens, citation checks, sanctions logic, and data-lineage functions. Production regressions MUST first become tests or eval cases before fixes are accepted.

### VI. Provenance by Default

Every consequential AI action MUST produce an immutable audit record with: policy version, data classifications applied, endpoint jurisdiction, route decision rationale, approval chain, and output disposition. Records MUST be exportable in regulator-ready formats aligned with FINMA Guidance 08/2024 and professional bar/FDPIC record-keeping duties.

### VII. Embedded, Not Portal

Limes arrives as a sidebar or embedded component inside the tools professionals already use (CRM, matter workspace, practice system, shop admin). The copilot surface is an untrusted client of the trusted runtime. No standalone portal-first development.

### VIII. Monitoring as Native Capability

Monitoring is a first-class product feature, not infrastructure hygiene. The platform MUST expose runtime health, route behavior, guardrail behavior, policy outcomes, reviewer load, trace quality, redaction performance, and safety incidents from the first working release.

### IX. Continuous Hill-Climbing

Golden sets, synthetic edge cases, multilingual corpora, red-team cases, reviewer labels, and production-derived anonymized failure examples MUST be maintained as governed data assets. Prompts, policies, routing thresholds, classifiers, and workflow logic MUST be continuously improved through these assets — not treated as one-off setup.

## Security and Compliance Constraints

- Swiss data sovereignty MUST be the default posture. Protected workloads run on Swiss-sovereign compute (Swisscom, Infomaniak, Exoscale) or on-premises.
- Criminal-law secrecy obligations (Art. 47 Banking Act, Art. 321 Swiss Criminal Code) and the revised FADP are first-class design constraints, not afterthoughts.
- Personal data MUST NOT be placed on-chain. Ledger usage is optional and restricted to non-personal attestation hashes.
- All secrets (API keys, tokens, certificates) MUST be managed through OpenBao or equivalent vault, never in environment variables or config files.
- Container isolation (Kata Containers or equivalent) MUST be used for untrusted model execution contexts.

## Development Workflow

- Every PR MUST reference the spec, plan, or task it addresses.
- Every service MUST have contract tests that validate its API surface before integration tests run.
- Schema changes to the ontology MUST pass policy regression suites before merge.
- Model upgrades MUST pass route-specific benchmarks and quality evals before deployment.
- Pack releases MUST pass golden-set regressions for their profession.
- Code review MUST verify constitution compliance. Violations require explicit justification and governance-level sign-off.

## Governance

This constitution supersedes all other development practices for the Limes project. Amendments require:

1. A written proposal documenting the change and its rationale.
2. Review against existing principles for conflicts.
3. Version bump following semantic versioning (MAJOR for principle removal/redefinition, MINOR for additions, PATCH for clarifications).
4. Update to the Sync Impact Report at the top of this file.

**Version**: 1.0.0 | **Ratified**: 2026-08-26 | **Last Amended**: 2026-08-26
