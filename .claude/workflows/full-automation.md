---
name: full-automation
description: End-to-end AI workflow for requirement analysis, business rule extraction, test design, Playwright automation, execution, review, and reporting.
---

# Full Automation Workflow

## Purpose

Execute the complete AI-driven QA automation lifecycle from business requirements to final execution report.

This workflow should be used for:

- New features
- New applications
- Complete regression automation
- Sprint automation
- Website and web application implementations
- Salesforce implementations (when applicable)

---

# Workflow

```
Requirement
      │
      ▼
requirement-analyst
      │
      ▼
business-rule-analyzer
      │
      ▼
Business Approval
      │
      ▼
test-case-design
      │
      ▼
Generate Test Data
      │
      ▼
write-test
      │
      ▼
Playwright Execution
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

# Phase 1 — Requirement Analysis

Agent

```
requirement-analyst
```

Input

- GatherRequirement.md
- Requirement Documents
- User Stories
- JIRA
- Confluence
- Application URL
- Salesforce MCP metadata only for Salesforce applications

Outputs

- requirement-summary.md
- traceability.md

---

# Phase 2 — Business Rule Analysis

Agent

```
business-rule-analyzer
```

Outputs

- business-rule.md
- business-rule-gap-analysis.md
- business-rule-matrix.md

---

# Phase 3 — Business Approval

Validate

- Requirements
- Business Rules

Continue only after approval.

---

# Phase 4 — Test Case Design

Agent

```
test-case-design
```

Generate

- Happy Path
- Negative
- Boundary
- Security
- Permission
- API
- Integration
- Edge Cases

Output

```
docs/test-scenarios.md
```

---

# Phase 5 — Test Data

Generate

```
docs/testdata.xlsx
```

Include

- Positive
- Negative
- Boundary
- Role-based
- API Data

---

# Phase 6 — Automation

Agent

```
write-test
```

Generate

- Playwright Specs
- Page Objects
- Fixtures
- automation-flow.md

---

# Phase 7 — Execution

Execute

```
npm test
```

Collect

- Screenshots
- Trace
- Videos
- Allure Results
- HTML Report

---

# Phase 8 — Review

Agent

```
review-tests
```

Validate

- POM
- Stable Locators
- Business Rule Coverage
- Code Quality
- Reusability

---

# Phase 9 — Reporting

Agent

```
test-reporter
```

Generate

- Execution Summary
- Allure Report
- Coverage Report
- Flaky Test Report
- Defect Summary

---

# Phase 10 — Final QA Assessment

Agent

```
qa-automation-architect
```

Generate

- Final QA Report
- Quality Gate Status
- Risk Assessment
- Go / No-Go Recommendation

---

# Success Criteria

✓ Requirements Approved

✓ Business Rules Approved

✓ Test Coverage Complete

✓ Automation Compiles

✓ Tests Pass

✓ Review Completed

✓ Reports Generated

✓ Traceability Maintained