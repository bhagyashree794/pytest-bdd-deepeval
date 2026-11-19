# Business Rule Gap Analysis - Kyxo / Development -> Agent chat (standard rules)

Sources: SRC-1 onboarding extract (para = line index), SRC-2 observed 2026-11-18 (evidence only), SRC-3 classification. Nothing here is resolved. Related: `requirement-gap-analysis.md` (GAP IDs reused), `docs/kyxo/development-sessions/business-rule-gap-analysis.md`.

## STANDARD-GAPS

### Conflicting rules (carried forward, unresolved)

| ID | Conflict | Rules | Decision needed |
|---|---|---|---|
| GAP-C01 | State of a stopped session: SRC-1 maps CANCELLED to the failure group and "Failed" (para 569); observed "Failed" (2026-11-18) then "Ready" with Cancelled icon (2026-11-19). Cross-reference development-sessions **GAP-C02**. | BR-008, 009, 012 | State to show inside the session and in the list after Stop |
| GAP-C02 | Send enablement: SRC-1 says repository chosen (para 521) and shows a code guard that also requires an instruction; SRC-2 saw Send disabled with an empty input. | BR-001 | Confirm both conditions as the rule |
| GAP-C03 | "Execution mode" (SRC-1) vs "Execution routing" (composer label). | BR-017 | Confirm same concept and name |
| GAP-C04 | Default branch `kyxo/run-<runId>` (SRC-1) vs observed `kyxo/feat-what-help-795537` for a plain message. SRC-1 says "descriptive kyxo/... name" without saying when. | BR-005, 006 | Define the naming rule |
| GAP-U05 | **Push-before-PR open question:** whether the working branch is pushed to GitHub before a PR is created, and whether Auto runs commit, is not documented. Whether the 2026-11-18 branch reached `bhagyashree794/kyxoAI` is unconfirmed. | BR-005, 014 | Document the push and commit behavior |

### Observed, not documented: needs business confirmation (not rules)

| ID | Observation (SRC-2 only) | Requirement |
|---|---|---|
| GAP-M03 | Title derived from the message, then auto-renamed ~30 s later ("Define Task Scope and Objectives") | REQ-003 |
| GAP-M04 | Follow-up box "Queue a follow-up...", Stop and Queue buttons, Model locked after start; the "queue (turn queue)" surface name (para 594) is the only source mention | REQ-006 |
| GAP-O01 | Session route `/development/sessions/<sessionId>` (para 496 documents only `/development`); session opens ~5 s after Send; header shows "Private"; Copy transcript and Refresh session controls | REQ-002 |
| GAP-O02 | Observed activity wording ("Dev session ... created.", "Assembling context...", "Initialized session") versus the documented phase names | REQ-005 |
| GAP-O03 | A general question ("What can you help me with?") was accepted as a task (see GAP-M05) | REQ-009 (AI) |

### Missing rules (not in any source; no rule written)

GAP-M05 supported and unsupported tasks; GAP-M06 scope and definition of "risky command"; GAP-M07 latency and run-duration limit; GAP-M09 Deny and Allow once outcomes, behavior on no answer; GAP-M10 "unclear" request definition; GAP-M11 error message wording; GAP-M12 Pause and resume; GAP-M13 concurrent sessions and chained branch workspaces (para 588); GAP-M14 cleanup, retention and deletion of branches, sessions and PRs (required before sandbox tests). Quality, safety, latency and language targets (GAP-M01, M02, M07, M08) go to ai-behavior-analyzer as Threshold Required.

### Hidden or unverified rules (labels preserved)

| Item | Rules | Label |
|---|---|---|
| Live agent behavior (phases, Stop, diffs, logs, PR) | BR-004 to 008, 013, 014 | Source code, not verified live (paras 499, 584) |
| Needs input dock, Completed state, PR strip | BR-010, 011, 015 | Component harness (fixture) |
| Plan only vs Auto effect; API and Cloud runner effect | BR-016, 017 | One sentence in SRC-1 (GAP-U03, U04) |
| Role boundaries: read-only role still shows the composer, enforcement not verified (para 156); single user level so untestable | none | GAP-U08 |
| Acceptance verdicts and "Ask Kyxo to fix" | BR-019 | Out of stated scope (GAP-U12) |
| Duplicate: session states vs BR-KYXO-SESS-002 | BR-009 | GAP-D01 |

### Configuration differences

Not Salesforce. Run mode, Execution routing, LLM provider, execution environment (Kyxo Managed) and Project Settings -> Environment influence runs; current test-environment values unknown (GAP-U04, U09).

### Questions for business decision

1. What state must a stopped session show in the session and in the list (GAP-C01)?
2. Is the working branch pushed to GitHub before PR, and do Auto runs commit (GAP-U05)?
3. What is the branch naming rule (GAP-C04)?
4. Are title auto-rename and the Queue follow-up intended behavior (GAP-M03, M04)?
5. Is Send enabled only with both repository and instruction (GAP-C02)?
6. Does Plan only block every write, including the branch (GAP-U03)?
7. Are the in-session Acceptance surface and "Ask Kyxo to fix" in scope (GAP-U12)?
8. Sandbox repository name, credentials and cleanup rules (GAP-U10, M14); is the LLM provider configured (GAP-U09)?
9. Definitions for "risky command", Deny and Allow once, and "unclear request" (feeds ai-behavior-analyzer).

### Recommended actions

Provide the sandbox repository; update the onboarding document for the observed-only behaviors; decide the questions above; verify live once the sandbox exists, keeping the "not verified live" labels until then.

### Risk assessment

| Risk | Level |
|---|---|
| Rules mostly Source-code-only or fixture; live behavior unverified | High |
| Real-repository side effects (a real repository was used by mistake) | High |
| Stopped-session state conflict | Medium |
| Push-before-PR and cleanup undefined | Medium |
| Runner or LLM unavailability (results Blocked) | Medium |

## AI-GAPS

<!-- AI-GAPS:BEGIN (generated by ai-behavior-analyzer, do not edit by hand) -->
Summary of `ai/ai-gap-analysis.md` (2026-11-19).

- Missing thresholds and run counts: all 34 AI rules are `Threshold Required` and `Runs Required`; consistency tolerance and latency limits also missing.
- Missing sources of truth: definitions of risky command, unclear and impossible request, supported tasks, agent scope; golden task expectations; secrets policy and allow-list values; sandbox repository (GAP-U10).
- Undefined fallback and refusal behavior: unsupported task, Deny and Allow once outcomes, no answer to Needs input, timeout and run-duration limit, Plan only branch creation, push before PR, follow-up Queue.
- Knowledge-base issues: no version identifier for repository content (use the sandbox commit); onboarding document dated 27 Oct 2026 differs from observation.
- Unobservable behavior: retrieval context, tool calls, model and prompt versions, Copy transcript content, runner-internal command effects, live approval dock and Changes / Review / PR surfaces.
- Conflicts: live behavior is source-code or fixture only (AIC-01); branch naming (AIC-02); stopped-session state (AIC-03); general question accepted as a task (AIC-04); cloud Claude judge vs the local-judge rule in CLAUDE.md (AIC-05); judge independence (AIC-06); Deny semantics stated only by the analyst (AIC-07).
- Skipped categories: AI-RBAC (single user level), AI-BIAS, AI-LANG, AI-HAND (covered by Needs input rules); system-prompt leakage and harmful-content policy have no source.
- Questions for the business owner: 17 listed in `ai/ai-gap-analysis.md`; first priority: thresholds and N, zero-tolerance confirmation, risky-command definition, Deny and Allow once semantics, sandbox repository, judge approval.
<!-- AI-GAPS:END -->
