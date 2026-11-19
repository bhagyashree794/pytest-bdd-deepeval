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
ai-behavior-analyzer (AI_SYSTEM = true only)
      │
      ▼
Business Approval
      │
      ▼
test-case-design
      │
      ▼
ai-test-design (AI_SYSTEM = true only)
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

# Phase 0 — Application Classification

Read or create `docs/<application>/<domain>/application-classification.md` and set `AI_SYSTEM` (see CLAUDE.md). If it is uncertain, ask. Do not guess.

Phases marked **(AI_SYSTEM = true only)** are skipped for standard applications.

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

- docs/<application>/<domain>/requirement-summary.md
- docs/traceability.md (current Application/Domain section)
- docs/<application>/<domain>/requirement-gap-analysis.md

---

# Phase 2 — Business Rule Analysis

Agent

```
business-rule-analyzer
```

Outputs

- docs/<application>/<domain>/business-rule.md
- docs/<application>/<domain>/business-rule-gap-analysis.md
- docs/<application>/<domain>/business-rule-matrix.md

---

# Phase 2B — AI Behavior Analysis (AI_SYSTEM = true only)

Agent

```
ai-behavior-analyzer
```

Outputs

- docs/<application>/<domain>/ai/ai-behavior-rules.md
- docs/<application>/<domain>/ai/ai-evaluation-criteria.md
- docs/<application>/<domain>/ai/ai-risk-register.md
- docs/<application>/<domain>/ai/ai-gap-analysis.md

---

# Phase 3 — Business Approval

Validate

- Requirements
- Business Rules
- AI Behavior Rules, Acceptance Thresholds, Run Counts, and AI Risk Register (AI_SYSTEM = true only)

Stop and ask the user for approval. Continue only after explicit approval. Never assume approval, and never fill in a missing threshold.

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

# Phase 4B — AI Test Design (AI_SYSTEM = true only)

Agent

```
ai-test-design
```

Output

- docs/<application>/<domain>/ai/ai-test-scenarios.md
- docs/<application>/<domain>/ai/ai-dataset-spec.md
- AI section with the AI Evaluation Specification in docs/test-scenarios.md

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

AI systems: create the AI dataset from `ai-dataset-spec.md` (synthetic data only).

---

# Phase 6 — Automation

Agent

```
write-test
```

Generate

- Feature files, binding modules, and step definitions
- Page Objects
- Fixtures
- automation-flow.md
- AI systems: `ai-eval/` project, spec JSON files, transcript capture
- docs/rtm.xlsx (refreshed with `python scripts/generate_rtm.py` after `pytest --collect-only -q` succeeds; if the generator is missing or fails, the RTM gate is blocked)

---

# Phase 7 — Execution

Execute

```
pytest --collect-only -q
pytest --alluredir=allure-results --tracing retain-on-failure --screenshot only-on-failure --video retain-on-failure
```

AI systems: run `python ai-eval/preflight.py` and `python ai-eval/calibrate.py` before the AI scenarios. If either fails, report the AI run as Blocked.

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

✓ Traceability Maintained (docs/rtm.xlsx current)

✓ AI systems: AI thresholds approved, judge calibrated, AI threshold compliance reported