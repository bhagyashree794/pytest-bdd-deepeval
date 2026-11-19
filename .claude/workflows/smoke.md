---
name: smoke
description: Fast AI workflow for validating critical business functionality after deployment.
---

# Smoke Workflow

## Purpose

Validate the most critical application functionality after deployment.

Only execute high-priority scenarios.

---

# Workflow

```
Business Rules
      │
      ▼
Select Critical Scenarios
      │
      ▼
write-test
      │
      ▼
Smoke Execution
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

# Phase 1 — Select Critical Tests

Use

```
business-rule.md
```

Select

- Priority = Critical
- Smoke = Yes
- Business Critical Features

Examples

- Login
- User Authentication
- Dashboard
- Core form submission
- Checkout
- Payment
- Order Creation

---

# Phase 2 — Validate Automation

Agent

```
write-test
```

Verify

- Existing Automation
- Test Data
- Environment

Generate missing tests only if required.

---

# Phase 3 — Execute Smoke Suite

Run

```
pytest -m smoke --alluredir=allure-results --tracing retain-on-failure --screenshot only-on-failure
```

AI systems: if smoke includes `@ai` scenarios, run `python ai-eval/preflight.py` first. If it fails, report those scenarios as Blocked.

Collect

- Screenshots
- Trace
- HTML Report

---

# Phase 4 — Review

Agent

```
review-tests
```

Validate

- Critical Assertions
- Stable Locators
- Execution Quality

---

# Phase 5 — Reporting

Agent

```
test-reporter
```

Generate

- Smoke Summary
- Failed Critical Features
- Pass Percentage
- Risk Summary

---

# Final Assessment

Agent

```
qa-automation-architect
```

Return one of

- ✅ Deployment Approved
- ⚠️ Deployment at Risk
- ❌ Deployment Blocked

Include

- Failed Business Rules
- Failed Features
- Critical Defects
- Recommended Actions

---

# Success Criteria

✓ Login Successful

✓ Critical Features Working

✓ No Critical Business Rule Failures

✓ No Blocking Defects

✓ Environment Healthy