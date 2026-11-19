# Automation Flow

Shared file for all applications. Each section is headed with Application / Domain.

## Kyxo / development-sessions

Automation: `tests/features/development/sessions_list.feature` (19 scenarios), bound by `tests/test_sessions_list.py`.
Steps: `tests/steps/common_steps.py`, `tests/steps/development_sessions_steps.py`.
Page objects: `tests/pages/login/kyxo_login_page.py`, `tests/pages/workspace/workspace_page.py`, `tests/pages/development/sessions_page.py`.
Data: `docs/testdata.xlsx` sheet `Sessions` (keyed by TC ID, built by `scripts/build_testdata.py`). RTM: `docs/rtm.xlsx` (built by `scripts/generate_rtm.py`).

```
Business Rule (BR-KYXO-SESS-nnn, approved 2026-11-19)
  -> Scenario (@TC_KYXO_SESS_nnn @BR_KYXO_SESS_nnn @REQ_KYXO_SESS_nnn, feature file)
  -> User action (step definition -> DevelopmentSessionsPage / WorkspacePage)
       sign-in once per pytest session (Microsoft SSO, private context, storage state in memory only)
       each scenario: new private context from that in-memory state, /workspaces,
       "Select Workspace & Project" if shown, Development link, wait for "Loading development tools" to hide
  -> Validation (list, search, tabs, refresh, grouping, session header; archive only for the approved session)
  -> Application workflow (Kyxo Development sessions list; no agent run, no composer, no GitHub)
  -> Expected UI (rows, state labels, headings, sharing indicator, archived view)
  -> Assertions (Then steps, expect(...))

Archive scenarios (TC-003, 008, 009, 010)
  fixture archive_test_session: restore first if found archived (warning) -> test
  -> finalizer on any outcome: reload, "Show archived", "Unarchive session" on the row, back to default list,
     verify the row is listed
  Only "Define Task Scope and Objectives" can be archived (guard in DevelopmentSessionsPage).
```
