---
name: usecase-tests
description: Writes and verifies tests from the use case (not implementation details), proves tests catch bugs via safe mutation checks, and reports branch coverage. Use before committing or opening a PR, when writing/fixing/reviewing tests, or when asked for coverage. Do not use for non-code prompts or UI styling checks.
license: MIT
metadata:
  author: mustansirlokhandwala
  version: "0.6.0"
---

# Use-Case Tests

A test written by mirroring the implementation passes even when the code is wrong. Tests come from the **use case** — what a user or caller requires. The code is what's being checked.

## Step 1: Define use cases from the spec & public interface

Inspect the **request, spec, docs, types, and public function signatures** — do **not** read internal branching logic to copy expected outputs. List the behaviors first:

```
Use case: <who> <does what> → <expected result>
- Happy path: <normal input> → <result>
- Edge: <empty, zero, one, boundary, rounding, unicode, duplicates, concurrency/idempotency> → <result>
- Error: <invalid/missing input, dependency/timeout failure> → <error or fallback>
```

- **Bug-fix rule (Red → Green):** When fixing an existing bug, write a reproducing test that **fails** against the current code *before* changing the implementation.
- Work out each **expected value independently** (by hand, spec, or real example). Never run the code and paste its output into the assertion.
- If expected behavior is ambiguous, ask **one** question with your best guess instead of reading the implementation to guess silently.

## Step 2: Write clean, deterministic tests

- Name each test after the behavior: `test_rejects_expired_coupon`, not `test_apply_2`.
- Test through the **public interface**: inputs in, return values and observable side effects out.
- Assert exact results rather than loose checks (`assert result`, `is not None`) or brittle internal call counts.
- **Keep tests deterministic and isolated:** inject or freeze clocks/timezones and random seeds, use temp directories/in-memory stores, never hit live networks, and never rely on wall-clock `sleep()` or test execution order.
- Mock only boundaries you don't own or can't run locally (external APIs, clock, payments).
- Match the repository's existing test framework, folder layout, and style.

## Step 3: Run tests and triage failures honestly

When a test fails, judge against the **use case**, never the code:

- **Code is wrong** → fix the code.
- **Test misunderstood the use case** → fix the test and note why in one line.
- **Spec is unclear** → ask the user.

Never do these to force green:
- weaken an assertion or copy actual output into the expectation
- skip, comment out, or delete a failing test
- silence typechecks/linters (`@ts-ignore`, `noqa`, `eslint-disable`)
- add test-only branches to production code

## Step 4: Prove tests catch real bugs (safe mutation check)

A test that cannot fail proves nothing.

- **If a mutation runner is already installed** (`mutmut`, `stryker`, `cargo-mutants`), run it on the changed module.
- **Otherwise, perform 1–3 targeted manual breaks with strict rollback hygiene:**
  1. Check `git status` / note exact line before editing so you never lose unrelated edits.
  2. Introduce **one small realistic break** in production code (flip `>` to `>=` or `and` to `or`, off-by-one, drop a validation/save line, return early).
  3. Confirm at least one test **fails**. If all pass, strengthen or add the missing test.
  4. Immediately undo the break and verify with `git diff` that **zero deliberate breaks remain**.
  5. Re-run the full relevant test suite (not just the new test) to confirm everything stays green.

## Step 5: Measure branch coverage

Use the project's existing coverage tool, or the language standard:

| Language | Command |
|---|---|
| Python | `pytest --cov=<pkg> --cov-branch --cov-report=term-missing` or `coverage run --branch -m unittest && coverage report -m` |
| JS / TS | `npx vitest run --coverage` or `npx jest --coverage` |
| Go | `go test -cover ./...` |
| Rust | `cargo llvm-cov` |
| Java / Kotlin | JaCoCo via Gradle or Maven |

Report **line and branch coverage on changed files**. Default target is **≥ 80% branch coverage on changed logic** (unless the repo specifies another threshold). Treat every uncovered branch as a question: *"Which real use case hits this?"* — test it or remove dead code. Don't pad coverage with meaningless assertions on pure config/wiring boilerplate.

If no coverage tool is installed, say so and share the install command — don't add dependencies without asking.

## Step 6: Report

```
**Use cases tested**
| Use case | Test | Result |
|---|---|---|
| <behavior> | <test name> | ✅ / ❌ |

**Bug check:** <n> deliberate breaks (or mutation run), <n> caught; working tree verified clean.
**Coverage (changed files):** lines <x>%, branches <y>%. Untested: <use cases, not line numbers>
**Changed to pass:** <code fixes made, test fixes and why, or "none">
```

Keep it to this table and three lines. Show raw test output only if something failed.
