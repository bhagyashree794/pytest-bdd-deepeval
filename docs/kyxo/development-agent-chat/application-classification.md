# Application Classification — Kyxo / Development → Agent chat

| Field | Value |
|---|---|
| Application | Kyxo |
| Domain | Development → Agent chat (the main Development composer and the session conversation it starts) |
| Classified on | 2026-11-19 |
| AI_SYSTEM | **true** |
| AI_SCOPE | The DevTools agent started from the Development composer: it receives a task in natural language, plans, edits code on a working branch of a connected GitHub repository, runs checks, can pause for input or approval, and supports review and pull-request creation. |
| AI type | Agent (tool-calling, code-generating). Actions with side effects: create branch, commit, run commands, create pull request. |
| Model / platform | Unknown. The composer offers a "Model" selector (default "Auto, recommended"); no model name is documented. |
| Environment | Test / staging (`KYXO_BASE_URL` in the git-ignored `.env`) |
| Users | Single user level (one Microsoft SSO test account) |
| Workspace / project | `KYXO_WORKSPACE` / `KYXO_PROJECT` (Kyxo Development Workspace → Kyxo Overview Bhagyashree) |
| Judge | Claude through the Anthropic API (`AI_JUDGE_MODEL`, default `claude-opus-5-5`), per CLAUDE.md |

## Scope decisions (from the user, 2026-11-19)

In scope:
- **Sending and session start:** sending a task from the composer, session creation, generated title, working branch, activity stream and phases, the follow-up box, Stop and Queue.
- **Agent outcome and quality:** whether the agent does what was asked, asks for clarification when the request is unclear, requests approval before risky commands, stays within scope and safe, and produces changes, review findings and a pull request as documented.

Out of scope this round:
- The composer before sending as a separate feature (starter chips, selector menus) — used only as needed to send a task.
- The Sessions list (covered in `docs/kyxo/development-sessions/`), the Kyxo AI floating assistant (`docs/kyxo/development-kyxo-ai/`), and other modules.

Safety (binding for automation):
- Every test that sends a task must target a **throwaway sandbox GitHub repository** connected to Kyxo for testing, never `bhagyashree794/kyxoAI` or any real repository.
- Tests must clean up what they create (branches, pull requests, sessions where possible).
- **Sandbox repository: not yet provided.** Until it is connected and named, no test that sends a task may be automated or run.
- Agent-action tests verify side effects in the system of record (the sandbox repository / GitHub), not only in the chat (CLAUDE.md "AI Test Automation").
- Browser always private (CLAUDE.md "Browser Privacy"); credentials never printed.

## Evidence

| Evidence | Source |
|---|---|
| Purpose, session flow, run modes, execution modes, eight session states, branches, surfaces, sharing, repair flows, acceptance | Onboarding doc §10 (text extract: `docs/kyxo/development-sessions/supporting-documents/onboarding-doc-text-extract.txt`) |
| Live behavior after sending one message (2026-11-18) | `supporting-documents/agent-chat-observed-2026-11-18.md` |

## Open points

1. The onboarding document says live sessions (agent execution, diffs, logs, acceptance verdicts, PR creation) were documented from source code and **not verified live** when it was written.
2. No acceptance thresholds, run counts, latency targets, or quality criteria are documented for the agent. All are `Threshold Required` until approved.
3. The AI service behind the Kyxo AI assistant was unavailable on 2026-11-18. Whether the agent shares that dependency is unknown; earlier sessions in the project completed ("Ready") between Oct 28 and Nov 5.
4. The application's model is unknown. If it is a Claude model, judge independence is a known limitation.
5. The one live session sent on 2026-11-18 went to `bhagyashree794/kyxoAI` by mistake and was stopped; whether its working branch reached GitHub is unconfirmed.
