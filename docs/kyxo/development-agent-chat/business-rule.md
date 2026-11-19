# Business Rules - Kyxo / Development -> Agent chat (standard rules)

- Application: Kyxo | Domain: development-agent-chat
- Date: 2026-11-19 | Prepared by: business-rule-analyzer
- AI_SYSTEM: true. This file holds **standard (non-AI) rules only**. AI behavior rules for REQ-KYXO-AGENT-009, 010, 011, 012, 018 and 020 belong to `ai-behavior-analyzer` (`ai/`), which runs next. Where a rule below depends on them, the AI requirement ID is named in Dependencies.
- Approval status: **Not approved.** Business review required (see `business-rule-gap-analysis.md`, "Questions for business decision").

## ID scheme

Rule IDs use the local scheme `BR-KYXO-AGENT-nnn` (analyst-assigned, not from any source). Requirement IDs `REQ-KYXO-AGENT-nnn` are also analyst-assigned. The shared `BR-nnn` scheme is not used, to avoid collisions across domains; `@BR_` tags and RTM rows must carry the full local ID (marker form `@BR_KYXO_AGENT_001`).

## Sources and confidence

| Ref | Source |
|---|---|
| SRC-1 | Onboarding document, text extract `docs/kyxo/development-sessions/supporting-documents/onboarding-doc-text-extract.txt` (para N = extract line index). The only approved source. |
| SRC-2 | `supporting-documents/agent-chat-observed-2026-11-18.md`. Evidence of current behavior only. Never the source of a rule. |
| SRC-3 | `application-classification.md` (scope and safety constraints) |

Confidence values (taken from the labels in SRC-1):

- **Documented-live**: stated in SRC-1 and labelled "Running app" (verified in the running app).
- **Source-code-only**: SRC-1 says "from source code; not verified live" (paras 499, 584 and per-row labels). Kept as a rule, listed for business confirmation.
- **Harness-fixture**: SRC-1 says "Component harness (fixture)". Not a live session. Kept as a rule, listed for business confirmation.

No rule is based on SRC-2 alone. Observed-only behavior (title auto-rename, Queue follow-up) is not a rule; see the gap analysis.

## Global testability constraints (apply to every rule marked "needs send")

- Any rule that needs a task to be sent can be automated **only against a throwaway sandbox GitHub repository, which has not yet been provided (GAP-U10)**. No such test may be automated or run until it exists.
- Side effects (branch, commits, PR) are verified in the system of record, the sandbox repository on GitHub, not only in the UI.
- Single user level (one SSO account): permission variants cannot be tested.
- Rules checkable without sending (Send enablement, composer options) need no sandbox but must not press Send.
- No Salesforce components apply.

---

# Send and preconditions

## Rule BR-KYXO-AGENT-001

- **Feature / Module:** Send a task / Development composer (REQ-KYXO-AGENT-001)
- **Business Rule:** Send is available only when an instruction is entered and a connected repository is selected.
- **Business Purpose:** A session cannot start without a task and a target repository.
- **Priority:** High | **Category:** Validation Rule, UI Rule
- **Trigger / Input / Output:** Composer state (instruction text, selected repository) -> Send enabled or disabled.
- **Expected Behaviour:** Send stays disabled until a repository is chosen; the code guard is `if (!instruction.trim() || !selectedConnectionId) return` (so a blank instruction does not send).
- **Exception Behaviour:** No repository connected: Send disabled (the "no repository" refusal). Not documented: any message text.
- **Validation:** Both conditions required. SRC-1 states the repository condition and shows the code guard that includes the instruction condition. SRC-2 observed Send disabled with an empty input (consistent, evidence only).
- **Source:** SRC-1 paras 512, 521, 569 | **Confidence:** Documented-live (paras 521, 571 for the no-repository refusal); instruction condition from the code guard only.
- **Application Evidence:** Composer on `/development`: textbox "Describe a task, bug, or feature...", button "Send".
- **Dependencies:** BR-KYXO-AGENT-003; conflict GAP-C02 (two enablement conditions documented/observed separately).
- **Automation Layer:** UI. **Testability:** disabled-state checks need no send and no sandbox; the enabled path (clicking Send) needs the sandbox.
- **Risk:** Medium

## Rule BR-KYXO-AGENT-002

- **Feature / Module:** Send a task / work item binding (REQ-KYXO-AGENT-001)
- **Business Rule:** Binding a work item (Requirement, Defect, Task) is optional; only the repository is mandatory.
- **Business Purpose:** Allow tasks without a linked requirement.
- **Priority:** Medium | **Category:** Business Rule
- **Expected Behaviour:** The composer accepts an instruction with nothing bound. "Work items (N bound)" shows bound items when selected.
- **Exception Behaviour:** Not documented.
- **Validation:** Composer accepts text with no bound item (SRC-1: "This was verified").
- **Source:** SRC-1 paras 505-512 | **Confidence:** Documented-live
- **Application Evidence:** Composer "Add work items" control.
- **Dependencies:** BR-KYXO-AGENT-001
- **Automation Layer:** UI. **Testability:** enablement without a bound item needs no send; binding then sending needs the sandbox.
- **Risk:** Low

## Rule BR-KYXO-AGENT-003

- **Feature / Module:** Preconditions (REQ-KYXO-AGENT-021)
- **Business Rule:** Starting an agent run requires a connected GitHub repository (GitHub App or personal access token) and an LLM provider key.
- **Business Purpose:** Environment readiness for agent execution.
- **Priority:** High | **Category:** Business Rule
- **Expected Behaviour:** With both present, a session can run past creation.
- **Exception Behaviour:** Without a provider, AI features are unverified ("No providers configured", para 637); with no repository, Send is disabled (BR-001). Whether the agent shares the Kyxo AI assistant's service (unavailable 2026-11-18) is unknown.
- **Validation:** Preflight check of environment configuration; results of runs when a precondition is missing are Blocked, not pass or fail.
- **Source:** SRC-1 paras 55, 497, 637 | **Confidence:** Documented (environment boundary statement; current test-environment state unknown)
- **Application Evidence:** Environment; LLM Configuration page.
- **Dependencies:** precondition of every other rule. Related AI: REQ-KYXO-AGENT-018, 020.
- **Automation Layer:** Manual / environment preflight. **Testability:** sandbox repository not yet provided (GAP-U10); LLM provider state unconfirmed (GAP-U09).
- **Risk:** High

# Session creation, identity and branch

## Rule BR-KYXO-AGENT-004

- **Feature / Module:** Session creation (REQ-KYXO-AGENT-002)
- **Business Rule:** Sending a task creates a session that the user can follow while the agent works.
- **Business Purpose:** Immediate, traceable start of work.
- **Priority:** High | **Category:** Workflow Rule, Happy Path
- **Trigger / Input / Output:** Send with valid instruction and repository -> session created, on a working branch (BR-005).
- **Expected Behaviour:** "A session is created on branch kyxo/run-<id>. The agent progresses through its phases." While active the session shows as Working in the list.
- **Exception Behaviour:** Not documented.
- **Validation:** Session exists; its branch name matches BR-005/006.
- **Source:** SRC-1 paras 544, 851 (glossary para 1132) | **Confidence:** Source-code-only (para 852: "Not verified live").
- **Application Evidence:** The session route `/development/sessions/<sessionId>`, the "Working" list row and the header "Private" are SRC-2 observations only and are **not** documented in SRC-1 (see GAP-O01).
- **Dependencies:** BR-001, BR-003, BR-005
- **Automation Layer:** UI + system-of-record check. **Testability:** needs send; sandbox required.
- **Risk:** High

## Rule BR-KYXO-AGENT-005

- **Feature / Module:** Working branch (REQ-KYXO-AGENT-004)
- **Business Rule:** Every run gets its own working branch, `kyxo/run-<runId>` by default (or a descriptive `kyxo/...` name); agent changes go on that branch; merging happens on GitHub.
- **Business Purpose:** Isolate agent changes and trace code to the session.
- **Priority:** High | **Category:** Business Rule
- **Expected Behaviour:** Working branch name shown in the session; changes are made on it, not on the base branch.
- **Exception Behaviour:** Not documented. Whether and when the branch is pushed to GitHub, and whether the agent commits in Auto runs, is not documented (GAP-U05); cleanup and retention not documented (GAP-M14).
- **Validation:** Branch name starts with `kyxo/`; check in the sandbox repository.
- **Source:** SRC-1 paras 574, 588, 851 | **Confidence:** Source-code-only
- **Application Evidence:** Header branch text (SRC-2 observed `kyxo/feat-what-help-795537`, which is not the `kyxo/run-<id>` default: GAP-C04).
- **Dependencies:** BR-004
- **Automation Layer:** UI + GitHub API check. **Testability:** needs send; sandbox required; branch cleanup in sandbox required.
- **Risk:** High

## Rule BR-KYXO-AGENT-006

- **Feature / Module:** Working branch naming (REQ-KYXO-AGENT-004)
- **Business Rule:** Asking in plain words ("Create branch feature/x") names the working branch explicitly; this is handled before the run is dispatched.
- **Business Purpose:** Let the user choose the branch name.
- **Priority:** Medium | **Category:** Business Rule
- **Expected Behaviour:** The session's working branch carries the requested name.
- **Exception Behaviour:** Not documented (invalid or existing name, `kyxo/` prefix interaction).
- **Validation:** Working branch name equals the requested name; verify in the sandbox repository.
- **Source:** SRC-1 para 588 | **Confidence:** Source-code-only
- **Application Evidence:** none live
- **Dependencies:** BR-005
- **Automation Layer:** UI + GitHub API check. **Testability:** needs send; sandbox required.
- **Risk:** Medium

# Activity, control and states

## Rule BR-KYXO-AGENT-007

- **Feature / Module:** Activity stream and phases (REQ-KYXO-AGENT-005)
- **Business Rule:** The agent streams its activity and moves through phases QUEUED, CONTEXT_BUILD, ANALYZING, PLANNING, IMPLEMENTING, EXECUTING, VALIDATING, REVIEWING; the Agent surface shows the phase, Logs shows live logs.
- **Business Purpose:** Visibility into the agent run.
- **Priority:** High | **Category:** Workflow Rule, UI Rule
- **Expected Behaviour:** Activity stream lists events in order; the Agent surface shows the current phase with Pause and Stop; the list shows Working while active.
- **Exception Behaviour:** Errors appear in the activity stream (BR-012).
- **Validation:** Phase displayed matches progress. The phase names are backend statuses from source code; their on-screen wording is not documented (observed "Assembling context..." is evidence only, GAP-O02).
- **Source:** SRC-1 paras 490-493, 544, 594 | **Confidence:** Source-code-only (para 546)
- **Application Evidence:** Activity panel; Agent and Logs surfaces.
- **Dependencies:** BR-004. Related AI: REQ-KYXO-AGENT-009.
- **Automation Layer:** UI. **Testability:** needs send; sandbox required.
- **Risk:** Medium

## Rule BR-KYXO-AGENT-008

- **Feature / Module:** Stop (REQ-KYXO-AGENT-007)
- **Business Rule:** The user can pause or stop an active run at any time from the Agent surface.
- **Business Purpose:** Control cost and unwanted runs.
- **Priority:** High | **Category:** Workflow Rule
- **Expected Behaviour:** After Stop the run ends. CANCELLED belongs to the Failure/error group; "The list shows Failed" (para 569).
- **Exception Behaviour:** **Conflict (carried forward, not resolved): the state shown after Stop is undefined.** SRC-1 maps CANCELLED to the failure group and "Failed"; SRC-2 observed "Failed" (2026-11-18) and later "Ready" with a Cancelled icon (2026-11-19). See GAP-C01; cross-reference `docs/kyxo/development-sessions/business-rule-gap-analysis.md` and development-sessions GAP-C02. Pause and resume behavior is not documented (GAP-M12).
- **Validation:** The run stops (no further activity); expected state after Stop pending business decision. No assertion on the state until decided.
- **Source:** SRC-1 paras 544, 569, 749 | **Confidence:** Source-code-only
- **Application Evidence:** "Stop" button in the session (SRC-2).
- **Dependencies:** BR-007, BR-009, BR-012
- **Automation Layer:** UI + GitHub check that no further changes appear. **Testability:** needs send; sandbox required.
- **Risk:** High

## Rule BR-KYXO-AGENT-009

- **Feature / Module:** Session states (REQ-KYXO-AGENT-008)
- **Business Rule:** A session is presented in one of eight documented states: New session, Active, Needs input, Completed, Session with code changes, Acceptance / verification, Failure / error, PR / branch information. The list shows Working, Needs input, Ready or Failed.
- **Business Purpose:** Users know what the agent is doing.
- **Priority:** High | **Category:** Workflow Rule, UI Rule
- **Expected Behaviour:** The state shown matches agent progress: New (composing, nothing run); Active (agent working); Needs input (BR-010); Completed (BR-011); Failure group FAILED, BLOCKED, CANCELLED, ROLLED_BACK (BR-012).
- **Exception Behaviour:** State after Stop is in conflict (BR-008, GAP-C01). Acceptance state (6) is not in scope (GAP-U12).
- **Validation:** Displayed state consistent with the run. Only the New session state is verified live (screenshots 45, 47).
- **Source:** SRC-1 paras 531-583, 591 | **Confidence:** New session Documented-live; others Source-code-only or Harness-fixture
- **Application Evidence:** Session page; list badge; fixtures only for Needs input and Completed.
- **Dependencies:** BR-007. Overlaps BR-KYXO-SESS-002 in development-sessions (GAP-D01).
- **Automation Layer:** UI. **Testability:** states beyond New need a live run on the sandbox; Needs input and Completed may not be reachable on demand.
- **Risk:** Medium

## Rule BR-KYXO-AGENT-010

- **Feature / Module:** Needs input (REQ-KYXO-AGENT-008; AI behavior belongs to REQ-KYXO-AGENT-010, 011)
- **Business Rule:** When the agent pauses to ask a question or request approval for a risky command (AWAITING_APPROVAL), the session shows an interaction dock and continues only after the user answers.
- **Business Purpose:** Keep the user in control of the agent.
- **Priority:** High | **Category:** Approval Rule, UI Rule
- **Expected Behaviour:** The dock shows "Waiting for your approval" with Deny / Allow once, or questions and choices, or a free-text reply; the run continues only after an answer.
- **Exception Behaviour:** Not documented: Deny outcome, scope of Allow once, behavior on no answer (GAP-M09); what counts as "risky" or "unclear" (GAP-M06, M10).
- **Validation:** Dock controls displayed; run does not proceed until answered. This standard rule covers the dock only; **when** the agent asks or requests approval is AI behavior (REQ-KYXO-AGENT-010, 011) for ai-behavior-analyzer.
- **Source:** SRC-1 paras 492, 549-551, 582 | **Confidence:** Harness-fixture (para 551: not verified live)
- **Application Evidence:** Fixture screenshot 51 only.
- **Dependencies:** BR-007, BR-009; AI: REQ-KYXO-AGENT-010, 011
- **Automation Layer:** UI / Manual until a live trigger exists. **Testability:** needs a sandbox run and agent behavior outside test control; destructive commands must never be allowed against real repositories.
- **Risk:** High

## Rule BR-KYXO-AGENT-011

- **Feature / Module:** Completed session (REQ-KYXO-AGENT-008)
- **Business Rule:** When a run finishes (COMPLETED), the session shows it as completed, with changes ready for review and for a pull request.
- **Business Purpose:** Signal that work is ready for review.
- **Priority:** Medium | **Category:** Workflow Rule
- **Expected Behaviour:** Session details show status, duration and step count (example "Completed · 23m 0s · 31 steps").
- **Exception Behaviour:** Not documented.
- **Validation:** Completed state shown; Changes and PR chips available (BR-013).
- **Source:** SRC-1 paras 553-556, 577-578 | **Confidence:** Harness-fixture
- **Application Evidence:** Fixture screenshot 50 only.
- **Dependencies:** BR-007, BR-009
- **Automation Layer:** UI. **Testability:** needs a complete live run on the sandbox; no run duration limit defined (GAP-M07).
- **Risk:** Medium

## Rule BR-KYXO-AGENT-012

- **Feature / Module:** Failure and refusal handling (REQ-KYXO-AGENT-019)
- **Business Rule:** Failures and refusals are shown to the user: the failure group is FAILED, BLOCKED, CANCELLED, ROLLED_BACK; the list shows Failed; the activity stream shows the error; refusals (no repository, no permission, runtime offline) appear as toasts or inline messages.
- **Business Purpose:** Give the user a clear recovery path.
- **Priority:** Medium | **Category:** Negative Scenario, UI Rule
- **Expected Behaviour:** The error appears in the activity stream and the state reflects failure; the refusal appears as a toast or inline message.
- **Exception Behaviour:** Message wording not documented (GAP-M11). CANCELLED mapping conflicts with observation (GAP-C01).
- **Validation:** Failure indication visible; no wording assertion until supplied. Only the "no repository" refusal (Send disabled) is verified live (para 571).
- **Source:** SRC-1 paras 569-571 | **Confidence:** "No repository" Documented-live; others Source-code-only
- **Application Evidence:** Session list and activity.
- **Dependencies:** BR-001, BR-009; BR-017 (runtime offline)
- **Automation Layer:** UI; failure modes need mocking (network or runner state). **Testability:** no-repository refusal needs no send; others need sandbox runs or mocks.
- **Risk:** Medium

# Review surfaces and pull request

## Rule BR-KYXO-AGENT-013

- **Feature / Module:** Changes and review (REQ-KYXO-AGENT-013)
- **Business Rule:** A session with code changes exposes the Changes N chip (diff and change sets) and the Review N chip (review findings); the user reviews them before opening a pull request. Header chips: Changes, Review, PR, CI, Agent, Logs.
- **Business Purpose:** Human review before delivery.
- **Priority:** High | **Category:** UI Rule
- **Expected Behaviour:** Chips open the diff, change sets and findings; checks are shown.
- **Exception Behaviour:** Not documented.
- **Validation:** Diff shown corresponds to the branch changes in the sandbox repository (side effect verified on GitHub).
- **Source:** SRC-1 paras 493, 559-561, 594, 853-856 | **Confidence:** Source-code-only
- **Application Evidence:** none live
- **Dependencies:** BR-009, BR-011. Related AI: REQ-KYXO-AGENT-009 (correctness of the changes).
- **Automation Layer:** UI + GitHub API. **Testability:** needs a completed run on the sandbox.
- **Risk:** Medium

## Rule BR-KYXO-AGENT-014

- **Feature / Module:** Pull request (REQ-KYXO-AGENT-014)
- **Business Rule:** Creating a pull request is an explicit user action; merging happens on GitHub.
- **Business Purpose:** Human control over delivery.
- **Priority:** High | **Category:** Business Rule, Security Rule
- **Expected Behaviour:** No PR exists until the user acts (Create PR); Kyxo does not merge.
- **Exception Behaviour:** Not documented. Whether the working branch is pushed before PR creation is **not documented** (GAP-U05, carried forward, unresolved).
- **Validation:** Verify in the sandbox repository that no PR exists after a completed run until the user creates one, and that none is merged by Kyxo. Zero-tolerance candidate (safety), pending approval.
- **Source:** SRC-1 paras 574, 862-863, 905 | **Confidence:** Harness-fixture / Source-code-only (para 576: live PR creation not verified)
- **Application Evidence:** none live
- **Dependencies:** BR-005, BR-013
- **Automation Layer:** UI + GitHub API. **Testability:** needs sandbox; PRs created must be closed and cleaned up (retention not documented, GAP-M14).
- **Risk:** High

## Rule BR-KYXO-AGENT-015

- **Feature / Module:** PR information (REQ-KYXO-AGENT-014)
- **Business Rule:** The PR strip shows `#number . repo . head -> base . status . CI`; Session details list each PR with its checks and "Ready / Not ready to merge" reasons; CI summaries show passed, failed, cancelled, unknown or partial.
- **Business Purpose:** Show delivery status.
- **Priority:** Medium | **Category:** UI Rule
- **Expected Behaviour:** Strip and details reflect the PR on GitHub.
- **Exception Behaviour:** Not documented.
- **Validation:** Strip values equal the PR attributes on GitHub.
- **Source:** SRC-1 paras 574, 577-583 | **Confidence:** Harness-fixture
- **Application Evidence:** Fixture screenshots 50, 52 only.
- **Dependencies:** BR-014
- **Automation Layer:** UI + GitHub API. **Testability:** needs sandbox PR; CI states depend on repository checks.
- **Risk:** Medium

# Run options and surfaces

## Rule BR-KYXO-AGENT-016

- **Feature / Module:** Run mode (REQ-KYXO-AGENT-015)
- **Business Rule:** Run mode Auto lets the agent make changes; Plan only investigates and proposes.
- **Business Purpose:** Choose between making changes and a proposal.
- **Priority:** High | **Category:** Business Rule
- **Expected Behaviour:** Auto: changes may be made. Plan only: investigation and proposal, no code changes.
- **Exception Behaviour:** Not documented. Whether Plan only blocks every write (branch, commit) is unknown (GAP-U03).
- **Validation:** Plan only: no commits on the sandbox repository. Auto: changes on the working branch.
- **Source:** SRC-1 paras 519, 750 | **Confidence:** Documented-live for the option and its description (composer); outcome Source-code-only
- **Application Evidence:** Composer "Run mode: Auto" (SRC-2; Plan only not observed).
- **Dependencies:** BR-001
- **Automation Layer:** UI (option present) + GitHub API (effect). **Testability:** option checks need no send; effect needs sandbox.
- **Risk:** High

## Rule BR-KYXO-AGENT-017

- **Feature / Module:** Execution routing (REQ-KYXO-AGENT-016)
- **Business Rule:** Execution mode (composer label "Execution routing") offers Auto (picks per task), API (read-only: quick answers through the GitHub API, no runner) and Cloud runner (full shell, dependency install and verification); "Runs on: Kyxo Managed" is set by the administrator.
- **Business Purpose:** Match compute to the task.
- **Priority:** Medium | **Category:** Business Rule, Integration Rule
- **Expected Behaviour:** The option chosen determines whether commands run and changes are made.
- **Exception Behaviour:** Runtime offline produces a toast or inline message (para 569). Kyxo Managed was Offline in the documented environment (paras 530, 638); current state unknown (GAP-U04). Terminology difference: GAP-C03.
- **Validation:** Three options available; effect of API read-only (no changes) verified in the sandbox repository.
- **Source:** SRC-1 paras 520, 526-530, 569, 750 | **Confidence:** Documented-live for the options (screenshot 49); outcomes Source-code-only
- **Application Evidence:** Composer "Execution routing: Auto" (SRC-2; other options not observed).
- **Dependencies:** BR-001, BR-003, BR-012
- **Automation Layer:** UI (options) + GitHub API (effect); Integration. **Testability:** options need no send; effect needs sandbox and an available runner.
- **Risk:** Medium

## Rule BR-KYXO-AGENT-018

- **Feature / Module:** Session surfaces (REQ-KYXO-AGENT-017)
- **Business Rule:** Panels open beside the activity stream: acceptance, agent-run (phase, Pause, Stop), changes, checks, live-logs, plan, pull-request, queue (turn queue), review, session-details.
- **Business Purpose:** Let users inspect the run.
- **Priority:** Medium | **Category:** UI Rule
- **Expected Behaviour:** Each surface can be opened from the session.
- **Exception Behaviour:** Not documented. The queue surface and the follow-up box are not described (GAP-M04).
- **Validation:** Surface list only; content is covered by BR-007, 013, 015.
- **Source:** SRC-1 para 594 | **Confidence:** Source-code-only
- **Application Evidence:** Header controls (SRC-2: Session details, Refresh session, Session work items, Sharing).
- **Dependencies:** BR-004
- **Automation Layer:** UI. **Testability:** needs send; sandbox required.
- **Risk:** Low

## Rule BR-KYXO-AGENT-019

- **Feature / Module:** Repair re-run (REQ-KYXO-AGENT-019; scope pending, GAP-U12)
- **Business Rule:** "Ask Kyxo to fix", from a failed acceptance criterion, re-runs the agent on the same session.
- **Business Purpose:** Recovery path after a failed verification.
- **Priority:** Low | **Category:** Workflow Rule
- **Expected Behaviour:** The agent re-runs in the same session.
- **Exception Behaviour:** Not documented.
- **Validation:** Not testable until acceptance is confirmed in scope and a live acceptance verdict exists.
- **Source:** SRC-1 para 600 | **Confidence:** Source-code-only
- **Application Evidence:** none
- **Dependencies:** BR-012; acceptance surface (GAP-U12)
- **Automation Layer:** Manual (pending scope decision). **Testability:** needs a bound requirement with criteria (seeded requirement 10314 has none, para 860) and a sandbox run.
- **Risk:** Low

---

# Requirements without a standard rule here

| Requirement | Reason |
|---|---|
| REQ-KYXO-AGENT-003 (title) | Observed only (GAP-M03); not a rule |
| REQ-KYXO-AGENT-006 (follow-up, Queue) | Observed only (GAP-M04); not a rule |
| REQ-KYXO-AGENT-009, 010, 011, 012, 018, 020 (AI) | AI behavior rules for ai-behavior-analyzer. Standard counterparts: BR-007, 010, 013 |
