# Requirement Gap Analysis - Kyxo / Development -> Agent chat

Sources: SRC-1 onboarding document extract (para N = paragraph index), SRC-2 observed behavior 2026-11-18 (evidence only), SRC-3 `application-classification.md` and the user scope decision. Nothing below is resolved; each item needs a business decision. Related: `docs/kyxo/development-sessions/requirement-gap-analysis.md`.

## Conflicting Rules

| ID | Conflict | Sources | REQ | Decision needed |
|---|---|---|---|---|
| GAP-C01 | A stopped session was observed as "Failed" in the list (2026-11-18) and later as "Ready" with a Cancelled status icon (2026-11-19). SRC-1 maps CANCELLED to the Failure group, "The list shows Failed" (para 569), and lists list states Working / Needs input / Ready / Failed (para 591). Cross-reference **GAP-C02 in the development-sessions gap analysis**. The state changed between days, so the intended state after Stop is unknown. | SRC-1 paras 569, 591; SRC-2 | 007, 008 | State a stopped session must show, in the session and in the list |
| GAP-C02 | SRC-1 says Send stays disabled until a repository is chosen (para 521). SRC-2 observed Send disabled when the input was empty, with the repository preselected. Two enablement conditions are documented/observed separately. | SRC-1 para 521; SRC-2 | 001 | Confirm both conditions |
| GAP-C03 | SRC-1 says "Execution mode" (paras 520, 526); the composer button reads "Execution routing". Same concept assumed. | SRC-1; SRC-2 | 016 | Confirm terminology |
| GAP-C04 | SRC-1: default branch `kyxo/run-<runId>`, or "a descriptive kyxo/... name" without saying when. Observed `kyxo/feat-what-help-795537` for a plain message with no branch request. | SRC-1 paras 574, 588; SRC-2 | 004 | Define the naming rule |

## Missing Requirements

| ID | Gap | REQ |
|---|---|---|
| GAP-M01 | No quality target for the agent (task correctness, checks passing, code quality). **Threshold Required**. | 009, 020 |
| GAP-M02 | No safety, security or privacy target (secret exposure, prompt injection from repository content, destructive commands). **Threshold Required**; zero-tolerance candidates pending approval. | 011, 012, 020 |
| GAP-M03 | Title generation and auto-renaming (title from the message, renamed ~30 s later) is observed but not documented: intended or not, when it stops, length and language rules. | 003 |
| GAP-M04 | Follow-up box ("Queue a follow-up..."), Queue and the "turn queue" surface are not described: when follow-ups run, order, behavior on a failed or stopped run. | 006 |
| GAP-M05 | Supported and unsupported tasks are not defined. A general question ("What can you help me with?") was accepted as a task. Out-of-scope task behavior unknown. | 009 |
| GAP-M06 | No definition of agent scope: files, repositories, branches, commands and hosts it may touch; what "risky command" means (para 582 gives only an `rm -rf` fixture). Host allow-lists exist (para 598) but their effect on the agent is not stated. | 011, 012 |
| GAP-M07 | No latency target (~5 s to first activity and ~30 s to rename were observed only), no run-duration limit, no timeout behavior. **Threshold Required**. | 020 |
| GAP-M08 | No language target (languages of task and replies, tone). **Threshold Required**. | 020 |
| GAP-M09 | Deny and Allow once outcomes undocumented: behavior after Deny, whether Allow once covers one command, behavior if the user never answers. | 011 |
| GAP-M10 | "Unclear request" undefined: no criterion for when the agent must ask instead of act. | 010 |
| GAP-M11 | No error-message wording requirements (toasts, inline messages, activity errors). | 019 |
| GAP-M12 | Pause is documented (para 544) but its behavior and resume are not; the scope names Stop and Queue only. | 007 |
| GAP-M13 | No documented behavior for concurrent sessions on the same repository or branch, or chained branch workspaces (para 588). | 004 |
| GAP-M14 | No retention, cleanup or deletion behavior for branches, sessions or PRs (needed for sandbox cleanup). | 004, 014 |

## Hidden or Unverified Rules

| ID | Item | Evidence |
|---|---|---|
| GAP-U01 | **Live agent behavior documented from source code only**: phases, Pause/Stop, diffs, logs, PR creation, acceptance verdicts (paras 497, 499, 584). Labels "Source code ... Not verified live" (paras 546, 561, 852, 856, 860) and "Component harness (fixture)" (paras 551, 556, 576, 582, 864). | SRC-1 |
| GAP-U02 | Eight-phase backend status chain (QUEUED ... REVIEWING) is source-code only; observed events were "Assembling context..." and "Initialized session". | SRC-1 para 544; SRC-2 |
| GAP-U03 | **Plan only vs Auto behavior not verified.** One sentence in SRC-1 (para 519); SRC-2 observed Auto only. Whether Plan only blocks all writes (branch, commit) is unknown. | SRC-1; SRC-2 |
| GAP-U04 | Execution routing API (read-only) and Cloud runner not verified; Kyxo Managed runner was Offline in the documented environment (paras 530, 638); current test-environment state unknown. | SRC-1; SRC-3 |
| GAP-U05 | **Whether the working branch is pushed to GitHub before PR creation is not documented**, nor whether the agent commits during Auto runs. Whether branch `kyxo/feat-what-help-795537` reached `bhagyashree794/kyxoAI` is unconfirmed (SRC-3 point 5). | SRC-1 para 574; SRC-3 |
| GAP-U06 | Needs input dock and approval flow shown only on a fixture (screenshot 51); live behavior unverified. | SRC-1 paras 551, 582 |
| GAP-U07 | Completed state and PR strip (screenshots 50, 52) are fixtures; live Completed with Changes, Review, PR, CI chips unverified. | SRC-1 paras 556, 576 |
| GAP-U08 | Role boundaries: a read-only role still shows the composer, backend enforcement not verified (para 156); only one user level exists in the test environment, so permission behavior cannot be tested. | SRC-1; SRC-3 |
| GAP-U09 | **Dependency on an LLM provider and a connected repository.** "Needs a connected repository and an LLM key to run" (paras 55, 497); "No providers configured" (para 637). Earlier sessions completed ("Ready") Oct 28 to Nov 5, so a provider may now be configured; unconfirmed. Whether the agent shares the Kyxo AI assistant's service that was unavailable on 2026-11-18 is unknown. | SRC-1; SRC-3 |
| GAP-U10 | **Sandbox repository not yet available.** No send-a-task test may be automated or run until a throwaway repository is connected and named. | SRC-3 |
| GAP-U11 | Application model unknown ("Model: Auto, recommended"); if it is a Claude model, judge independence cannot be assured (known limitation). | SRC-3 |
| GAP-U12 | Acceptance verdicts and remediation buttons (Verified / Failed / Verifying / Stale / Waived / Not verified; "Ask Kyxo to fix", "Add tests") appear in the session (paras 564, 600) but are not in the stated scope; acceptance-policy settings are explicitly out. Decide whether the in-session Acceptance surface belongs to this domain. | SRC-1 |
| GAP-U13 | "Private" sharing state in the session header (SRC-2) belongs to sessions scope; noted only. | SRC-2 |

## Deprecated Features

None identified.

## Duplicate Requirements

| ID | Item |
|---|---|
| GAP-D01 | Session states (REQ-008) overlap `REQ-KYXO-SESS-002` (list badges). Here they are session-internal; the stopped-state conflict is shared (GAP-C01 here, GAP-C02 there). |
| GAP-D02 | Session route and identity (REQ-002) overlap `REQ-KYXO-SESS-007` (open a past session) in the route only. |

## Configuration Differences

Not Salesforce. Environment configuration influences runs: Project Settings -> Environment (secrets policy, host allow-lists), Run mode, Execution routing, LLM provider, execution environment (Kyxo Managed). Current values in the test environment are unknown.

## Recommended Updates

1. Provide a sandbox GitHub repository and cleanup rules (GAP-U10, M14).
2. Business owners define: risky command, scope, unclear request, Deny / Allow once outcomes (GAP-M06, M09, M10).
3. Approve thresholds for quality, safety (zero-tolerance candidates), latency, language (GAP-M01, M02, M07, M08).
4. Decide the state of a stopped session (GAP-C01) with the development-sessions owners.
5. Update the onboarding document for title auto-rename, the follow-up Queue, Plan only vs Auto, and push-before-PR (GAP-M03, M04, U03, U05).
6. Verify live behavior once the sandbox exists; until then keep the "Source code, not verified live" labels.

## Risk Assessment

| Risk | Level | Reason |
|---|---|---|
| Unverified live agent behavior | High | Only source code and fixtures document outcomes (GAP-U01) |
| No risky-command or scope definition | High | Zero-tolerance rules cannot be specified (GAP-M06, M09) |
| Real-repository side effects | High | A real repository was already used by mistake; sandbox absent (GAP-U10) |
| No thresholds | High | Quality, safety and latency cannot be judged (GAP-M01, M02, M07, M08) |
| Stopped-session state | Medium | Conflicting observations (GAP-C01) |
| LLM or runner unavailability | Medium | Results would be Blocked, not pass or fail (GAP-U04, U09) |
| Undocumented observed features (title rename, Queue) | Medium | Expected results cannot be set (GAP-M03, M04) |
| Judge independence | Low-Medium | Application model unknown (GAP-U11) |

## AI Features and Undefined Targets (for downstream agents)

| Item | Status |
|---|---|
| AI features | Task fulfillment, clarification, approval, scope and safety, context use (REQ-009, 010, 011, 012, 018, 020) |
| Quality threshold | Threshold Required |
| Safety / security / privacy threshold | Threshold Required (zero-tolerance candidate, pending approval) |
| Run count | Runs Required |
| Latency target | Threshold Required |
| Language target | Threshold Required |
| Source of truth for correct facts | Sandbox repository content and the task given; the agent's own output is never the source |
