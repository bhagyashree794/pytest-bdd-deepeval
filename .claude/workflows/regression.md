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
test-case-design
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

---

# Phase 3 — Test Case Update

Agent

```
test-case-design
```

Update only impacted scenarios.

---

# Phase 4 — Update Automation

Agent

```
write-test
```

Modify only affected Playwright tests.

Do not regenerate unrelated modules.

---

# Phase 5 — Execute Regression

Run

```
npm test
```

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