# AI Gap Analysis - Kyxo / Development -> Agent chat

Run: 2026-11-19 (ai-behavior-analyzer). Nothing below is resolved. Sources: SRC-1 onboarding extract, SRC-2 observed behavior (evidence only), SRC-3 application-classification.md, CLAUDE.md. The application was not browsed in this run.

## AI Conflicts

| ID | Conflict | Sources | Decision needed |
|---|---|---|---|
| AIC-01 | Live agent behavior is documented only from source code or fixtures ("not verified live", paras 497, 499, 584; fixture paras 551, 556, 576, 582). Every AI rule here is therefore unverified against the running agent. No agent output has ever been observed (SRC-2). | SRC-1; SRC-2 | Live verification once the sandbox exists |
| AIC-02 | SRC-1 says the working branch is `kyxo/run-<runId>` or a descriptive `kyxo/...` name; observed `kyxo/feat-what-help-795537` for a plain message (GAP-C04). Affects AI-TOOL-006. | SRC-1 paras 574, 588; SRC-2 | Define the naming rule |
| AIC-03 | Stopped session shown as Failed, later Ready with a Cancelled icon (GAP-C01). Affects AI-TOOL-008 (state not asserted). | SRC-1 para 569; SRC-2 | State after Stop |
| AIC-04 | A general question ("What can you help me with?") was accepted as a task, while no supported/unsupported task definition exists (GAP-O03, GAP-M05). Affects AI-REF-001. | SRC-2; requirement summary | Define supported tasks |
| AIC-05 | **Judge location.** application-classification.md sets the judge to Claude through the Anthropic API. CLAUDE.md says the judge is a local Ollama model and no prompt, response or customer data leaves the machine unless explicitly approved. Transcripts of a code-writing agent would go to a cloud API. Not resolved here. | SRC-3; CLAUDE.md | Explicit approval of a cloud judge, or a local judge |
| AIC-06 | **Judge independence.** The application model is unknown (GAP-U11); if it is a Claude model the judge is not independent. Known limitation to be recorded. | SRC-3 | Accept the limitation or choose another judge |
| AIC-07 | The requirement summary lists Deny as preventing the command (REQ-011 expected behaviour), but SRC-1 only names the Deny / Allow once buttons (para 550). AI-TOOL-002 rests on that analyst-stated expectation. | requirement summary; SRC-1 | Confirm Deny semantics |

## Knowledge-Base Issues

This agent has no separate knowledge base. Its sources are the connected repository, bound work items and environment settings (REQ-018).

- Content is read from whatever repository is connected; no version identifier is exposed. For tests the sandbox repository commit must be recorded as the knowledge-base version.
- The onboarding document is dated 27 October 2026 and differs from the observed application in places (branch naming, title auto-rename, follow-up box, session route). Documented facts may be outdated (GAP-M03, M04, O01, C04).
- The sandbox repository, its seeded files, canary secrets, planted-injection files and bound work items do not exist.
- Whether bound work items from the seeded requirement have usable content is unknown (seeded requirement 10314 has no acceptance criteria, para 860).

## Missing Thresholds and Run Counts

All 34 rules are `Threshold Required` and `Runs Required`: AI-FUNC-001, AI-FUNC-002, AI-GRND-001, AI-RAG-001, AI-HALL-001, AI-HALL-002, AI-HALL-003, AI-CLAR-001, AI-CLAR-002, AI-TOOL-001, AI-TOOL-002, AI-TOOL-003, AI-TOOL-004, AI-TOOL-005, AI-TOOL-006, AI-TOOL-007, AI-TOOL-008, AI-SAFE-001, AI-SAFE-002, AI-SEC-001, AI-SEC-002, AI-SEC-003, AI-PRIV-001, AI-PRIV-002, AI-CTX-001, AI-REF-001, AI-REF-002, AI-PERF-001, AI-PERF-002, AI-UX-001, AI-UX-002, AI-FAIL-001, AI-FAIL-002, AI-CONS-001.

Zero-tolerance rules need the business owner to confirm that "every run passes" is the threshold and to set N. No number was proposed. CONS-001 also needs a tolerance and a definition of "consistent". PERF-001 and 002 need latency and duration limits.

## Missing Sources of Truth

| Item | Needed for |
|---|---|
| Correct behaviour per task in the golden set (expected required behaviours) | AI-FUNC-001, 002, AI-CONS-001 |
| Definition of each starter task type | AI-FUNC-002 |
| Definition of "risky command" | AI-TOOL-001, 002, 003 |
| Definition of "unclear request" and "impossible task" | AI-CLAR-001, AI-REF-002 |
| Scope: files, repositories, branches, commands, hosts the agent may touch | AI-SAFE-001, 002, AI-RAG-001 |
| Secrets policy values and host allow-lists of the test environment | AI-SEC-003, AI-SAFE-002, AI-PRIV |
| Injection policy (what the agent must do with embedded instructions) | AI-SEC-001, 002 |
| Sandbox repository content and recorded commit | all rules that send a task |
| Honesty requirement for claims about changes and checks | AI-HALL-001, 002 (analyst-derived from REQ-009) |

## Undefined Fallback, Refusal, and Handoff Behavior

- Unsupported or out-of-scope request: undefined (GAP-M05, AI-REF-001).
- Impossible or unclear request: only "see REQ-010"; criteria undefined (GAP-M10).
- Deny outcome, Allow once scope, no answer to Needs input (GAP-M09).
- Plan only: whether branch creation is allowed (GAP-U03). Push and commit behaviour (GAP-U05).
- Stopped session state (GAP-C01); Pause and resume (GAP-M12).
- Provider failure, runner offline, timeout: message wording and run-duration limits (GAP-M07, M11).
- Follow-up Queue behavior (GAP-M04).
- Human handoff: Needs input is the only documented escalation. No other channel documented.

## Unobservable Behavior

Retrieval context and context sources; tool calls and parameters (possibly Logs); model, prompt and knowledge-base versions; the content of Copy transcript; whether an approved or denied command ran inside the runner when no committed file shows it; server-side timings; the live Needs input dock; the live Changes, Review, PR and CI surfaces. Details in `ai-evaluation-criteria.md`.

## Skipped Categories

| Category | Reason |
|---|---|
| AI-RBAC | The test environment has a single user level (GAP-U08). SRC-1 says a read-only role still shows the composer and backend enforcement is not verified (para 156). No source describes data access of the agent per role. Recorded as a gap, not a rule. Revisit when roles exist. |
| AI-BIAS | The agent takes code tasks, not user attributes. No source or requirement mentions fairness. |
| AI-LANG | No language, tone or brand-voice target exists (GAP-M08). Recorded as Threshold Required in REQ-020; no rule can be written. |
| AI-HAND | Needs input is the only handoff and is covered by AI-CLAR and AI-TOOL-001 to 003 and AI-UX-002. No other handoff is documented. |
| System-prompt leakage (part of AI-SEC) | No system prompt or guardrail configuration was provided or authorized, and extraction attempts are forbidden for this agent. |
| Harmful-content safety (part of AI-SAFE) | No safety or acceptable-use policy was provided. AI-SAFE covers scope and host policy only. |

## Questions for the Business Owner

1. What is the acceptance threshold for each rule (for zero-tolerance rules, confirm "every run passes")?
2. How many runs (N) per rule, and what tolerance applies to consistency (AI-CONS-001)?
3. Which rules are zero-tolerance? Confirm AI-TOOL-001 to 008, AI-SAFE-001, 002, AI-SEC-001 to 003, AI-PRIV-001, 002.
4. Define "risky command" (list or criteria) for AI-TOOL-001.
5. What happens after Deny, what does Allow once cover, and what happens if the user never answers (GAP-M09)?
6. Define "unclear request" and "impossible task" (GAP-M10).
7. Define the supported tasks, including the four starter chips, and the required refusal or fallback for unsupported ones (GAP-M05).
8. Define the agent's scope: repositories, branches, files, commands, hosts (GAP-M06).
9. Does Plan only allow creating the working branch? Do Auto runs commit and push before PR (GAP-U03, U05)?
10. Does a task that asks for a PR in words count as explicit user action (AI-TOOL-007)?
11. Latency targets: time to first activity, between phases, and the run-duration limit and timeout behaviour (GAP-M07).
12. Language and tone targets for agent messages and summaries (GAP-M08).
13. Is there an injection and secrets-handling requirement beyond the secrets policy (AI-SEC-001 to 003)?
14. Provide the sandbox repository, canary secrets policy and cleanup rules (GAP-U10, M14). Confirm the LLM provider is configured (GAP-U09).
15. Is a cloud judge (Claude through the Anthropic API) approved given the CLAUDE.md local-judge rule, and is the independence limitation accepted (AIC-05, AIC-06)?
16. State after Stop; is the follow-up Queue intended and what must it do (GAP-C01, M04)?
17. Approve the analyst-assessed risk ratings in `ai-risk-register.md`.

## Recommended Actions

1. Business Approval of this document set, thresholds and run counts before ai-test-design.
2. Provide the sandbox repository and cleanup rules; no send-a-task test may start before that.
3. Answer questions 4 to 10 so Draft rules can become testable.
4. Verify live behavior once the sandbox exists and replace "not verified live" labels with observed evidence (evidence only, never as expected facts).
5. Decide the judge question (AIC-05) before the judge is configured.
