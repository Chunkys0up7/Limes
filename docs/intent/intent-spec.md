# Limes Intent Spec

## Purpose

This document defines the product intent, scope, users, workflows, ontology, business use, and requirements for Limes as the pre-technical specification that precedes detailed solution engineering [file:1][file:2].

## Product definition

Limes is an ontology-driven sovereignty and information-flow control plane for AI and agentic workflows in Swiss secrecy-bound professions and SMEs, delivered as an embedded copilot layer inside existing systems rather than as a standalone portal [file:1][file:2]. It classifies sensitive data, applies pack-specific duties and constraints, enforces deterministic controls at every sensitive boundary, routes work to permitted model tiers, and produces regulator-grade provenance for each AI action [file:1][file:2].

## Intent

Limes exists to let organizations use AI productively without allowing uncontrolled disclosure, unlawful cross-border processing, unreviewable agent behavior, or undocumented AI activity in protected workflows [file:1][file:2]. The product is designed for environments where secrecy, confidentiality, fiduciary duty, or personal liability attach to the handling of data and the decisions made around it [file:1][file:2].

## Core principles

- Embedded, not portal-first: users meet Limes inside CRM, matter workspaces, practice systems, and SME admin software rather than in a separate destination app [file:1][file:2].
- AI-native classification, deterministic enforcement: semantic ambiguity is handled with AI, but boundary decisions and capabilities are enforced deterministically [file:1][file:2].
- SLM-first, quality-gated routing: tasks go to the smallest permissible model that clears the measured quality bar [file:1][file:2].
- Evidence by default: every consequential run and boundary decision must be auditable and reviewable [file:1][file:2].
- Eval-first product development: every workflow, pack, route, and control path must have evals and regression gates [file:1][file:2].
- Test-driven deterministic engineering: policy logic, workflow states, connectors, exporters, and capabilities must be built under tests [file:1][file:2].
- Native monitoring: runtime health, policy health, quality drift, review load, routing behavior, and redaction behavior must be visible from day one [file:1][file:2].
- Continuous hill-climbing and data creation: prompts, policies, routing thresholds, synthetic cases, reviewer labels, and failure corpora are ongoing operational assets, not one-off setup tasks [file:1][file:2].

## Users and buyers

### Buying roles

- Private banks and EAMs [file:1][file:2].
- Law firms and in-house legal teams [file:1][file:2].
- Fiduciaries and auditors [file:1][file:2].
- Medical and health-adjacent practices [file:1][file:2].
- Channel partners serving SMEs, including ERP vendors, telcos, and fiduciaries [file:1][file:2].

### User roles

- Frontline professionals who use copilots in context [file:1][file:2].
- Reviewers and approvers who handle high-risk actions [file:1][file:2].
- Tenant and platform administrators [file:2].
- Risk, audit, and supervisory stakeholders who consume evidence [file:1][file:2].

## Scope

In scope:

- Data classification and secrecy-aware labeling [file:1][file:2].
- Policy evaluation and deterministic boundary enforcement [file:1][file:2].
- Model routing and escalation control [file:1][file:2].
- Agent runtime control and capability governance [file:1][file:2].
- Provenance, evidence, and audit exports [file:1][file:2].
- Embedded copilot surfaces [file:1][file:2].
- Credential and attestation primitives where justified [file:1][file:2].
- Native evaluation, monitoring, and continuous-improvement loops [file:1][file:2].

Out of scope:

- A general-purpose standalone chat product [file:1][file:2].
- A replacement system of record for CRM, ERP, DMS, or medical practice systems [file:1][file:2].
- A blockchain-first offering; ledger use remains optional and narrow [file:1][file:2].

## Workflow model

Canonical run lifecycle:

1. User initiates a request from a host system [file:1][file:2].
2. Context and data are classified against ontology dimensions such as secrecy, privilege, consent, profiling risk, purpose, and criticality [file:1][file:2].
3. The policy engine computes permissions, prohibitions, and duties [file:1][file:2].
4. The leak guard minimizes, redacts, pseudonymizes, or blocks sensitive content [file:1][file:2].
5. The routing layer selects the smallest permissible model that meets the task quality bar [file:1][file:2].
6. The agent runtime executes under capability-bounded controls [file:1][file:2].
7. Output is scanned and re-identified only at the final permitted edge if allowed [file:1][file:2].
8. Provenance and audit records are written with policy version, endpoint, approvals, and decisions [file:1][file:2].
9. Trace data and reviewer outcomes feed the eval and hill-climbing loop [file:1][file:2].

## Ontology

The ontology is the canonical representation of what data is, who may act on it, for what purpose, on which endpoint, under which duties, and with what resulting evidence [file:1][file:2]. Secrecy, privacy, privilege, profiling risk, transfer status, supervisory criticality, and purpose must remain orthogonal dimensions, not one overloaded label [file:1][file:2].

### Core domains

- Data assets [file:1][file:2].
- Parties and roles [file:2].
- Purposes [file:2].
- Endpoints and model destinations [file:2].
- Permissions, prohibitions, and duties [file:1][file:2].
- Provenance and audit records [file:1][file:2].
- Credentials and sharability attestations [file:1][file:2].
- Eval assets including golden sets, synthetic cases, adversarial suites, and reviewer labels [file:1][file:2].

## Business use

### Financial institutions

Client reporting, portfolio summaries, AML and KYC support, advisory preparation, and controlled service workflows with CID-safe handling and auditability [file:1][file:2].

### Legal and in-house counsel

Matter-bounded drafting, legal research, due diligence, conflict checking, ethical walls, citation verification, and privilege-sensitive workflow support [file:1][file:2].

### Fiduciaries and auditors

Bookkeeping, tax and compliance assistance, sanctions and KYC tasks, and channel delivery into the SME segment [file:1][file:2].

### Medical practices

Highly restricted documentation and administrative support with no impermissible patient-data egress and strong review constraints [file:1][file:2].

### SMEs

Customer service, marketing support, scheduling, hospitality workflows, and export screening through simplified packs and channel distribution [file:1][file:2].

## Functional requirements

- The system shall classify data before high-risk processing occurs [file:1][file:2].
- The system shall enforce deterministic control at model, tool, retrieval, logging, and egress boundaries [file:1][file:2].
- The system shall support pack-specific duties and human-review paths [file:1][file:2].
- The system shall create provenance and audit records for all consequential actions [file:1][file:2].
- The system shall support measured model routing and escalation [file:1][file:2].
- The system shall provide native evals, scorecards, and regression suites per workflow and pack [file:1][file:2].
- The system shall support continuous data creation and benchmark maintenance [file:1][file:2].
- The system shall expose native monitoring across runtime, policy, quality, and safety dimensions [file:1][file:2].

## Acceptance posture

The product intent is only satisfied if Limes is treated as a living control plane with built-in monitoring, evaluation, review, and improvement loops. A static “ship once and tune later” posture is not consistent with the product defined in the source documents [file:1][file:2].
