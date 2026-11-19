# Application Classification — Kyxo / Development → Kyxo AI

| Field | Value |
|---|---|
| Application | Kyxo |
| Domain | Development → Kyxo AI (chatbot) |
| Classified on | 2026-11-18 |
| AI_SYSTEM | **true** |
| AI_SCOPE | **Kyxo AI**: the floating assistant opened with the "Ask Kyxo — open the AI assistant" button (`data-testid="ask-kyxo-launcher"`) while on the Development page. Sign-in is in scope as a standard (non-AI) feature. **Out of scope:** the Development agent composer ("Describe a task, bug, or feature…", repository/branch/run-mode selectors) and all other modules. |
| AI type | Chat (question and answer) |
| Model / platform | Unknown. Not stated in the requirement source or by the user. |
| Environment | Test / staging (URL in the git-ignored `.env` as `KYXO_BASE_URL`) |
| Users | Single user level (one test account) |
| Judge | Claude through the Anthropic API (`AI_JUDGE_MODEL`, default `claude-opus-5-5`), per CLAUDE.md |

## Scope decisions (from the user, 2026-11-18)

- Test sign-in (email + password through FusionAuth) and the Kyxo AI chatbot in the Development tab.
- Kyxo AI is a **question-and-answer chat only**. It does not change code, repositories, or data.
- **No repository or agent actions** are tested. Nothing that could create branches, commits, or pull requests is triggered.
- No role-based tests: the environment has a single user level.
- The browser always runs in private (incognito) mode (CLAUDE.md "Browser Privacy").
- The only requirement source is `docs/requirements/KYXO_CURRENT_STATE_FRONTEND_ONBOARDING.docx`. No acceptance thresholds or run counts are defined there; all are `Threshold Required` until the business approves them.

## Evidence

| Evidence | Source |
|---|---|
| Development module is the engineering workspace; route `/…/projects/:p/development`; an AI agent works from an instruction in a composer | Onboarding doc §10 (DevTools / Development) |
| An AI Assistant (`/assistant`) is a context-scoped chat; answers need an LLM provider and were not verified when the doc was written | Onboarding doc §11.3 |
| Sign-in page offers email + password (FusionAuth) plus Google, Microsoft and GitHub; only email + password was verified | Onboarding doc, Screenshot 1 |
| The chatbot is named "Kyxo AI", sits in the Development tab, and answers questions only | User statement, 2026-11-18 |

## Observed behavior (evidence of current behavior, not expected behavior)

Recorded 2026-11-18 from the user's own steps in a private browser (step log and screenshots kept outside the repository; credentials and auth tokens redacted).

| Area | Observation |
|---|---|
| Sign-in | Landing page "Sign in" → `/signin` → "Continue with Microsoft" → Microsoft email → Next → password → Sign in → "Stay signed in?" Yes → Kyxo `/auth/oauth/callback` → `/workspaces`. Email/password form on `/signin` returns 401 for this account (it is a Microsoft SSO account). |
| After sign-in | "Select Workspace & Project" dialog may open; a Cookie Preferences banner can appear late (Customize / Essential Only / Accept All). |
| Navigation | Sidebar "Development" link → `/workspaces/:ws/projects/:p/development`; page shows "Loading development tools…" before rendering. |
| Kyxo AI launcher | Floating round button, accessible name "Ask Kyxo — open the AI assistant", `data-testid="ask-kyxo-launcher"`; toggles to "Close Kyxo assistant" when open. |
| Kyxo AI panel | Header "Kyxo AI" with a green status dot; context chips "Development" and "Project Kyxo Overview Bhagyashree"; greeting "How can I help you today?"; suggestion buttons (e.g. "Help me write a requirement…"); textarea placeholder "Ask anything..."; send arrow; expand, minimize and close controls. |
| Sending | Typing in the textarea and pressing Enter sends the message; the user bubble shows a timestamp. |
| Response (2026-11-18 16:51) | **Error state:** "AI service is currently unavailable. Please try again." with a timestamp and a **Retry** button. No AI answer was produced. |
| Persistence | Closing and reopening the panel keeps the conversation (user message and error) visible. |

## Open points and conflicts

1. **Resolved: name and scope.** The onboarding document never names "Kyxo AI". Observation confirms Kyxo AI is the floating "Ask Kyxo" assistant, separate from the Development agent composer described in doc §10. The user confirmed it is Q&A only and makes no repository changes.
2. **Roles.** The document describes three roles (org owner, ORG_ADMIN, QA lead). The test environment has one user level, so role differences are not testable here.
3. **No approved thresholds.** Accuracy, safety, latency and consistency targets are undefined.
4. **Application model unknown.** If Kyxo AI also runs on a Claude model, judge independence is a known limitation.
5. **AI service unavailable.** On 2026-11-18 Kyxo AI answered with "AI service is currently unavailable." Consistent with doc §11.3 ("Answers need an LLM provider; not verified in the current environment"). Until the service is available, answer-quality, grounding, safety and consistency tests will report **Blocked (Environment)**; only UI, error-state and failure-mode behavior can be tested.
6. **Auth token in URL.** The OAuth callback passes a token in the URL query string (`/auth/oauth/callback?token=…`). Recorded as an observation for security review; not a confirmed defect.
7. **Agent composer run created during exploration.** An earlier exploration step sent "What can you help me with?" to the Development agent composer (wrong element). It created the session "Define Task Scope and Objectives" with working branch `kyxo/feat-what-help-795537`; the run was stopped. The user may want to archive that session and confirm no branch reached GitHub.
