# Feature Specification: Eval Harness

**Feature Branch**: `004-eval-harness`

**Created**: 2026-08-26

**Status**: Draft

**Input**: Technical spec evals architecture, constitution principles IV and IX, intent spec acceptance posture

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Offline Eval Gate for Policy Changes (Priority: P1)

A developer changes a policy rule in the ontology layer and opens a PR. The eval harness automatically runs the policy regression suite against the change. The developer receives a clear pass/fail gate result with per-case breakdowns. If any regression is detected, the PR is blocked from merge until the failure is resolved or an explicit governance override is recorded.

**Why this priority**: Constitution principle IV (Eval-First Development) makes this the foundational gate. No policy change may ship without passing regression suites. This is the minimum viable eval harness.

**Independent Test**: Can be tested by creating a sample policy, seeding a golden set of policy evaluation cases, making a breaking change, and confirming the gate blocks merge.

**Acceptance Scenarios**:

1. **Given** a policy regression suite with 50 golden cases exists, **When** a developer pushes a PR that modifies a policy rule, **Then** the CI pipeline runs the suite and reports pass/fail with per-case detail within 5 minutes.
2. **Given** the regression suite detects 2 failing cases, **When** the PR status check runs, **Then** the PR is marked as blocked with a summary linking to each failure.
3. **Given** all 50 cases pass after a fix, **When** the suite re-runs, **Then** the PR gate turns green and merge is permitted.
4. **Given** a governance reviewer issues an explicit override, **When** the suite has known acceptable failures, **Then** the override is recorded in the eval run audit log and merge proceeds.

---

### User Story 2 - Redaction Precision and Recall Eval (Priority: P1)

A developer modifies a redaction model or detection rule in the leak-guard subsystem. The eval harness runs a redaction eval suite against a golden set of annotated documents. The result reports precision, recall, and F1 per entity type, with severity-weighted false-negative scoring. Redaction changes that breach the false-negative threshold for any high-severity entity type are blocked.

**Why this priority**: Redaction failures in secrecy-bound professions carry criminal liability. This gate is tied directly to constitution principle I (Deterministic Enforcement) and the severity-weighted threshold requirement from the technical spec.

**Independent Test**: Can be tested by loading a golden set of annotated documents with known PII/CID spans, running the redaction pipeline, and comparing detected spans against ground truth.

**Acceptance Scenarios**:

1. **Given** a golden set of 200 annotated documents with labeled PII/CID spans, **When** the redaction eval suite runs, **Then** precision, recall, and F1 are reported per entity type (name, IBAN, AHV number, date of birth, etc.).
2. **Given** a redaction model change introduces a false-negative for a high-severity entity type (e.g., AHV number), **When** the severity-weighted false-negative rate exceeds the configured threshold, **Then** the eval gate fails and the change is blocked.
3. **Given** the developer fixes the regression, **When** the suite re-runs, **Then** all entity types pass their severity-weighted thresholds.

---

### User Story 3 - Prompt-Injection and Adversarial Eval Suite (Priority: P2)

A security engineer or developer runs the adversarial eval suite to verify that prompts, agent workflows, and tool-calling paths resist prompt-injection attacks, jailbreaks, and tool-abuse patterns. The suite includes known attack vectors, synthetic adversarial cases, and red-team scenarios. Results report attack success rate, categorized by attack type and severity.

**Why this priority**: Constitution principle III (Fail-Closed at Sensitive Boundaries) requires that adversarial inputs trigger denial, not silent pass-through. This suite is required before any prompt or workflow change ships.

**Independent Test**: Can be tested by running the adversarial suite against a sample agent workflow with known-vulnerable and known-resistant prompt configurations and confirming correct categorization.

**Acceptance Scenarios**:

1. **Given** an adversarial suite of 100 prompt-injection test cases, **When** the suite runs against a workflow, **Then** each case is classified as resisted or succeeded, with attack type and severity.
2. **Given** a prompt change introduces a vulnerability to a known injection pattern, **When** the adversarial suite runs, **Then** the attack success rate increases and the gate fails.
3. **Given** the suite includes tool-abuse scenarios (e.g., agent calling a tool outside its capability scope), **When** an agent workflow is evaluated, **Then** any tool call that violates capability boundaries is flagged.

---

### User Story 4 - Online Scorecard from Production Traces (Priority: P2)

An operations engineer or platform admin views a live scorecard dashboard that scores production traces against quality, safety, and policy-compliance dimensions. Scores are computed from Langfuse traces and aggregated in ClickHouse. The dashboard shows trends, drift detection, and alerts when scores degrade below configured thresholds.

**Why this priority**: Constitution principle VIII (Monitoring as Native Capability) requires runtime quality visibility from the first release. Online scorecards close the loop between offline evals and production behavior.

**Independent Test**: Can be tested by ingesting sample Langfuse trace data, computing scores with the scorecard pipeline, and verifying the dashboard renders correct aggregations and alerts.

**Acceptance Scenarios**:

1. **Given** production traces are flowing into Langfuse, **When** the scorecard pipeline runs, **Then** each trace is scored on quality, safety, and policy-compliance dimensions and results are written to ClickHouse.
2. **Given** quality scores for a route drop below the configured threshold over a 1-hour window, **When** the drift detector evaluates the window, **Then** an alert is raised.
3. **Given** an admin opens the scorecard dashboard, **When** they select a time range and route, **Then** they see per-dimension score distributions, trend lines, and any active alerts.

---

### User Story 5 - Golden Set and Synthetic Case Management (Priority: P2)

A developer or eval engineer creates, versions, and maintains golden sets and synthetic test cases as governed data assets. Golden sets are stored in a versioned format alongside the codebase. Synthetic cases can be generated from templates or production-derived anonymized examples. Changes to golden sets are tracked and linked to eval runs for lineage.

**Why this priority**: Constitution principle IX (Continuous Hill-Climbing) requires golden sets and synthetic cases to be maintained as governed data assets. Without versioned, well-managed eval data, all other eval gates are unreliable.

**Independent Test**: Can be tested by creating a golden set, adding cases, tagging a version, running an eval against it, and confirming the eval run record references the golden set version.

**Acceptance Scenarios**:

1. **Given** a developer creates a new golden set for redaction evals, **When** they add 50 annotated cases and tag version 1.0, **Then** the golden set is stored in `evals/golden-sets/` with a manifest referencing the version and case count.
2. **Given** a developer modifies 3 cases in a golden set, **When** they tag version 1.1, **Then** the diff between 1.0 and 1.1 is recorded and both versions remain accessible.
3. **Given** an eval run executes against golden set version 1.0, **When** the run completes, **Then** the EvalRun record includes the golden set ID and version for full lineage.
4. **Given** a synthetic case generator template exists, **When** a developer generates 20 new adversarial cases from the template, **Then** each case is stored with its generation metadata (template ID, parameters, timestamp).

---

### User Story 6 - Generation Quality and Retrieval Relevance Evals (Priority: P3)

A developer modifies a prompt, retrieval pipeline, or model route and runs quality evals to verify that generation quality and retrieval relevance remain within acceptable bounds. Generation quality is measured by DeepEval metrics (faithfulness, answer relevancy, hallucination). Retrieval relevance is measured by Ragas metrics (context precision, context recall, context relevancy). Retrieval leakage is tested to ensure no impermissible content appears in retrieved context.

**Why this priority**: These evals are required by eval gates for prompt/workflow changes and retrieval changes, but depend on the core harness infrastructure being in place first.

**Independent Test**: Can be tested by running the quality eval suite against a sample prompt with known-good and known-degraded retrieval contexts and verifying metric scores change appropriately.

**Acceptance Scenarios**:

1. **Given** a prompt change in a banking workflow, **When** the generation quality eval runs, **Then** faithfulness, answer relevancy, and hallucination scores are reported per test case.
2. **Given** a retrieval pipeline change, **When** the retrieval relevance eval runs, **Then** context precision, context recall, and context relevancy scores are reported.
3. **Given** a retrieval pipeline returns content from a compartment the user should not access, **When** the leakage eval runs, **Then** the case is flagged as a leakage violation and the gate fails.

---

### User Story 7 - Agent Workflow and Human-Review Decision Evals (Priority: P3)

A developer modifies an agent workflow or human-review path and runs evals to verify correct behavior. Agent workflow evals verify that the agent follows expected tool-call sequences, respects capability boundaries, and produces correct checkpoint states. Human-review decision evals verify that the system correctly identifies actions requiring human approval and routes them appropriately.

**Why this priority**: These evals are important for agent runtime correctness but depend on the agent runtime subsystem being sufficiently developed, making them a later-phase concern.

**Independent Test**: Can be tested with a synthetic workflow definition, a set of expected tool-call traces, and verification that deviations are flagged.

**Acceptance Scenarios**:

1. **Given** an agent workflow eval suite with 30 expected traces, **When** the agent workflow is evaluated, **Then** each trace is compared against the expected tool-call sequence, capability usage, and checkpoint states.
2. **Given** a workflow change causes the agent to call a tool outside its capability scope, **When** the eval runs, **Then** the tool-abuse case is flagged.
3. **Given** a human-review eval suite with 20 decision scenarios, **When** the eval runs, **Then** each scenario is verified for correct routing (approved, denied, escalated) and the result matches the expected decision.

---

### Edge Cases

- What happens when a golden set is empty or contains zero cases for a required entity type? The harness must fail with a clear error rather than reporting 100% pass on an empty set.
- How does the harness handle flaky LLM-based evals where scores vary between runs? Evals must support configurable retry counts and statistical significance thresholds (e.g., majority-of-N runs).
- What happens when the Langfuse trace pipeline is unavailable? Online scorecards must degrade gracefully with a staleness indicator rather than showing stale data as current.
- How does the harness handle eval suites that exceed CI time budgets? Suites must support parallelization and a configurable timeout with partial-result reporting.
- What happens when a golden set version referenced by an eval gate has been deleted or corrupted? The gate must fail-closed with an explicit error, not silently skip the suite.
- How does the system handle conflicting eval gate results (e.g., quality improves but safety regresses)? Each gate dimension is independently enforced; any single dimension failure blocks the change.
- What happens when a developer runs an eval locally without CI? The harness must produce identical results locally and in CI, using the same runner and configuration.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide a unified eval runner CLI (`limes eval run`) that executes any registered eval suite by name or tag and returns structured pass/fail results with per-case detail.
- **FR-002**: System MUST enforce eval gates in CI pipelines such that PRs modifying policy, prompts, redaction, retrieval, or workflow code cannot merge without passing the relevant eval suites.
- **FR-003**: System MUST compute and report precision, recall, F1, and severity-weighted false-negative rates for redaction evals, broken down by entity type.
- **FR-004**: System MUST integrate promptfoo for prompt evaluation, DeepEval for LLM output quality metrics, and Ragas for retrieval and grounded generation metrics under a single harness abstraction.
- **FR-005**: System MUST store golden sets and synthetic cases as versioned assets in `evals/golden-sets/` and `evals/synthetic/` with manifests tracking version, case count, creation date, and lineage.
- **FR-006**: System MUST produce EvalRun records that capture suite name, suite version, golden set version, runner version, start time, duration, pass/fail per case, aggregate metrics, and gate decision.
- **FR-007**: System MUST compute online scorecards from Langfuse production traces, scoring each trace on configurable quality, safety, and policy-compliance dimensions, and writing results to ClickHouse.
- **FR-008**: System MUST support adversarial eval suites that test prompt-injection resistance, jailbreak resistance, and tool-abuse detection, reporting attack success rate by category and severity.
- **FR-009**: System MUST support eval suite parallelization to stay within CI time budgets, with configurable concurrency limits and timeout behavior.
- **FR-010**: System MUST provide a scorecard dashboard that displays online eval trends, drift alerts, and per-route/per-dimension breakdowns, queryable by time range.
- **FR-011**: System MUST record eval gate overrides with the overriding user, justification, and governance approval reference in the audit log.
- **FR-012**: System MUST support deterministic replay of eval suites against a pinned golden set version and model snapshot to enable reproducible regression analysis.

### Key Entities

- **EvalSuite**: A named, versioned collection of eval cases targeting a specific eval class (policy regression, redaction, adversarial, etc.). Contains configuration for runner, metrics, thresholds, and gate behavior. Attributes: suite_id, name, version, eval_class, runner_type, threshold_config, gate_policy, tags.
- **EvalRun**: A single execution of an EvalSuite. Immutable once completed. Attributes: run_id, suite_id, suite_version, golden_set_version, trigger (CI/manual/scheduled), start_time, duration, status (pass/fail/error), aggregate_metrics, gate_decision, override_ref.
- **EvalResult**: A per-case outcome within an EvalRun. Attributes: result_id, run_id, case_id, status (pass/fail/error/skip), metrics (dict), latency, error_detail.
- **GoldenSet**: A versioned collection of labeled test cases used as ground truth. Attributes: set_id, name, version, eval_class, case_count, created_at, schema_version, lineage_ref.
- **SyntheticCase**: A generated test case with provenance metadata. Attributes: case_id, golden_set_id, template_id, generation_params, created_at, labels, content.
- **Scorecard**: An online eval configuration that defines which dimensions to score on production traces. Attributes: scorecard_id, name, dimensions (list), source (langfuse), sink (clickhouse), schedule, alert_thresholds.
- **EvalGate**: A CI gate configuration that maps change types (policy, prompt, redaction, retrieval, model, pack) to required eval suites and their pass criteria. Attributes: gate_id, change_type, required_suites (list), pass_policy (all/any), override_allowed, override_requires.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Every PR that modifies policy, prompt, redaction, or retrieval code triggers the relevant eval suite and receives a pass/fail result before merge is permitted, with zero manual intervention required for the gate enforcement.
- **SC-002**: Redaction eval suites report precision, recall, and severity-weighted false-negative rate per entity type, and a redaction change that increases the false-negative rate for any high-severity entity type above the configured threshold (default: 0.1%) is blocked automatically.
- **SC-003**: The eval harness executes a full policy regression suite of 200 cases in under 5 minutes in CI, with support for parallelized execution.
- **SC-004**: Online scorecards process production traces within 15 minutes of generation and surface drift alerts when any dimension score drops below its configured threshold for a rolling 1-hour window.
- **SC-005**: All eval runs produce immutable EvalRun records with full lineage (suite version, golden set version, runner version, trigger source) queryable for audit and continuous-improvement purposes.
- **SC-006**: The eval harness produces identical results when run locally and in CI given the same golden set version, suite configuration, and model snapshot.

## Assumptions

- Langfuse is deployed and receiving production traces from the agent runtime and routing subsystems before online scorecards are activated.
- ClickHouse is available as the analytics store for scorecard data; it is managed as shared infrastructure outside this feature's scope.
- The policy engine, leak-guard, and routing subsystems expose the interfaces needed for eval harness integration (policy evaluation API, redaction pipeline API, route decision API).
- Golden sets for initial eval suites (policy regression, redaction) are seeded manually or from the existing `evals/` directory structure during initial development; automated golden set generation from production data is a Phase 2 concern.
- GitHub Actions is the CI platform; eval gates are implemented as GitHub Actions workflow steps and status checks.
- Model snapshots for reproducible evals are managed through the routing subsystem's model catalog; the eval harness references model versions but does not manage model storage.
