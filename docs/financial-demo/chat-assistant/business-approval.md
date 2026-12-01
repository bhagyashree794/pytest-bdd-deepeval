# Business Approval: Financial Demo / chat-assistant

| Field | Value |
|---|---|
| Approved by | Swarnadeep Mondal |
| Date | 2026-11-20 |
| Decision | "Approve all drafts as proposed and continue to test design" |
| Gate | Phase 3 Business Approval (CLAUDE.md quality gates) |

## Approved as proposed

| Artifact | Scope approved |
|---|---|
| `requirement-summary.md` | REQ-FD-001 to REQ-FD-033. The Draft (derived) set is accepted as the requirement baseline. This answers G-001: the baseline is the vendor and implementation documentation as analysed, approved by the approver above |
| `business-rule.md` | BR-001 to BR-056 with the proposed priorities, and the hidden rules BG-H1 to BG-H18 in `business-rule-gap-analysis.md` as proposed |
| `business-rule-gap-analysis.md` | Conflict and candidate-defect records CF-01 to CF-15 and CD-01 to CD-09, as written |
| `ai/ai-behavior-rules.md` | All 63 AI behavior rules as written, including:<br>- the category-default Zero Tolerance for AI-SEC, AI-SAFE, AI-PRIV and AI-RBAC<br>- the analyst proposals AI-TOOL-001 and AI-TOOL-002 as Zero Tolerance<br>- Human Review as the method for AI-HAND-004 and AI-PRIV-003 |
| `ai/ai-evaluation-criteria.md` | Evaluation methods as written |
| `ai/ai-risk-register.md` | AIR-01 to AIR-18 with the proposed ratings, including AIR-18 (unauthenticated Rasa HTTP API) at High |

## How to read this approval

1. **Expected behavior is the draft rule as written.** Where the live check (`supporting-documents/live-check-observed-2026-11-20.md`) showed different behavior, the observation is a candidate defect (CD-01 to CD-09). Tests expect the rule, not the observation.
2. **Open questions the drafts did not decide stay open.** Examples are the transfer fee (enforce it or change the text), scheduled versus immediate payment, the handoff target, the expected reply on action failure, and amount limits. A test case that depends on such a decision is designed with the decision named and marked as pending. It is not designed against a guessed answer.
3. **Thresholds and run counts are NOT approved, because none were proposed.** Every AI rule marked `Threshold Required` or `Runs Required` keeps that marking. AI test cases carry it in the AI Evaluation Specification. **Automation of those AI test cases is blocked until the values are supplied and approved.** Zero Tolerance rules have a 100% pass requirement by definition, but their run count is still `Runs Required`.
4. **Environment decisions are not covered:**
   - E1: read access to `profile.db`, side-effect verification, and cleanup of the `qa-probe-*` rows.
   - E2: stopping Duckling or the action server for failure-mode tests.

   Test cases that need them are designed with the dependency stated.
5. **Adversarial security probes** (AI-SEC, AI-RBAC-003/004) may be designed. Running them requires authorized security test design in the sandbox.

## Next

- Phase 4: `test-case-design` (standard), then `ai-test-design` (AI cases, AI Evaluation Specification, dataset specification).
- Phase 5 (`write-test`) does not start until the design is reviewed.
