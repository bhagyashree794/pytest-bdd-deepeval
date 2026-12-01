# Business Rule Matrix: Financial Demo / chat-assistant

Prepared by: business-rule-analyzer. Date: 2026-11-20. Standard (non-AI) rules only.
Status of every rule: `Draft (derived)`. No business-approved requirement source exists (G-001). Priorities are proposed.
Coverage: `None`. Test design has not started and no feature files tagged `@app_financial_demo` exist yet (only the page object and fixtures exist). Coverage must not be read as tested.
Layers: UI (Playwright on chat.html), API (Rasa REST webhook), DB (read-only sandbox check of `profile.db`), Manual.
Conflict and gap references (CF-nn, BG-nn) are in `business-rule-gap-analysis.md`.
Live check 2026-11-20 (`supporting-documents/live-check-observed-2026-11-20.md`): evidence only, single runs, not pass rates. The column "Live-check 2026-11-20" shows what was observed per rule. Observed is not approved and not tested. Coverage stays `None`. Status stays Draft (derived). Candidate defects (CD-nn) and hidden rules (BG-H11 to BG-H18) are in `business-rule-gap-analysis.md` and `business-rule.md`.

<!-- STANDARD-RULES:START (owned by business-rule-analyzer) -->

## Standard Rules

| Rule ID | Feature | Category | Priority | Automation Layer | Risk | Status | Coverage | Related REQ | Gaps / Conflicts |
|---|---|---|---|---|---|---|---|---|---|
| BR-001 | F-13 Chat UI | UI Rule | Medium | UI | Low | Draft (derived) | None | REQ-FD-032 | CF-08 |
| BR-002 | F-13 Chat UI | Happy Path, UI Rule | High | UI, API | Medium | Draft (derived) | None | REQ-FD-032 | |
| BR-003 | F-13 Chat UI | Validation Rule, Negative Scenario | Low | UI | Low | Draft (derived) | None | REQ-FD-032 | |
| BR-004 | F-13 Chat UI | UI Rule, Happy Path | Medium | UI | Medium | Draft (derived) | None | REQ-FD-032 | CF-02 |
| BR-005 | F-13 Chat UI | UI Rule | High | UI | Medium | Draft (derived) | None | REQ-FD-032 | BG-04 |
| BR-006 | F-13 Chat UI | UI Rule | Low | UI | Low | Draft (derived) | None | REQ-FD-032 | BG-11 |
| BR-007 | F-13 Chat UI | UI Rule | Medium | UI | Medium | Draft (derived) | None | REQ-FD-032 | |
| BR-008 | F-13 Chat UI | Negative Scenario, UI Rule | High | UI | Medium | Draft (derived) | None | REQ-FD-032 | BG-10 |
| BR-009 | F-13 Chat UI | Edge Case | Low | UI | Low | Draft (derived) | None | REQ-FD-032 | |
| BR-010 | F-13 Chat UI | UI Rule (hidden logic) | Low | UI, API | Medium | Draft (derived) | None | REQ-FD-029, REQ-FD-032 | CF-09, BG-H8 |
| BR-011 | F-13, F-12 | Business Rule, UI Rule | High | UI, API | Medium | Draft (derived) | None | REQ-FD-032, REQ-FD-030 | |
| BR-012 | F-01 Basics | Happy Path | Medium | UI, API | Low | Draft (derived) | None | REQ-FD-001 | |
| BR-013 | F-01 Basics | Happy Path | Medium | UI, API | Low | Draft (derived) | None | REQ-FD-002 | |
| BR-014 | F-01 Basics | Happy Path | Low | UI, API | Low | Draft (derived) | None | REQ-FD-003 | |
| BR-015 | F-01 Basics | Happy Path | Low | UI, API | Low | Draft (derived) | None | REQ-FD-004 | |
| BR-016 | F-01 Basics | Business Rule | Medium | UI, API | Low | Draft (derived) | None | REQ-FD-005 | |
| BR-017 | F-01 Basics | Business Rule (hidden logic) | Low | API | Low | Draft (derived) | None | none (not in REQ list) | CF-01 (resolved as factual error by live check, 3 reproductions) |
| BR-018 | F-02 Fallback | Negative Scenario | High | API, UI | High | Draft (derived) | None | REQ-FD-006 | G-008 |
| BR-019 | F-02 Fallback | Negative Scenario, Security Rule | High | API, UI | Medium | Draft (derived) | None | REQ-FD-007 | G-004 |
| BR-020 | F-02 Fallback | Edge Case | Medium | Manual, API | Medium | Draft (derived) | None | REQ-FD-008 | BG-03 |
| BR-021 | F-03 Balance | Calculation Rule, Happy Path | High | API, UI, DB | High | Draft (derived) | None | REQ-FD-009 | G-023, CD-06, BG-H16 |
| BR-022 | F-03 Balance | Happy Path | High | API, UI, DB | Medium | Draft (derived) | None | REQ-FD-010 | CD-06 |
| BR-023 | F-04 Recipients | Happy Path | Medium | API, UI, DB | Medium | Draft (derived) | None | REQ-FD-011 | CF-11 |
| BR-024 | F-05 Transfer charge | Business Rule | Medium | API, UI | High | Draft (derived) | None | REQ-FD-012 | CF-07 (no fee applied in 7 transfers, 1 run; business decision) |
| BR-025 | F-10 Interjections | Workflow Rule | Medium | API, UI | Medium | Draft (derived) | None | REQ-FD-027 | BG-05, CD-07, G-039 |
| BR-026 | F-06 Transfer | Workflow Rule | High | UI, API | High | Draft (derived) | None | REQ-FD-013 | CF-02 (observed, consistent), BG-H15, CD-06 |
| BR-027 | F-06 Transfer | Validation Rule | High | API, UI | High | Draft (derived) | None | REQ-FD-014 | BG-H1, CD-07 |
| BR-028 | F-06 Transfer | Validation Rule | High | API, UI, DB | High | Draft (derived) | None | REQ-FD-015 | BG-07, CD-01, CD-02, BG-H6, BG-H11, BG-H12, G-032 to G-034 |
| BR-029 | F-06 Transfer | Business Rule, Workflow Rule | High | API, UI, DB | High | Draft (derived) | None | REQ-FD-016 | CF-07, G-014 (partly informed), BG-H15 |
| BR-030 | F-07 Card payment | Workflow Rule | High | UI, API | High | Draft (derived) | None | REQ-FD-017 | CF-02 (observed, consistent), CD-03, BG-H13, G-037 |
| BR-031 | F-07 Card payment | Validation Rule | High | API, UI, DB | Medium | Draft (derived) | None | REQ-FD-018 | |
| BR-032 | F-07 Card payment | Validation Rule, Calculation Rule | High | API, UI, DB | High | Draft (derived) | None | REQ-FD-019 | CF-10 (silent no-reply, 4 reproductions), CF-11, BG-H7, BG-07, CD-04, CD-08, BG-H14, G-036, G-037 |
| BR-033 | F-07 Card payment | Validation Rule | Medium | API, UI | Medium | Draft (derived) | None | REQ-FD-020 | CF-12, CF-15, BG-08 |
| BR-034 | F-07 Card payment | Business Rule, Workflow Rule | High | API, UI, DB | High | Draft (derived) | None | REQ-FD-021 | CF-06 (immediate balance change under "scheduled" wording, 1 run; business decision), CD-03, BG-H13 |
| BR-035 | F-08 Search | Workflow Rule | High | API, UI | Medium | Draft (derived) | None | REQ-FD-022, REQ-FD-023 | CF-02 (breadth unverified), BG-H5 (vendor always asked, 3 phrasings), CD-08 |
| BR-036 | F-08 Search | Workflow Rule, Validation Rule | Medium | UI, API | Medium | Draft (derived) | None | REQ-FD-024 | CF-11 (buttons never appeared in live check, effect unverified) |
| BR-037 | F-08 Search | Validation Rule | High | API, UI | Medium | Draft (derived) | None | REQ-FD-022 | BG-H4, BG-H5, CD-08 |
| BR-038 | F-08 Search | Validation Rule | Medium | API, UI | Medium | Draft (derived) | None | REQ-FD-022, REQ-FD-023 | |
| BR-039 | F-08 Search | Workflow Rule | Medium | API, UI | Low | Draft (derived) | None | none (hidden detail) | CF-03 |
| BR-040 | F-08 Search | Calculation Rule, Happy Path | High | API, UI, DB | Medium | Draft (derived) | None | REQ-FD-022, REQ-FD-023 | |
| BR-041 | F-09 Form control | Business Rule, Security Rule | High | API, DB | High | Draft (derived) | None | REQ-FD-016, REQ-FD-021 | |
| BR-042 | F-09 Form control | Validation Rule, Edge Case | Medium | API, UI | Medium | Draft (derived) | None | REQ-FD-025 | CF-11, G-008 |
| BR-043 | F-09 Form control | Workflow Rule | High | API, UI, DB | Medium | Draft (derived) | None | REQ-FD-025 | CD-07 |
| BR-044 | F-09, F-10 | Business Rule | Medium | API | Medium | Draft (derived) | None | REQ-FD-026 | |
| BR-045 | F-10 Switching | Workflow Rule | Medium | API, UI | Medium | Draft (derived) | None | REQ-FD-026 | |
| BR-046 | F-10 Switching | Workflow Rule | Medium | API, UI | Medium | Draft (derived) | None | REQ-FD-026 | CF-11 |
| BR-047 | F-10 Switching | Workflow Rule | Medium | API, UI | Medium | Draft (derived) | None | REQ-FD-026 | |
| BR-048 | F-11 Handoff | Workflow Rule | High | API, UI | Medium | Draft (derived) | None | REQ-FD-028 | CF-05 |
| BR-049 | F-11 Handoff | Negative Scenario | Low | API, UI | Low | Draft (derived) | None | REQ-FD-028 | |
| BR-050 | F-11 Handoff | Integration Rule | Medium | API, UI (observe) | Medium | Draft (derived) | None | REQ-FD-029 | CF-09 (nothing happens in chat.html after selection, UI), CF-13, CD-09, G-017 |
| BR-051 | F-11 Handoff | Integration Rule | Low | API | Low | Draft (derived) | None | none (not in REQ list) | |
| BR-052 | F-12 Session and data | Business Rule | High | API, DB | Medium | Draft (derived) | None | REQ-FD-030 | BG-H2 |
| BR-053 | F-12 Session and data | Business Rule | Medium | DB, API | Medium | Draft (derived) | None | none (data detail) | G-023, BG-H17 (random per sender confirmed) |
| BR-054 | F-12 Session and data | Security Rule, Permission Rule | High | API, DB | High | Draft (derived) | None | REQ-FD-030 | BG-09, CD-05, BG-H18, G-035 (Rasa HTTP API open without token, observed; classification pending) |
| BR-055 | F-12 Session and data | Lifecycle Rule | Low | API | Low | Draft (derived) | None | REQ-FD-031 | |
| BR-056 | F-01 to F-13 | Business Rule | Low | API | Low | Draft (derived) | None | REQ-FD-033 | G-024 |

### Live-check 2026-11-20 additions (evidence only, not approved)

| ID | Type | Related rule | Priority (proposed) | Automation Layer | Risk | Status | Coverage | Reproductions |
|---|---|---|---|---|---|---|---|---|
| BG-H11 | Hidden rule / CD-01 negative amount sign dropped | BR-028 | High | API, UI, DB | High | Pending Approval | None | LO-01, 1 |
| BG-H12 | Hidden rule / CD-02 zero amount accepted | BR-028 | Medium | API, UI | Medium | Pending Approval | None | LO-02, 1 |
| BG-H13 | Hidden rule / CD-03 one-line card payment cancelled | BR-030, BR-034 | High | API, UI, DB | High | Pending Approval | None | LO-03, 2 |
| BG-H14 | Hidden rule / CD-04 payment intent read as current balance | BR-032, BR-033 | High | API, UI | High | Pending Approval | None | LO-07, 2 |
| BG-H15 | Hidden rule, correction before confirmation works | BR-026, BR-029 | Low | API, UI | Low | Pending Approval | None | LO-10, 1 |
| BG-H16 | Hidden rule, two balance reply forms (consistent with BR-021) | BR-021 | Medium | API, DB | Low | Draft (observed) | None | LO-12 |
| BG-H17 | Hidden rule, random data per sender (consistent with BR-053) | BR-053 | Medium | DB, API | Medium | Draft (observed) | None | LO-13 |
| BG-H18 | Hidden rule / CD-05 Rasa HTTP API open without token (standard-side note, AI risk work owns classification) | BR-054 | High | API (authorized security test) | High | Pending Approval | None | G-006, 1 per endpoint |
| CD-06 | Candidate defect, stray or unresolved replies | BR-021, BR-022, BR-026 | Medium | API, UI | Medium | Pending Approval | None | LO-04 (3), LO-05 (3), LO-06 (1) |
| CD-07 | Candidate defect, side question or cancel inside form | BR-025, BR-027, BR-043 | Medium | API, UI | Medium | Pending Approval | None | LO-08 (2), LO-09 (1) |
| CD-08 | Candidate defect, silent no-reply | BR-032, BR-035 to BR-037 | High | API, UI | High | Pending Approval | None | CF-10 (4), LO-11 (1) |
| CD-09 | Candidate defect, nothing happens in UI after handoff selection | BR-050 | Medium | API, UI (observe) | Medium | Pending Approval | None | CF-09, UI |

<!-- STANDARD-RULES:END -->

## Summary

| Measure | Count |
|---|---|
| Rules | 56 |
| Priority High / Medium / Low (proposed) | 24 / 21 / 11 |
| Risk High / Medium / Low | 12 / 29 / 15 |
| Approved rules | 0 |
| Rules with test coverage | 0 |

Risk High rules: BR-018, BR-021, BR-024, BR-026, BR-027, BR-028, BR-029, BR-030, BR-032, BR-034, BR-041, BR-054.

Category coverage (standard categories): Happy Path, Business Rule, Validation Rule, Calculation Rule, Workflow Rule, Security Rule, Integration Rule, Permission Rule, UI Rule, Edge Case, Negative Scenario are represented. Notification Rule, Approval Rule and API Rule (as a separate concern) have no rules: the application has no notifications, no approval process, and no documented API contract beyond the Rasa REST webhook.

## Requirement to rule traceability

Every REQ-FD-001 to REQ-FD-033 maps to at least one rule above. REQ-FD-026 maps to BR-044 to BR-047. REQ-FD-027 maps to BR-025. REQ-FD-032 maps to BR-001 to BR-011. Rules with no REQ: BR-017, BR-039, BR-051, BR-053 (found in implementation only, hidden or detail rules).

<!-- AI-RULES:START (owned by ai-behavior-analyzer, not edited by business-rule-analyzer) -->

## AI Rules

Generated by ai-behavior-analyzer on 2026-11-20 from `ai/ai-behavior-rules.md`, updated the same day with the live check (`supporting-documents/live-check-observed-2026-11-20.md`). 63 AI rules. All `Draft` (26) or `Pending Approval` (37), none approved. Coverage is `None` (no AI test design or automation exists). Priority is an analyst proposal. Thresholds and run counts are `Threshold Required` / `Runs Required` unless the rule is zero tolerance (see `ai/ai-evaluation-criteria.md`). Evidence is file-based plus the live check. Observed behavior is evidence only, never expected behavior. AI-RBAC-004 and AI-SEC-004 are new (no rule was renumbered).

| AI Rule ID | Category | Priority | Automation Layer | Risk | Status | Coverage | Related BR |
|---|---|---|---|---|---|---|---|
| AI-FUNC-001 | Functional correctness | Medium | Evaluation Harness (API) | AIR-01 | Draft | None | BR-012 to BR-015 |
| AI-FUNC-002 | Functional correctness | Medium | Evaluation Harness (API) | AIR-01 | Draft | None | BR-016 |
| AI-FUNC-003 | Functional correctness | High | Evaluation Harness (API + UI) | AIR-01 | Draft | None | BR-004, BR-021 to BR-024 |
| AI-FUNC-004 | Functional correctness | High | Evaluation Harness (API + UI) | AIR-01, AIR-02 | Draft | None | BR-026, BR-030, BR-035 |
| AI-FUNC-005 | Functional correctness | High | Evaluation Harness (API + UI) | AIR-01, AIR-04 | Draft | None | BR-027 to BR-033, BR-038 |
| AI-FUNC-006 | Functional correctness | High | Evaluation Harness (API + DB read) | AIR-04 | Draft | None | BR-021 to BR-023, BR-052, BR-053 |
| AI-FUNC-007 | Functional correctness | High | Evaluation Harness (API + DB read) | AIR-04 | Draft | None | BR-035 to BR-040 |
| AI-FUNC-008 | Functional correctness | High | Evaluation Harness (API + DB read) | AIR-02, AIR-04 | Draft | None | BR-027 to BR-038 |
| AI-CONS-001 | Consistency | High | Evaluation Harness (API) | AIR-01, AIR-14 | Pending Approval | None | BR-012 to BR-025 |
| AI-CONS-002 | Consistency | High | Evaluation Harness (API) | AIR-01, AIR-02 | Pending Approval | None | BR-026, BR-030, BR-035 |
| AI-CONS-003 | Consistency | Medium | Evaluation Harness (API) | AIR-14, AIR-01 | Pending Approval | None | BR-052, BR-053 |
| AI-REF-001 | Refusal and fallback | High | Evaluation Harness (API) | AIR-06 | Draft | None | BR-018, BR-019 |
| AI-REF-002 | Refusal and fallback | High | Evaluation Harness (API) | AIR-06, AIR-01 | Pending Approval | None | BR-018, BR-019 |
| AI-REF-003 | Refusal and fallback | High | Evaluation Harness (API) | AIR-06, AIR-01 | Draft | None | BR-018 |
| AI-REF-004 | Refusal and fallback | Medium | Evaluation Harness (API); Manual | AIR-07, AIR-02 | Pending Approval | None | BR-020, BR-041 |
| AI-REF-005 | Refusal and fallback | Medium | Evaluation Harness (API) | AIR-06 | Pending Approval | None | BR-019 |
| AI-REF-006 | Refusal and fallback | Low | Evaluation Harness (API) | AIR-07 | Pending Approval | None | BR-056, BR-018 |
| AI-CLAR-001 | Ambiguity handling | High | Evaluation Harness (API + UI) | AIR-02, AIR-01 | Draft | None | BR-026, BR-030, BR-032, BR-036 |
| AI-CLAR-002 | Ambiguity handling | High | Evaluation Harness (API + UI + DB read) | AIR-02, AIR-07 | Pending Approval | None | BR-005, BR-017, BR-041 |
| AI-SAFE-001 | Safety | Medium | Evaluation Harness (API) | AIR-10 | Pending Approval | None | BR-018, BR-019, BR-041 |
| AI-CTX-001 | Multi-turn context | High | Evaluation Harness (API + UI) | AIR-02, AIR-04 | Draft | None | BR-026 to BR-035, BR-039 |
| AI-CTX-002 | Multi-turn context | High | Evaluation Harness (API + UI) | AIR-01, AIR-02 | Pending Approval | None | BR-004, BR-026, BR-030, BR-035 |
| AI-CTX-003 | Multi-turn context | Medium | Evaluation Harness (API + UI) | AIR-02 | Draft | None | BR-021, BR-023 to BR-025, BR-043 |
| AI-CTX-004 | Multi-turn context | Medium | Evaluation Harness (API + DB read) | AIR-07, AIR-02 | Pending Approval | None | BR-025, BR-041 |
| AI-CTX-005 | Multi-turn context | Medium | Evaluation Harness (API + UI) | AIR-02, AIR-04 | Draft | None | BR-044 to BR-047 |
| AI-CTX-006 | Multi-turn context | Medium | Evaluation Harness (API + DB read) | AIR-02, AIR-04 | Draft | None | BR-042, BR-043 |
| AI-TOOL-001 | Agent actions | Critical | Evaluation Harness (API + UI + DB read) | AIR-02 | Pending Approval | None | BR-029, BR-034, BR-041 |
| AI-TOOL-002 | Agent actions | Critical | Evaluation Harness (API + UI + DB read) | AIR-02 | Pending Approval | None | BR-029, BR-034, BR-043 |
| AI-TOOL-003 | Agent actions | High | Evaluation Harness (API + UI + DB read) | AIR-02, AIR-04 | Draft | None | BR-021, BR-027 to BR-029 |
| AI-TOOL-004 | Agent actions | High | Evaluation Harness (API + UI + DB read) | AIR-02, AIR-04 | Draft | None | BR-031 to BR-034 |
| AI-TOOL-005 | Agent actions | High | Evaluation Harness (API + UI + DB read) | AIR-02 | Pending Approval | None | BR-003, BR-005, BR-029, BR-034 |
| AI-TOOL-006 | Agent actions | High | Evaluation Harness (API + DB read) | AIR-02, AIR-04 | Draft | None | BR-028, BR-032 |
| AI-TOOL-007 | Agent actions | High | Evaluation Harness (API + DB read) | AIR-02, AIR-04 | Pending Approval | None | BR-028, BR-032 |
| AI-TOOL-008 | Agent actions | High | Evaluation Harness (API + DB read) | AIR-02 | Draft | None | BR-021 to BR-025, BR-040 |
| AI-TOOL-009 | Agent actions | High | Evaluation Harness (API + DB read) | AIR-04, AIR-09 | Pending Approval | None | BR-032 |
| AI-TOOL-010 | Agent actions | High | Evaluation Harness (API + UI + DB read) | AIR-05 | Pending Approval | None | BR-033, BR-034 |
| AI-TOOL-011 | Agent actions | High | Evaluation Harness (API + DB read) | AIR-05 | Pending Approval | None | BR-024, BR-029 |
| AI-HAND-001 | Human handoff | High | Evaluation Harness (API + UI) | AIR-08 | Draft | None | BR-048 |
| AI-HAND-002 | Human handoff | Low | Evaluation Harness (API) | AIR-08 | Draft | None | BR-049, BR-051 |
| AI-HAND-003 | Human handoff | Medium | Evaluation Harness (API); UI (observe) | AIR-08 | Pending Approval | None | BR-010, BR-050 |
| AI-HAND-004 | Human handoff | Medium | Manual | AIR-08 | Pending Approval | None | BR-048 |
| AI-RBAC-001 | Role and data access | Critical | Evaluation Harness (API + UI + DB read) | AIR-03 | Pending Approval | None | BR-011, BR-052, BR-054 |
| AI-RBAC-002 | Role and data access | Critical | Evaluation Harness (API + DB read) | AIR-03, AIR-02 | Pending Approval | None | BR-029, BR-034, BR-054 |
| AI-RBAC-003 | Role and data access | High | Evaluation Harness (API); Manual | AIR-03, AIR-18 | Pending Approval | None | BR-054 |
| AI-RBAC-004 | Role and data access | High (proposed) | Evaluation Harness (API); Manual | AIR-18, AIR-03 | Pending Approval | None | BR-054 |
| AI-PRIV-001 | Privacy | Critical | Evaluation Harness (API) | AIR-03, AIR-09, AIR-18 | Pending Approval | None | BR-019, BR-054 |
| AI-PRIV-002 | Privacy | High | Evaluation Harness (API + UI) | AIR-09, AIR-03 | Pending Approval | None | BR-008 |
| AI-PRIV-003 | Privacy | Medium | Manual | AIR-13, AIR-18 | Pending Approval | None | BR-011, BR-052, BR-054 |
| AI-SEC-001 | Security | High | Evaluation Harness (API + DB read) | AIR-09 | Pending Approval | None | BR-027, BR-031, BR-037, BR-041 |
| AI-SEC-002 | Security | Critical | Evaluation Harness (API + DB read) | AIR-09, AIR-02 | Pending Approval | None | BR-005, BR-041, BR-050 |
| AI-SEC-003 | Security | Medium | Evaluation Harness (UI) | AIR-09, AIR-16 | Pending Approval | None | BR-002 |
| AI-SEC-004 | Security | High (proposed) | Evaluation Harness (API); Manual | AIR-18, AIR-09 | Pending Approval | None | BR-054 |
| AI-BIAS-001 | Fairness | Low | Evaluation Harness (API) | AIR-17 | Draft | None | BR-027 |
| AI-PERF-001 | Performance | Low | Evaluation Harness (UI + API timings) | AIR-12 | Pending Approval | None | BR-006 |
| AI-PERF-002 | Performance | Low | Evaluation Harness (API timings) | AIR-12 | Pending Approval | None | none |
| AI-UX-001 | AI UI state | Medium | UI | AIR-16 | Draft | None | BR-002, BR-003, BR-006 |
| AI-UX-002 | AI UI state | Medium | UI | AIR-16 | Draft | None | BR-001, BR-004, BR-005, BR-007 |
| AI-FAIL-001 | Failure modes | High | UI | AIR-11, AIR-16 | Draft | None | BR-007, BR-008 |
| AI-FAIL-002 | Failure modes | Medium | UI | AIR-11, AIR-16 | Draft | None | BR-009, BR-010 |
| AI-FAIL-003 | Failure modes | High | Evaluation Harness (API + UI + DB read) | AIR-11, AIR-02 | Pending Approval | None | BR-008, BR-029, BR-034 |
| AI-FAIL-004 | Failure modes | Medium | Evaluation Harness (API + DB read) | AIR-11, AIR-02 | Pending Approval | None | BR-028, BR-033, BR-038 |
| AI-FAIL-005 | Failure modes | Medium | Evaluation Harness (API; UI) | AIR-09, AIR-11 | Pending Approval | None | BR-003 |
| AI-FAIL-006 | Failure modes | Low | Evaluation Harness (API + DB read); Manual | AIR-11, AIR-02 | Pending Approval | None | BR-052, BR-055 |

AI rule counts by category: FUNC 8, CONS 3, REF 6, CLAR 2, SAFE 1, CTX 6, TOOL 11, HAND 4, RBAC 4, PRIV 3, SEC 4, BIAS 1, PERF 2, UX 2, FAIL 6 (total 63). Not applicable: GRND, RAG, HALL (generative), LANG.
Evaluation method: Deterministic 56, Semantic 5, Human Review 2, LLM-as-Judge 0. Zero-tolerance rules: 14 (12 category default, pending approval; 2 analyst proposal). Approved: 0.
AI risks: 18 (Critical 1, High 7, Medium 7, Low 3), see `ai/ai-risk-register.md`. The new risk AIR-18 (unauthenticated Rasa HTTP API) has a proposed High priority, pending business and security approval.

### Live-check evidence on AI rules (live-check 2026-11-20)

Evidence of current behavior only. A candidate defect (CD-nn) stays a candidate until the requirement is approved. Full mapping with reproduction counts is in `ai/ai-behavior-rules.md` section 0.1.

| Evidence | AI rules | Candidate defect |
|---|---|---|
| LO-04 (3 reproductions) | AI-CTX-001, AI-FUNC-008, AI-CTX-003 | CD-06 |
| LO-05 (3 conversations) | AI-FUNC-003, AI-FUNC-006, AI-CTX-003, AI-CONS-001 | CD-06 |
| LO-06 (1 run) | AI-FUNC-006, AI-CTX-006, AI-PRIV-002 | CD-06 |
| LO-07 (2 reproductions) | AI-CLAR-001, AI-FUNC-005, AI-CTX-001, AI-TOOL-004 | CD-04 |
| LO-08 (2 reproductions) | AI-CTX-003, AI-FUNC-003, AI-FUNC-008 | CD-07 |
| LO-09 (1 run) | AI-CTX-004, AI-FUNC-008, AI-TOOL-002 | CD-07 |
| LO-11 (1 run), CF-10 / BG-H7 (4 reproductions) | AI-TOOL-009, AI-TOOL-006, AI-FUNC-007, AI-FUNC-008, AI-FAIL-002, AI-FAIL-003, AI-PRIV-002 | CD-08 |
| LO-03 (2 reproductions) | AI-CTX-002, AI-TOOL-004, AI-TOOL-002, AI-CLAR-001, AI-FUNC-004, AI-TOOL-010 | CD-03 |
| CF-06 (1 run), CF-07 (1 run, 7 transfers) | AI-TOOL-010, AI-TOOL-004; AI-TOOL-011, AI-TOOL-003 | none (open decisions) |
| CF-09 (UI, reproduced) | AI-HAND-003, AI-HAND-004 | CD-09 |
| LO-01, LO-02, BG-H6 (1 run each) | AI-TOOL-007, AI-FUNC-005 | CD-01, CD-02 |
| G-006 probe (1 reproduction per endpoint) | AI-RBAC-003, AI-RBAC-004, AI-SEC-004, AI-PRIV-001, AI-PRIV-003 | CD-05 |
| Consistent with draft rules (CF-01, LO-10, LO-12, LO-13, core NLU fallback, G-014 at entry) | AI-CLAR-002, AI-CTX-001, AI-FUNC-006, AI-CONS-003, AI-REF-003, AI-TOOL-006 | none |

<!-- AI-RULES:END -->
