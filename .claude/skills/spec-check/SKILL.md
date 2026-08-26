---
name: "spec-check"
description: "Verify implementation aligns with its spec, plan, and task definition before committing."
argument-hint: "Feature number or task ID (e.g., '001' or 'T018')"
compatibility: "Limes project with specs/ directory"
metadata:
  author: "limes-team"
user-invocable: true
disable-model-invocation: false
---

## User Input

```text
$ARGUMENTS
```

## Scope

Verify that the current implementation matches the requirements defined in the spec, plan, and tasks for the specified feature. This is a pre-commit gate — run it before committing to ensure nothing was missed or diverged.

## Execution

### Step 1: Identify the Feature

Parse the user input to determine which feature spec to check against:
- If a feature number (e.g., `001`, `002`), load `specs/<number>-*/spec.md`, `plan.md`, and `tasks.md`
- If a task ID (e.g., `T018`), find it in the relevant `tasks.md` and load the parent feature's specs
- If empty, check all features with any modified files in the working tree

### Step 2: Load the Spec Artifacts

Read all three files for the feature:
1. `spec.md` — user stories, acceptance scenarios, functional requirements, success criteria
2. `plan.md` — technical context, project structure, constitution check
3. `tasks.md` — task breakdown with file paths and dependencies

### Step 3: Check Implementation Against Spec

For each completed task (or the specified task):

#### Requirements Alignment
- [ ] Every functional requirement (FR-XXX) from spec.md has corresponding implementation
- [ ] Acceptance scenarios (Given/When/Then) are covered by tests
- [ ] Key entities from spec.md exist as Pydantic models or database tables
- [ ] Success criteria are measurable with existing tests or eval suites

#### Plan Compliance
- [ ] File paths match the project structure defined in plan.md
- [ ] Dependencies match the versions specified in plan.md
- [ ] Constitution check items from plan.md are still passing
- [ ] No files created outside the planned structure without justification

#### Task Completion
- [ ] Task description matches what was actually implemented
- [ ] Parallel ([P]) tasks don't modify the same files
- [ ] Dependencies between tasks were respected (no skipped prerequisites)
- [ ] Story tags ([US1], [US2], etc.) map correctly to the spec user stories

### Step 4: Check for Drift

- [ ] No implemented behavior contradicts the spec (extra features, different validation rules, changed data models)
- [ ] No spec requirements are silently dropped
- [ ] If implementation deviated from spec, the deviation is documented and justified
- [ ] Edge cases listed in spec.md are handled in code

### Step 5: Check for Missing Coverage

- [ ] Every user story has at least one test verifying its acceptance scenarios
- [ ] Every functional requirement has at least one test
- [ ] Error/edge cases from spec are covered
- [ ] If eval suites are required (classifiers, prompts, routes), they exist in `evals/suites/`

## Output

Report as a checklist:

```
## Spec Check: [Feature Name]

### Requirements Coverage
- [x] FR-001: Policy evaluation endpoint — implemented in src/api/routes.py:45
- [ ] FR-003: Ethical wall enforcement — NOT YET IMPLEMENTED

### Acceptance Scenarios
- [x] US1 Scenario 1: Given ontology loaded, When policy evaluated... — covered by test_policy_eval.py
- [ ] US2 Scenario 2: ... — NO TEST FOUND

### Structure Compliance
- [x] File paths match plan.md
- [ ] Missing: src/models/obligation.py (defined in plan but not created)

### Verdict: PASS / FAIL (with list of blockers)
```
