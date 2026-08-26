---
name: "tdd-enforce"
description: "Enforce test-driven development workflow for deterministic systems — verify tests exist and fail before implementation."
argument-hint: "Feature or task being implemented (e.g., 'T012 policy compiler')"
compatibility: "Limes project"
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

This skill enforces the TDD workflow mandated by the Limes constitution (Principle V) for all deterministic systems. It MUST be used when implementing any of the following:

- Policy compilation or evaluation logic
- Boundary decisions (allow/deny, redact/pass, route/block)
- Workflow state machines and transitions
- Connector and adapter implementations
- Audit record creation and export
- Capability token validation
- Citation and reference checks
- Sanctions and KYC logic
- Data lineage functions
- Any code where the output is fully determined by the input (no model/LLM involvement)

## Workflow

### Step 1: Identify the System Under Test

Read the relevant spec and plan to understand:
- What is being built (from `spec.md` user story and task reference)
- The expected inputs and outputs
- The edge cases and error conditions
- The file path where the implementation will go (from `plan.md` project structure)

### Step 2: Write the Test FIRST

Before writing ANY implementation code:

1. Create the test file in the appropriate `tests/` directory (unit, integration, or contract)
2. Write test cases covering:
   - **Happy path**: expected input → expected output
   - **Edge cases**: boundary values, empty inputs, maximum sizes
   - **Error cases**: invalid input → expected error response
   - **Constitution compliance**: fail-closed behavior, deterministic output
3. Use descriptive test names: `test_<action>_<condition>_<expected_result>`

### Step 3: Verify Tests FAIL

Run the tests and confirm they fail with the expected errors (ImportError, AttributeError, or assertion failures — NOT syntax errors in the test itself).

```bash
pytest tests/unit/test_<module>.py -v
```

If tests pass before implementation exists, the tests are not testing the right thing. Fix them.

### Step 4: Implement

Now write the minimum implementation to make the tests pass. Follow the spec exactly — no extra features, no premature abstractions.

### Step 5: Verify Tests PASS

Run the tests again and confirm they all pass:

```bash
pytest tests/unit/test_<module>.py -v
```

### Step 6: Refactor

With passing tests as a safety net, clean up the implementation:
- Remove duplication
- Improve naming
- Simplify logic
- Ensure constitution compliance

Run tests again after refactoring to confirm nothing broke.

## Output

Report the TDD cycle result:
- **Task**: which task was implemented
- **Tests written**: count and file paths
- **Red phase**: confirmation tests failed before implementation
- **Green phase**: confirmation tests pass after implementation
- **Refactor**: what was cleaned up (if anything)
- **Coverage**: which edge cases and error paths are covered

If the user tries to write implementation before tests, STOP and redirect them to write tests first.
