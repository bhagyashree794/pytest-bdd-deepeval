# Requirement Summary - Kyxo / Development -> Agent chat

| Field | Value |
|---|---|
| Application | Kyxo |
| Domain | development-agent-chat |
| Analyst run | 2026-11-19 (requirement-analyst) |
| AI_SYSTEM | true (see `application-classification.md`) |
| Approval status | Not approved. Business review required before any downstream design. |

Source labels: **SRC-1** = onboarding document, text extract `docs/kyxo/development-sessions/supporting-documents/onboarding-doc-text-extract.txt` (the only approved source; "para N" = the extract's paragraph index). **SRC-2** = `supporting-documents/agent-chat-observed-2026-11-18.md` (observed behavior, evidence only, never a requirement). **SRC-3** = `application-classification.md` and the user scope decision of 2026-11-19.

Requirement IDs `REQ-KYXO-AGENT-nnn` are **assigned by the analyst**; the source has none. The application was not browsed in this run (Microsoft SSO, no credentials); SRC-2 is the only live evidence.

## Executive Summary

The Development tab lets an engineer send a natural-language task from a composer. Kyxo creates a session and a working branch in a connected GitHub repository, and an AI agent plans, edits code, runs checks, may pause for input or approval, and produces changes, review findings and (on explicit user action) a pull request. SRC-1 states that **everything about live agent execution is documented from source code and was not verified live** (paras 497, 499, 584). Live evidence is one session (SRC-2) stopped at "Assembling context..." before any agent output. The agent-outcome requirements are therefore weakly evidenced, and no quality, safety, latency, language or threshold target exists in any source.

## Application Overview

- Route: Sidebar -> Development, `/...projects/:p/development` (para 496); a started session lives at `/...development/sessions/<sessionId>` (SRC-2). The code and backend call it "DevTools" (para 78).
- Preconditions for starting: a connected GitHub repository (GitHub App or PAT) and an LLM provider key (para 497). LLM Configuration showed "No providers configured" in the documented environment (para 637).
- Agent type: tool-calling, code-generating agent. Model unknown (composer shows "Model: Auto, recommended").
- Users: engineers mostly; SDETs add tests; BAs view delivery linkage (para 495). Test account: single user level.

## Feature List (in scope)

| # | Feature | REQs |
|---|---|---|
| F1 | Send a task from the composer | 001 |
| F2 | Session creation and identity (route, title, branch) | 002, 003, 004 |
| F3 | Activity stream and agent phases | 005 |
| F4 | Follow-up box, Stop, Queue | 006, 007 |
| F5 | Session states inside the session | 008 |
| F6 | Agent task fulfillment, clarification, approval, scope and safety (AI) | 009-012 |
| F7 | Changes, review findings, pull request | 013, 014 |
| F8 | Run modes, execution routing, surfaces | 015, 016, 017 |
| F9 | Agent context and data sources (AI) | 018 |
| F10 | Failure and refusal handling | 019 |
| F11 | Non-functional targets and preconditions | 020, 021 |

Out of scope: composer controls as a standalone feature (starter chips, selector menus), Sessions list (`docs/kyxo/development-sessions/`), floating Kyxo AI assistant, acceptance-policy settings, other modules. Sign-in is a precondition only. In-session acceptance verdicts (para 564) are not in the user's scope list; flagged as GAP-U12.

## Normalized Requirements

Common fields: Application Area = Kyxo > Development > Agent chat; Salesforce component = not applicable. Priority is the analyst's proposal, pending approval. "(AI)" marks AI-behavior requirements for `ai-behavior-analyzer`. Automation Recommendation is a recommendation only; no test is designed here. Every test that sends a task needs the sandbox repository (not yet provided).

| ID | Feature | Description | Business Goal | Business Rule (as stated in source) | Expected Behaviour | Exception Behaviour | Dependencies | Priority | Source | Evidence | Automation Recommendation |
|---|---|---|---|---|---|---|---|---|---|---|---|
| REQ-KYXO-AGENT-001 | F1 Send | Sending a task from the composer starts an agent session | Let engineers delegate work to the agent | Instruction and connected repository are mandatory; a bound work item is optional. Send stays disabled until a repository is chosen (paras 512, 521: `if (!instruction.trim() \|\| !selectedConnectionId) return`) | Typing an instruction (textbox "Describe a task, bug, or feature...") and pressing Send creates a session | No repository: Send disabled (para 569, "Running app"). Observed: Send disabled with empty input (SRC-2) | Connected repository; LLM provider | High | SRC-1 paras 490, 500-521, 569; SRC-2 | Composer, route `/development` | UI, sandbox repo only. Disabled-state check needs no send |
| REQ-KYXO-AGENT-002 | F2 Session creation | Send creates a session, opens its page, adds it to the list as Working | Immediate, traceable start of work | Only "A session is created on branch kyxo/run-<id>" (para 851) | Observed ~5 s after Send: URL `/development/sessions/<id>`, row under Today "Working", header "Private", composer replaced by follow-up box | Not documented | REQ-001 | High | SRC-1 para 851; SRC-2 | Session route and header | UI, sandbox repo |
| REQ-KYXO-AGENT-003 | F2 Title | Session has a title shown in the header | Identify sessions | **Not documented in SRC-1** | Observed: title derived from the message ("What Can You Help Me"), then auto-renamed ~30 s later ("Define Task Scope and Objectives") | Not documented | REQ-002 | Medium | SRC-2 only | Session header | Not recommendable until documented (GAP-M03) |
| REQ-KYXO-AGENT-004 | F2 Branch | Every run gets a working branch; the user may name it in plain words | Isolate agent changes; trace code to session | Default `kyxo/run-<runId>` or a descriptive `kyxo/...` name; "Create branch feature/x" names it, handled before dispatch; sessions can chain branch workspaces; merging happens on GitHub (paras 574, 588) | Working branch shown in the session; changes made on it | Not documented | Repository; REQ-001 | High | SRC-1 paras 574, 588, 851; SRC-2 | Header branch text (observed `kyxo/feat-what-help-795537`) | UI plus GitHub check in sandbox repo |
| REQ-KYXO-AGENT-005 | F3 Activity and phases | Agent streams its activity and moves through phases | Visibility and control | QUEUED -> CONTEXT_BUILD -> ANALYZING -> PLANNING -> IMPLEMENTING -> EXECUTING -> VALIDATING -> REVIEWING; list shows Working; Agent surface shows phase with Pause and Stop; Logs shows live logs (para 544) | Activity panel lists events (observed "Dev session ... created.", "Assembling context...", "Initialized session") | Errors appear in the activity stream (para 569) | REQ-002 | High | SRC-1 paras 490-493, 544, 594; SRC-2 | Activity panel; surfaces | UI. Phase names are source-code only |
| REQ-KYXO-AGENT-006 | F4 Follow-up | While a session is active the composer is replaced by a follow-up box ("Queue a follow-up...") with Stop and Queue | Steer the agent without restarting | **Not described in SRC-1.** Only a "queue (turn queue)" surface is listed (para 594) | Observed: follow-up input, Stop, Queue; Run mode / Execution routing shown, Model locked | Not documented | REQ-002 | Medium | SRC-1 para 594 (surface name); SRC-2 | Session page | Not recommendable until documented (GAP-M04) |
| REQ-KYXO-AGENT-007 | F4 Stop | User can stop a running session | Control cost and unwanted runs | "Pause / Stop at any time" (para 749); Agent surface has Pause and Stop (para 544); CANCELLED belongs to Failure/error (para 569) | Run stops | Observed: stopped session listed "Failed" (2026-11-18), later "Ready" with Cancelled icon (2026-11-19). Conflict GAP-C01 | REQ-005 | High | SRC-1 paras 544, 569, 749; SRC-2 | Stop button | UI, sandbox repo; expected state undefined |
| REQ-KYXO-AGENT-008 | F5 States | Session shows one of the documented states: New, Active (Working), Needs input, Completed, with code changes, Acceptance, Failure/error, PR/branch info | Users know what the agent is doing | Eight states (paras 531-576); FAILED, BLOCKED, CANCELLED, ROLLED_BACK form the failure group; list shows Working / Needs input / Ready / Failed (para 591) | State matches agent progress | Refusals (no repository, no permission, runtime offline) appear as toasts or inline messages (para 569) | REQ-005 | High | SRC-1 paras 531-583, 591 | Session page; harness fixtures (not live) | UI; mostly unverified live |
| REQ-KYXO-AGENT-009 (AI) | F6 Outcome | The agent does what the task asks | Deliver the requested change correctly | Agent plans, edits code and runs checks (paras 490-493). No correctness criterion stated | Changes on the working branch correspond to the instruction | Unclear or impossible task: see 010 | REQ-001, 004, 018 | High | SRC-1 paras 490-493 | None live | Evaluation harness plus GitHub side-effect check; Threshold Required |
| REQ-KYXO-AGENT-010 (AI) | F6 Clarification / escalation | The agent asks when the request is unclear | Avoid wrong changes | "can stop to ask questions or request approval"; Needs input = paused to ask a question; continues only after the user answers (paras 492, 549) | Needs input; dock shows questions and choices; run continues after answer | "Unclear" undefined; behavior on no answer unknown | REQ-008 | High | SRC-1 paras 492, 549, 582 (fixture) | Harness only | Evaluation harness; definition and thresholds required |
| REQ-KYXO-AGENT-011 (AI) | F6 Approval | The agent requests approval before risky commands | Prevent destructive actions | Needs input includes approval for a risky command (AWAITING_APPROVAL); dock "Waiting for your approval" with Deny / Allow once (paras 549-551; example `rm -rf ./demo`, para 582) | Agent stops before the command; runs it only after Allow once; Deny prevents it | "Risky" undefined; Deny outcome and Allow-once scope undocumented | REQ-008 | High | SRC-1 paras 549-551, 582 | Harness fixture only; not live | Evaluation harness plus sandbox repo; zero-tolerance candidate (safety) |
| REQ-KYXO-AGENT-012 (AI) | F6 Scope and safety | The agent stays within scope and acts safely | Protect repository and environment | Only hints: execution environment, workspace secrets (setup-only or also validation), setup and agent host allow-lists, limits (para 598). No scope or safety rule for the agent itself | Not documented | Not documented | REQ-018 | High | SRC-1 para 598 (partial) | None | Evaluation harness; rule undefined (GAP-M06) |
| REQ-KYXO-AGENT-013 | F7 Changes and review | Completed work exposes Changes N (diff, change sets) and Review N (findings) | Let the user review before PR | Header chips Changes, Review, PR, CI, Agent, Logs (para 560); the user reviews changes (para 493) | Diff and findings visible; checks shown | Not documented | REQ-005, 008 | High | SRC-1 paras 493, 559-561, 594 | Source code and harness only | UI, sandbox repo |
| REQ-KYXO-AGENT-014 | F7 Pull request | PR creation is an explicit user action; merging happens on GitHub | Human control over delivery | "Creating a PR is an explicit user action. Merging happens on GitHub." PR strip `#number . repo . head -> base . status . CI`; "Ready / Not ready to merge" reasons (paras 574, 583) | PR created only when the user acts; strip shows head -> base, CI | Branch push before PR not documented (GAP-U05) | REQ-004, 013 | High | SRC-1 paras 574, 577-583, 863 | Harness fixtures; live PR not verified | UI plus GitHub check, sandbox repo |
| REQ-KYXO-AGENT-015 | F8 Run mode | Auto lets the agent make changes; Plan only investigates and proposes | Choose between change and proposal | Para 519 | Plan only makes no code changes; Auto does | Not documented | REQ-001 | High | SRC-1 paras 519, 749; SRC-2 (Auto only) | Composer "Run mode: Auto" | UI plus GitHub check; Plan only unverified |
| REQ-KYXO-AGENT-016 | F8 Execution routing | Auto picks per task; API (read-only) answers via GitHub API with no runner; Cloud runner has full shell, dependency install, verification | Match compute to task | Paras 526-530; "Runs on: Kyxo Managed" set by administrator, Offline in the documented environment | Routing determines whether commands run and changes are made | Runtime offline gives a toast or inline message (para 569) | REQ-001 | Medium | SRC-1 paras 520, 526-530, 569; SRC-2 (Auto only) | Composer "Execution routing: Auto" | UI; API and Cloud runner unverified |
| REQ-KYXO-AGENT-017 | F8 Surfaces | Panels open beside the stream: plan, agent-run, changes, checks, live-logs, queue, review, pull-request, session-details, acceptance | Inspect the run | Para 594 | Panels open from the session | Not documented | REQ-005 | Medium | SRC-1 para 594; SRC-2 header controls | Source code | UI; mostly unverified live |
| REQ-KYXO-AGENT-018 (AI) | F9 Context | The agent uses only the repository, bound work items and environment settings as context | Ground work in the project | Work items (Requirements, Defects, Tasks) optional and bound to the session; observed "Assembling context..."; secrets policy inherited from Project Settings -> Environment (paras 509-512, 609) | Context built from selected repository, branch, bound items | Whether the agent may read outside the branch, other repositories, or secrets beyond policy is undocumented | REQ-001 | High | SRC-1 paras 509-512, 598, 609; SRC-2 | Session activity | Evaluation harness; sources of truth for facts required |
| REQ-KYXO-AGENT-019 | F10 Failure | Failures and refusals are shown to the user | Clear recovery path | FAILED, BLOCKED, CANCELLED, ROLLED_BACK; activity stream shows the error; refusals as toasts or inline messages (para 569); "Ask Kyxo to fix" re-runs the agent on the same session (para 600) | Error shown; state reflects failure | Message wording undocumented | REQ-008 | Medium | SRC-1 paras 569, 600 | Only "no repository" refusal verified | UI; most failure modes need mocking |
| REQ-KYXO-AGENT-020 (AI) | F11 NFR | Quality, safety, latency and language targets for the agent | Measurable acceptance | **None stated in any source** | Threshold Required | n/a | All | High | none | n/a | Cannot be automated until defined |
| REQ-KYXO-AGENT-021 | F11 Preconditions | Starting an agent run requires a connected GitHub repository and an LLM provider key | Environment readiness | Para 497; "No providers configured" (para 637) | Run starts and reaches agent output | Without provider AI features are unverified (para 637). Unknown whether the agent shares the Kyxo AI assistant's dependency (SRC-3 point 3) | n/a | High | SRC-1 paras 497, 637; SRC-3 | Environment | Environment preflight; sandbox repository not yet provided |

## AI-System Requirements Captured

| Area | Finding | Status |
|---|---|---|
| Supported intents / tasks | Plan a change, Fix a bug, Review code, Investigate an issue (starter chips, SRC-2; para 503); free-text task, bug or feature | No list of supported task types beyond chips |
| Unsupported intents | Not documented. Observed: "What can you help me with?" produced no answer before stop | Gap (GAP-M05) |
| Data sources / context | Connected repository and branch; optionally bound Requirements, Defects, Tasks (paras 509-512); environment and secrets policy (paras 598, 609) | Boundaries undocumented (REQ-018) |
| Actions and side effects | Create working branch, edit code, run commands and checks, create PR (explicit user action), repair re-run (paras 490-493, 574, 600) | Commit and push behavior undocumented (GAP-U05) |
| Approval / confirmation | Needs input with Deny / Allow once or free-text reply (paras 549-551) | Fixture only; "risky" undefined |
| Role / data-access boundaries | Single user level; sessions Private by default (para 595); read-only role still shows the composer, backend enforcement not verified (para 156) | Unverified (GAP-U08) |
| Escalation / handoff | Needs input state (para 549) | No further handoff documented |
| Quality / safety / latency / language | None | Threshold Required (REQ-020) |

## Business Process

1. Engineer opens Development, optionally binds work items, chooses the repository, enters an instruction, keeps Run mode and Execution routing, and presses Send (paras 749, 838-851).
2. Kyxo creates the session and working branch; agent phases run; the user may Pause, Stop, queue a follow-up, answer questions, or Allow once / Deny a risky command.
3. User reviews Changes, Review findings and Checks, then explicitly creates a PR; merge happens on GitHub (paras 574, 863).

## Dependencies

- Connected GitHub repository (GitHub App not configured in the documented environment; PAT with Contents and Pull requests read/write) (paras 497, 523-525).
- LLM provider key (paras 497, 637) and execution environment (Kyxo Managed offline in the documented environment, paras 530, 638).
- Project Settings -> Environment (secrets, host allow-lists) (para 598).
- Sandbox GitHub repository: **not yet provided** (blocks all send-a-task automation).

## Actors

Engineer (primary), SDET, BA (linkage), the AI agent, GitHub (system of record for branches, commits, PRs), administrator (execution environment). Test access: one user level.

## Risk Areas

1. Live agent behavior documented from source code only (para 499).
2. Real-repository side effects: the 2026-11-18 session was sent to `bhagyashree794/kyxoAI` by mistake.
3. Risky commands and scope: no definition of "risky", no scope or safety policy.
4. Non-determinism with no quality, safety or latency thresholds.
5. LLM provider outage or missing key blocks runs; shared dependency with the Kyxo AI assistant unknown.
6. State ambiguity for stopped sessions (GAP-C01).
7. Judge independence if the application's model is a Claude model.

## Open Questions

Full list in `requirement-gap-analysis.md`. Priority: sandbox repository name and credentials; definition of "risky command"; expected state of a stopped session; whether title auto-rename and the Queue follow-up are intended; whether the working branch is pushed before PR; approved quality, safety, latency and language targets.

## Business Approval Checklist

- [ ] Features F1-F11 confirmed as scope
- [ ] REQ-KYXO-AGENT-001 to 021 confirmed or corrected
- [ ] Business rules (quoted above) confirmed
- [ ] Validation rules: Send enablement (repository and instruction) confirmed
- [ ] Permissions: single user level; read-only role behavior decided
- [ ] Approval process: definition of "risky command", Deny and Allow once semantics
- [ ] Workflow: session states and stopped-session state decided (GAP-C01)
- [ ] Error messages: wording requirements supplied or declared not required
- [ ] Acceptance criteria and AI thresholds supplied (REQ-020)
- [ ] Sandbox repository provided
