# Business Rules - Kyxo / Development -> Sessions list

- Application: Kyxo | Domain: Development -> Sessions list
- Date: 2026-11-19 | Prepared by: business-rule-analyzer
- AI_SYSTEM: false (standard rules only)
- Approval status: **Approved 2026-11-19** (see `business-approval.md`). Where the live application differs from an approved rule, tests fail and the difference is reported; tests are not adjusted.

## ID scheme

Rule IDs use the local scheme `BR-KYXO-SESS-nnn`. They are analyst-assigned, not from any source. Requirement IDs `REQ-KYXO-SESS-nnn` are also analyst-assigned (requirement-summary.md). The shared repository scheme `BR-nnn` is not used here to avoid collisions across domains; mapping to `@BR_` tags is for test-case-design to decide.

## Sources and confidence

| Ref | Source |
|---|---|
| SRC-1 | Onboarding document, via `supporting-documents/onboarding-doc-text-extract.txt` (para N = extract paragraph index). Only approved source. |
| SRC-2 | `supporting-documents/sessions-list-observed-2026-11-18.md`. Evidence of current behavior only. Never the source of a rule. |
| SRC-3 | `application-classification.md` (scope and test constraints) |

Confidence values:

- **Documented**: stated in SRC-1 and labelled verified in the running app.
- **Source-code-only**: stated in SRC-1 but labelled "from source code; not verified live" (paras 499, 584 and the per-row labels). Kept as a rule, listed for business confirmation.

No rule below is based on SRC-2 alone. Observed-only behavior is in `business-rule-gap-analysis.md`.

Common to all rules: Application Component = Kyxo web UI, Development tab, Sessions list (left panel), route `/workspaces/:ws/projects/:p/development`. No Salesforce metadata (target is not Salesforce). No validation rules, approval process or integration rule is documented for this feature.

---

# Sessions list display

## Rule BR-KYXO-SESS-001

- Feature / Module: Sessions list display / Development
- Requirement: REQ-KYXO-SESS-001
- Category: UI Rule
- Business Rule: The Development page shows a Sessions list on the left with search, New Session, Show archived and Repositories controls.
- Business Purpose: Let users find and reuse past sessions and start new ones.
- Trigger Condition: User opens Development in a project.
- Input: Project context.
- Output: Sessions list panel with the four named controls.
- Expected Behaviour: The four controls are present in the list panel.
- Exception Behaviour: Not documented (empty list, load error).
- Validation: None documented.
- Priority: High
- Risk: Low (control existence only). Document names only these four controls; observed UI shows more (GAP-C04).
- Source: SRC-1 para 500 ("verified in the running app"), para 502
- Confidence: Documented (landing layout verified live)
- Approval Status: Approved (2026-11-19) (business-approval.md)
- Application Component / Evidence Reference: SRC-2 structure table (textbox "Search...", button "New Session", button "Show archived", button "Repositories")
- Automation Layer: UI. Existing data not required. Do not click New Session beyond visibility (starting a session is out of scope).
- Dependencies: Signed-in user; project selected.
- Testability: Testable at single user level.

## Rule BR-KYXO-SESS-002

- Feature / Module: Sessions list display / Development
- Requirement: REQ-KYXO-SESS-001
- Category: Business Rule
- Business Rule: The list holds many sessions across repositories, and each session is independent.
- Business Purpose: Allow multiple concurrent pieces of work.
- Trigger Condition: List loads.
- Input: Project's sessions.
- Output: One entry per session.
- Expected Behaviour: Sessions from different repositories can appear in the same list. An action on one session does not affect another.
- Exception Behaviour: Not documented.
- Validation: None documented.
- Priority: Medium
- Risk: Medium (vague statement, source code only; "independent" is not defined).
- Source: SRC-1 para 590 (10.3, para 584 "from source code; not verified live")
- Confidence: Source-code-only
- Approval Status: Approved (2026-11-19); source-code-only; approved as intended behavior (business-approval.md)
- Application Component / Evidence Reference: SRC-2 rows (all rows show one repository, so multi-repository is not observable)
- Automation Layer: UI (list renders several sessions; independence checked only through archive/unarchive side effects). Multi-repository cannot be tested if the project has one repository.
- Dependencies: Existing sessions; BR-KYXO-SESS-007.
- Testability: Limited by existing data (GAP-E02).

---

# Session status states

## Rule BR-KYXO-SESS-003

- Feature / Module: Session status states / Development
- Requirement: REQ-KYXO-SESS-002
- Category: Business Rule
- Business Rule: A session whose agent is working (backend QUEUED, CONTEXT_BUILD, ANALYZING, PLANNING, IMPLEMENTING, EXECUTING, VALIDATING, REVIEWING) shows the list state "Working".
- Business Purpose: Show at a glance that the agent is running.
- Trigger Condition: Backend status moves through the active chain.
- Input: Backend session status.
- Output: List state "Working".
- Expected Behaviour: Row shows Working while the chain is active.
- Exception Behaviour: Not documented (unknown backend status).
- Validation: None documented.
- Priority: High
- Risk: High (unverified mapping; naming conflict GAP-C01 affects all state rules).
- Source: SRC-1 para 544 and 592 ("Source code. Not verified live."), glossary paras 1081-1082
- Confidence: Source-code-only
- Approval Status: Approved (2026-11-19); source-code-only; approved as intended behavior (business-approval.md)
- Application Component / Evidence Reference: SRC-2 transient "Working" row observed 2026-11-18 (evidence only)
- Automation Layer: Manual. Tests cannot start an agent run, so Working cannot be produced.
- Dependencies: Backend status mapping; agent run (forbidden to tests).
- Testability: Untestable by automation in this scope (GAP-E02).

## Rule BR-KYXO-SESS-004

- Feature / Module: Session status states / Development
- Requirement: REQ-KYXO-SESS-002
- Category: Business Rule
- Business Rule: A session whose agent has paused for a question or an approval of a risky command (AWAITING_APPROVAL) shows the list state "Needs input"; it continues only after the user answers.
- Business Purpose: Direct user attention to sessions blocked on them.
- Trigger Condition: Backend status AWAITING_APPROVAL.
- Input: Backend session status.
- Output: List state "Needs input".
- Expected Behaviour: Row shows Needs input until answered.
- Exception Behaviour: Not documented.
- Validation: None documented.
- Priority: High
- Risk: High (only evidenced by a component-harness fixture).
- Source: SRC-1 paras 549, 592, 1083 (harness fixture; not verified live)
- Confidence: Source-code-only
- Approval Status: Approved (2026-11-19); source-code-only; approved as intended behavior (business-approval.md)
- Application Component / Evidence Reference: None observed live (SRC-2 "Not yet observed")
- Automation Layer: Manual. Cannot be produced without an agent run.
- Dependencies: Agent run; interaction dock (out of scope).
- Testability: Untestable by automation in this scope.

## Rule BR-KYXO-SESS-005

- Feature / Module: Session status states / Development
- Requirement: REQ-KYXO-SESS-002
- Category: Business Rule
- Business Rule: The list can show a session as "Ready", meaning the run finished and its changes are ready for review and a pull request.
- Business Purpose: Show which sessions await review and PR.
- Trigger Condition: Backend status COMPLETED (documented for the detail surface).
- Input: Backend session status.
- Output: List state "Ready".
- Expected Behaviour: Row shows Ready for a finished session.
- Exception Behaviour: Not documented.
- Validation: None documented.
- Priority: High
- Risk: High. The document never states a COMPLETED-to-Ready list mapping; it is implied by para 554 ("Completed ... ready for review and a PR") plus glossary para 1083 ("Ready: review and PR"). The detail surface uses "Completed", and observed rows show "Completed ... Ready" (GAP-C01, GAP-U07).
- Source: SRC-1 paras 553-554, 592, 1083
- Confidence: Source-code-only (mapping implied, not stated)
- Approval Status: Approved (2026-11-19); source-code-only; approved as intended behavior (business-approval.md)
- Application Component / Evidence Reference: SRC-2 rows: 11 rows prefixed "Completed" with state "Ready"
- Automation Layer: UI against existing completed sessions, once GAP-C01 is decided. Do not hardcode the expected text until the business decides between "Ready" and "Completed".
- Dependencies: Existing completed sessions; decision on GAP-C01.
- Testability: Testable on existing data; expected wording blocked by GAP-C01.

## Rule BR-KYXO-SESS-006

- Feature / Module: Session status states / Development
- Requirement: REQ-KYXO-SESS-002
- Category: Business Rule
- Business Rule: A session in FAILED, BLOCKED, CANCELLED or ROLLED_BACK shows the list state "Failed".
- Business Purpose: Group all unsuccessful outcomes under one visible state.
- Trigger Condition: Backend status in the failure set.
- Input: Backend session status.
- Output: List state "Failed".
- Expected Behaviour: Row shows Failed for any of the four statuses.
- Exception Behaviour: Refusals (no repository, no permission, runtime offline) appear as toasts or inline messages, not as list rows.
- Validation: None documented.
- Priority: High
- Risk: High (only the "no repository" refusal was verified live; whether a user-stopped session should show Failed is not stated, GAP-C02).
- Source: SRC-1 para 569, 592, 1081
- Confidence: Source-code-only (the "no repository" refusal is documented as verified live, but that is not a list-state behavior)
- Approval Status: Approved (2026-11-19); source-code-only; approved as intended behavior (business-approval.md)
- Application Component / Evidence Reference: SRC-2 rows: 3 rows prefixed "Failed" with state "Failed"
- Automation Layer: UI against existing failed sessions. Only FAILED is distinguishable; BLOCKED, CANCELLED and ROLLED_BACK cannot be told apart in the list or produced by tests. The accidental session "Define Task Scope and Objectives" is not eligible as seed data (GAP-E05).
- Dependencies: Existing failed sessions; BR-KYXO-SESS-003 chain.
- Testability: Partly testable.

## Rule BR-KYXO-SESS-007

- Feature / Module: Archive / Development
- Requirement: REQ-KYXO-SESS-008, REQ-KYXO-SESS-009
- Category: Business Rule
- Business Rule: Archived is separate from session status, and archived sessions are reached through "Show archived".
- Business Purpose: Keep archiving independent of the work outcome.
- Trigger Condition: User archives a session or uses Show archived.
- Input: Session archived flag.
- Output: Session shown in the archived view; its status state is unchanged.
- Expected Behaviour: Archiving does not alter the status state shown; archived sessions are listed via Show archived. An archived session is not shown in the default (non-archived) list until it is unarchived.
- Exception Behaviour: Not documented. How to archive, confirm, undo or unarchive is not documented (GAP-M03, GAP-M04, GAP-M14).
- Validation: None documented.
- Priority: High
- Risk: High (data modification; behavior mostly undocumented).
- Source: SRC-1 para 592 (and 502 for the Show archived control), source code, not verified live, plus business decision 2026-11-19 (see business-approval.md)
- Confidence: Source-code-only
- Approval Status: Approved (2026-11-19); source-code-only; approved as intended behavior (business-approval.md)
- Application Component / Evidence Reference: SRC-2 buttons "Archive session" (per row) and "Show archived"; behavior not observed
- Automation Layer: UI, reversible only. Allowed only on an agreed seed session; the test must restore the original archived state on every outcome (SRC-3, GAP-E04). Blocked until the seed session is agreed and the archive/unarchive behavior is confirmed.
- Dependencies: Agreed seed session; BR-KYXO-SESS-002.
- Testability: Testable only with agreed data and confirmed behavior.

---

# Filter and sharing

## Rule BR-KYXO-SESS-008

- Feature / Module: Filter tabs / Development
- Requirement: REQ-KYXO-SESS-003
- Category: Business Rule
- Business Rule: The sessions list can be filtered All / Mine / Shared.
- Business Purpose: Narrow the list by ownership or sharing.
- Trigger Condition: User selects a tab.
- Input: Selected tab.
- Output: Matching sessions.
- Expected Behaviour: Each tab shows its subset. Definitions of Mine and Shared are not documented (GAP-M05).
- Exception Behaviour: Not documented (empty tab).
- Validation: None documented.
- Priority: Medium
- Risk: Medium (undefined; single user cannot distinguish Mine from Shared).
- Source: SRC-1 para 590 (10.3, source code, not verified live)
- Confidence: Source-code-only
- Approval Status: Approved (2026-11-19); source-code-only; approved as intended behavior (business-approval.md)
- Application Component / Evidence Reference: SRC-2 tablist "Which sessions": All (default), Mine, Shared; contents not observed. "All selected by default" is observed only, not a rule.
- Automation Layer: UI, limited. Tab presence and switching only; subset correctness untestable with one user (GAP-E01).
- Dependencies: Ownership and sharing data; BR-KYXO-SESS-009 to 011.
- Testability: Limited.

## Rule BR-KYXO-SESS-009

- Feature / Module: Sharing indicators / Development
- Requirement: REQ-KYXO-SESS-010
- Category: Business Rule
- Business Rule: Sessions are Private by default. The Share dialog grants Can view or Can collaborate to people or to the whole project.
- Business Purpose: Protect session visibility by default.
- Trigger Condition: Session creation; sharing action.
- Input: Sharing setting.
- Output: Private state until shared.
- Expected Behaviour: A session not shared is Private (lock).
- Exception Behaviour: Not documented. Session sharing is controlled by DEVTOOLS_* flags whose state here is unknown (para 1163, GAP-U09).
- Validation: None documented.
- Priority: Medium
- Risk: Medium (the list-level indicator for Private is undocumented; observed rows show none, GAP-C03).
- Source: SRC-1 para 596 (source code, not verified live)
- Confidence: Source-code-only
- Approval Status: Approved (2026-11-19); source-code-only; approved as intended behavior (business-approval.md)
- Application Component / Evidence Reference: SRC-2 open-session header button "Sharing: Private..." (evidence only)
- Automation Layer: UI (view the sharing state of an existing session). The Share dialog and share/unshare are outside the Sessions list scope; if used, reversible only (SRC-3).
- Dependencies: Share dialog (out of scope); DEVTOOLS_* flags.
- Testability: Testable on existing sessions.

## Rule BR-KYXO-SESS-010

- Feature / Module: Sharing indicators / Development
- Requirement: REQ-KYXO-SESS-010
- Category: Business Rule
- Business Rule: The list shows "👥 N" for shared sessions.
- Business Purpose: Show that a session is shared and with how many.
- Trigger Condition: Session is shared.
- Input: Share count.
- Output: "👥 N" on the row.
- Expected Behaviour: Shared rows show the indicator. What N counts is not documented (GAP-M11).
- Exception Behaviour: Not documented.
- Validation: None documented.
- Priority: Medium
- Risk: Medium. Observed rows show "Shared with <project>" and "2 people" instead of "👥 N" (GAP-C03, not resolved here).
- Source: SRC-1 para 596 (source code, not verified live)
- Confidence: Source-code-only
- Approval Status: Approved (2026-11-19); source-code-only; approved as intended behavior (business-approval.md)
- Application Component / Evidence Reference: SRC-2 rows "Shared with Kyxo Overview Bhagyashree" (2), "2 people" (2)
- Automation Layer: UI against existing shared sessions; expected text blocked by GAP-C03.
- Dependencies: BR-KYXO-SESS-009; existing shared sessions; DEVTOOLS_* flags.
- Testability: Testable only on existing shared sessions (GAP-E06).

## Rule BR-KYXO-SESS-011

- Feature / Module: Sharing indicators / Development
- Requirement: REQ-KYXO-SESS-010
- Category: Business Rule
- Business Rule: The list shows "⚠ Needs owner" when a session's owner is gone.
- Business Purpose: Flag ownership risk.
- Trigger Condition: Owner no longer exists.
- Input: Owner state.
- Output: "⚠ Needs owner" on the row.
- Expected Behaviour: Indicator appears for ownerless sessions.
- Exception Behaviour: Not documented.
- Validation: None documented.
- Priority: Low
- Risk: Medium (never observed; cannot be produced).
- Source: SRC-1 para 596 (source code, not verified live)
- Confidence: Source-code-only
- Approval Status: Approved (2026-11-19); source-code-only; approved as intended behavior (business-approval.md)
- Application Component / Evidence Reference: None (SRC-2 "Not yet observed")
- Automation Layer: Manual (not producible in this environment). Untestable at single user level (GAP-E01).
- Dependencies: Ownership data; second user.
- Testability: Untestable in this scope.

---

# Open a session

## Rule BR-KYXO-SESS-012

- Feature / Module: Open a past session / Development
- Requirement: REQ-KYXO-SESS-007
- Category: Happy Path
- Business Rule: A user opens a session in DevTools.
- Business Purpose: Review earlier work.
- Trigger Condition: User selects a session.
- Input: Session selection.
- Output: The session opens.
- Expected Behaviour: The selected session opens for viewing. How the list row triggers this, selected-row indication and error cases are not documented (GAP-M10).
- Exception Behaviour: Not documented.
- Validation: None documented.
- Priority: High
- Risk: Low
- Source: SRC-1 para 490 (general Purpose statement, not list-specific)
- Confidence: Documented, general only (list-row mechanism is not stated and live sessions were not exercised, paras 497-499)
- Approval Status: Approved (2026-11-19) (business-approval.md)
- Application Component / Evidence Reference: SRC-2 session route `/…/development/sessions/:sessionId` and header
- Automation Layer: UI. View only. Never send a message, resume or start a run.
- Dependencies: Existing session.
- Testability: Testable on existing data.

---

# Business-decision rules (approved 2026-11-19)

Source for 013 to 015: Business decision 2026-11-19 (see business-approval.md). Confidence: documented by business decision. Not in the onboarding document; the observed UI (SRC-2) is evidence only.

## Rule BR-KYXO-SESS-013

- Feature / Module: Search / Development
- Requirement: REQ-KYXO-SESS-004
- Category: Business Rule
- Business Rule: Typing text in the Sessions Search box shows only sessions whose title contains that text; clearing the box shows the full list again. Nothing is asserted about case sensitivity or other searched fields.
- Business Purpose: Find a session quickly.
- Trigger Condition: User types in, or clears, the Search box.
- Input: Search text.
- Output: Filtered or full session list.
- Expected Behaviour: Only sessions whose title contains the text are listed; clearing restores the full list.
- Exception Behaviour: Not decided (empty result message, other searched fields, case sensitivity).
- Validation: None decided.
- Priority: Medium
- Risk: Medium
- Source: Business decision 2026-11-19 (see business-approval.md)
- Confidence: Documented by business decision
- Approval Status: Approved (2026-11-19)
- Application Component / Evidence Reference: SRC-2 textbox "Search..." (behavior not observed)
- Automation Layer: UI. Use titles of existing sessions.
- Dependencies: Existing sessions; BR-KYXO-SESS-001.
- Testability: Testable at single user level.

## Rule BR-KYXO-SESS-014

- Feature / Module: Refresh / Development
- Requirement: REQ-KYXO-SESS-005
- Category: UI Rule
- Business Rule: Clicking "Refresh session list" reloads the list without leaving the Development page.
- Business Purpose: Pick up changes to the list.
- Trigger Condition: User clicks "Refresh session list".
- Input: Click.
- Output: Reloaded list on the same page.
- Expected Behaviour: The list reloads and the user stays on the Development page.
- Exception Behaviour: Not decided (loading indication, preserved search or tab, failure).
- Validation: None decided.
- Priority: Low
- Risk: Low
- Source: Business decision 2026-11-19 (see business-approval.md)
- Confidence: Documented by business decision
- Approval Status: Approved (2026-11-19)
- Application Component / Evidence Reference: SRC-2 button "Refresh session list"
- Automation Layer: UI
- Dependencies: BR-KYXO-SESS-001.
- Testability: Testable.

## Rule BR-KYXO-SESS-015

- Feature / Module: Today / Older grouping / Development
- Requirement: REQ-KYXO-SESS-006
- Category: UI Rule
- Business Rule: Sessions are listed under "Today" and "Older" headings; a session created today is listed under "Today".
- Business Purpose: Orient users by recency.
- Trigger Condition: List loads.
- Input: Session creation dates.
- Output: Sessions under Today or Older.
- Expected Behaviour: Both headings are used; a session created today appears under Today.
- Exception Behaviour: Not decided (sort order, boundary definition, empty Today group).
- Validation: None decided.
- Priority: Low
- Risk: Low (date-relative data, GAP-E03; tests cannot create a session today)
- Source: Business decision 2026-11-19 (see business-approval.md)
- Confidence: Documented by business decision
- Approval Status: Approved (2026-11-19)
- Application Component / Evidence Reference: SRC-2 groups "Today", "Older"
- Automation Layer: UI. Do not hardcode dates; the Today group may be empty on a given day.
- Dependencies: Existing sessions; BR-KYXO-SESS-001.
- Testability: Testable on existing data; "created today" depends on data.

---

# Dependency diagram

```
Existing sessions (cannot be created by tests)
        |
        v
Sessions list (BR-001, 002)
   |-- backend status --> list state Working / Needs input / Ready / Failed (BR-003..006)
   |-- archived flag  --> Archive / Show archived (BR-007)
   |-- All / Mine / Shared filter (BR-008)
   |-- sharing data --> Private (BR-009) --> Shared count (BR-010) / Needs owner (BR-011)
   |-- Search / Refresh / Today-Older grouping (BR-013, 014, 015)
   '-- select row --> Open session, view only (BR-012)
```

# Features with no behavior rule beyond the approved decisions

| Requirement | Note |
|---|---|
| REQ-KYXO-SESS-008 / 009 archive action and unarchive | Only the status separation is documented (BR-007). Archive/unarchive tests may use only the session "Define Task Scope and Objectives" and must restore it. |

Former gaps for REQ-004, 005, 006 are now covered by BR-013 to 015. See `business-rule-gap-analysis.md`.
