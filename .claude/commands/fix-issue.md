# Fix Automation Issues (pytest-bdd + Playwright Python)

## Purpose

Analyze test failures and automatically repair automation issues without weakening test quality.

Never remove assertions to make tests pass.

Never replace failures with `time.sleep` or blanket waits.

Never mask failures with `pytest-rerunfailures` or similar retry plugins.

---

## Usage

```
/fix-issue
```

or

```
/fix-issue tests/step_defs/test_login.py
```

or

```
/fix-issue features/login.feature
```

or by tag

```
/fix-issue -m smoke
```

---

## Workflow

Collect

- Failing run output: `uv run pytest <target> --alluredir=allure-results --tracing retain-on-failure --screenshot only-on-failure --video retain-on-failure`
- Playwright traces: `test-results/**/trace.zip`
  (inspect with `uv run playwright show-trace <trace.zip>`)
- Allure Results (`allure-results/`)
- Console Logs
- Network Logs
- Screenshots and Videos
- The failing scenario in the `.feature` file and its step definitions

---

Classify the failure

Automation Issue

Application Bug

Business Rule Failure

Test Data Issue

Environment Issue

Application Configuration Issue (including Salesforce configuration when applicable)

Locator Issue

Timing Issue

Step Definition Issue (missing/ambiguous step, wrong parser, fixture scope)

Feature File Issue (invalid Gherkin, wrong scenario path, tag/marker mismatch)

---

If Automation Issue

Invoke

```
write-test
```

Repair

- Locator
- Page Object (`pages/`)
- Step definition (`tests/step_defs/`)
- Fixture / `conftest.py` (scope, setup, teardown)
- Gherkin wording (only if the step text is ambiguous or duplicated)
- Synchronization (use `expect(...)` auto-waiting, `page.wait_for_url`, `locator.wait_for`)

If the failure is an Application Bug, Business Rule Failure, Environment,
or Configuration issue, do NOT change the tests. Report it and recommend
`/analyze-defects`.

---

Run

```
uv run pytest <target> --alluredir=allure-results
```

again.

Maximum fix attempts

```
2
```

If still failing after 2 attempts, stop and report; do not keep patching.

---

Invoke

```
review-tests
```

Verify

- Code Quality (type hints, naming, no duplication)
- Stable Locators
- Assertions (meaningful `expect`, none removed or loosened)
- POM Standards (no locators in step definitions)
- BDD Standards (declarative steps, reusable steps, tags and markers)

---

Completion Summary

Display

- Root Cause
- Fix Applied
- Files Modified
- Test Status
- Remaining Risks
