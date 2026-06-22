---
name: bdd-tdd-test-design
description: Use when writing, reviewing, or refactoring tests with a TDD plus BDD approach, preferring behavior-focused Django/pytest tests over unit tests unless unit tests are truly necessary.
---

# BDD/TDD Test Design

Use this skill when adding or changing tests. Start from the expected behavior, write or identify the failing test first when practical, then implement the smallest code change that satisfies the behavior.

## Testing Approach

- Prefer BDD-style tests that exercise observable behavior through the same boundary a user, API client, task, importer, exporter, analyzer, or domain workflow uses.
- Avoid narrow unit tests unless the behavior cannot be tested cleanly through BDD-style coverage, or the unit has complex logic that would be impractical or brittle to reach from a higher-level scenario.
- Use TDD flow for new behavior:
  - Define the behavior and edge case.
  - Add the failing test.
  - Implement the smallest production change.
  - Refactor while keeping the test green.
- For bug fixes, write a regression test that fails before the fix whenever feasible.
- Prefer testing financial outcomes and domain state changes over testing private implementation details.

## Naming

- Name tests in this shape:
  - `test_given_when_then`
- Match the project's existing scenario naming style, which often uses compact camelCase phrases:
  - `test_portfolioExists_createAPICalled_securityDepositCreated`
  - `test_portfolioManagerWithData_callPerformanceChartAPIWithStartAndEndDateFilter_correctDataReturned`
  - `test_longCallOptionExists_settlementAPICalledWithInvalidInputs_errorReturned`
- Keep each part meaningful:
  - Given: existing state or fixture setup.
  - When: action under test.
  - Then: expected behavior or result.
- Do not include given, when or then in the test name. this is not acceptable for example:
  - `test_givenExpenseAccount_whenGetCodePrefixCalled_thenLocalizedValuesReturned`

## Local Test Style

- Look at neighboring tests before writing a new one; mirror their fixtures, API client helpers, snapshot style, and assertion patterns.
- Prefer existing fixture modules and builders over creating duplicate setup.
- For API behavior, test through API calls when possible and assert response status, payload, permissions, filtering, ordering, and side effects.
- For model/domain behavior, assert the resulting portfolio actions, balance changes, security changes, receivables, statistics, or exported rows that users rely on.
- For financial calculations, assert concrete numeric outputs and important invariants; avoid vague truthy assertions.
- For exports and reports, verify both the produced artifact and the underlying data rows when the existing tests do so.
- Use snapshots to ensure the exact output is always generated, mainly for API responses and similarly stable serialized outputs.
- Do not use snapshots as the primary way to test business logic. Some existing tests do this incorrectly; prefer explicit assertions for domain rules, financial calculations, state transitions, and invariants.
- Update snapshots only when the output change is intentional and explain the exact output change.

## When Unit Tests Are Acceptable

- A pure calculation or parser has many edge cases that are hard to drive through an API/workflow test.
- A boundary dependency such as Redis, market data, external import files, or a broker integration would make the behavior test slow or brittle.
- A regression needs a precise edge case that would require excessive fixture setup at a higher level.
- The unit test still uses domain language and asserts behavior, not internal call sequences.

## Review Checklist

- Does the test name clearly communicate given, when, and then?
- Would this test fail for the intended bug or missing behavior?
- Is the test exercising the most useful behavior boundary available?
- Does the test avoid overspecifying private methods, incidental ordering, or implementation details?
- Are financial amounts, dates, commissions, permissions, and edge cases asserted explicitly?
- If mocks are used, are they limited to true boundaries rather than hiding the behavior under test?

## Output Expectations

- Mention whether the test is BDD-style or why a unit test was necessary.
- Name the existing tests or fixture patterns used as guidance.
- When adding production code after a test, keep the implementation scoped to making the behavior pass.


## Test Library and testing conventions of this project
- Always use pytest, never use unittest for new tests.
- there are some tests in the project that are written by unittests, those should be removed and replaced by pytest over time. but do not change them from unittest to pytest unless asked specifically.
- always put test cases inside a class, do not leave tests as functions without a class.