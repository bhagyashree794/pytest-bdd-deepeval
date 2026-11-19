# Application Classification — Kyxo / Development → Sessions list

| Field | Value |
|---|---|
| Application | Kyxo |
| Domain | Development → Sessions list |
| Classified on | 2026-11-19 |
| AI_SYSTEM | **false** for this domain (standard UI feature; no AI output is evaluated) |
| AI_SCOPE | None in this round. Kyxo is a hybrid application; its AI features (Kyxo AI assistant, Development agent composer) are covered in `docs/kyxo/development-kyxo-ai/` and are out of scope here. |
| Environment | Test / staging (URL in the git-ignored `.env` as `KYXO_BASE_URL`) |
| Users | Single user level (one Microsoft SSO test account) |
| Workspace / project | Kyxo Development Workspace → Default Space → Kyxo Overview Bhagyashree (`KYXO_WORKSPACE`, `KYXO_PROJECT`) |

## Scope decisions (from the user, 2026-11-19)

- Kyxo AI testing is paused because the AI service is unavailable in this environment.
- In scope: the **Sessions list** in the Development tab — search, All / Mine / Shared tabs, Refresh, Today / Older grouping, status badges, Show archived, opening a past session to view it, and archive / unarchive from the list.
- Allowed changes: **reversible changes inside Kyxo only** (archive and unarchive a session, share and unshare, bind and unbind work items). Every change must be undone by the test.
- Not allowed: sending a task from the composer, starting or resuming an agent run, connecting repositories, or anything that reaches GitHub.
- The browser always runs in private (incognito) mode (CLAUDE.md "Browser Privacy").

## Evidence

| Evidence | Source |
|---|---|
| Sessions list: search, New Session, Show archived, Repositories; list filterable All / Mine / Shared; states Working, Needs input, Ready, Failed; Archived separate from status; sessions Private by default, Share dialog, 👥 N for shared, ⚠ Needs owner | Onboarding doc §10.1, §10.2, §10.3 |
| Live structure of the Sessions list | `supporting-documents/sessions-list-observed-2026-11-18.md` |

## Open points

1. The onboarding document describes most Sessions list behavior from source code, not from the running application. Observed behavior is evidence of current behavior only.
2. Tests cannot create sessions (that starts an agent run), so they depend on existing sessions in the project. Which sessions may be archived/unarchived or shared by tests must be agreed as test data.
3. Session "Define Task Scope and Objectives" was created accidentally during exploration on 2026-11-18 (see `docs/kyxo/development-kyxo-ai/application-classification.md`, open point 7).
