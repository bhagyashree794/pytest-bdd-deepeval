---
name: regression
description: AI workflow for executing and maintaining the regression automation suite.
---

# Regression Workflow

## Purpose

Execute regression testing against existing automated features.

Do not regenerate requirements unless changes are detected.

---

# Workflow

```
Requirement Change Detection
        │
        ▼
business-rule-analyzer
        │
        ▼
ai-behavior-analyzer (AI features changed only)
        │
        ▼
test-case-design
        │
        ▼
ai-test-design (AI features changed only)
        │
        ▼
write-test (Changed Tests Only)
        │
        ▼
Regression Execution
        │
        ▼
review-tests
        │
        ▼
test-reporter
        │
        ▼
qa-automation-architect
```

---

# Phase 1 — Detect Changes

Compare

- Business Rules
- Website/API behavior or Salesforce metadata, as applicable
- Existing Automation

If no changes

Skip test generation.

---

# Phase 2 — Business Rule Validation

Agent

```
business-rule-analyzer
```

Identify

- New Rules
- Modified Rules
- Deprecated Rules

If an AI feature changed, also run `ai-behavior-analyzer`. Preserve approved thresholds and run counts; any change to them needs new business approval.

---

# Phase 3 — Test Case Update

Agent

```
test-case-design
```

Update only impacted scenarios.

If AI rules changed, also run `ai-test-design` for the impacted AI scenarios.

---

# Phase 4 — Update Automation

Agent

```
write-test
```

Modify only affected Playwright tests.

Do not regenerate unrelated modules.

Refresh docs/rtm.xlsx with `python scripts/generate_rtm.py` after `pytest --collect-only -q` succeeds.

---

# Phase 5 — Execute Regression

Run

```
pytest -m regression --alluredir=allure-results --tracing retain-on-failure --screenshot only-on-failure --video retain-on-failure
```

AI systems: run `python ai-eval/preflight.py` and `python ai-eval/calibrate.py` before the AI scenarios. Do not rerun application or AI quality failures to obtain a pass.

Collect

- HTML Report
- Allure Report
- Trace
- Screenshots

---

# Phase 6 — Review

Agent

```
review-tests
```

Check

- Duplicate Logic
- Broken Locators
- Flaky Tests
- Coding Standards

---

# Phase 7 — Reporting

Agent

```
test-reporter
```

Generate

- Regression Summary
- Coverage Report
- Trend Analysis
- Failed Modules
- Flaky Tests

---

# Final Assessment

Agent

```
qa-automation-architect
```

Determine

- Regression Passed
- Regression Blocked
- Regression Failed

Provide deployment recommendation.