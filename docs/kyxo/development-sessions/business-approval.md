# Business Approval — Kyxo / Development → Sessions list

| Field | Value |
|---|---|
| Approved by | Project owner (the user directing this QA work), in the Claude Code session |
| Date | 2026-11-19 |
| Status | **Approved** — test design may start |

## Approved artifacts

| Artifact | Decision |
|---|---|
| `requirement-summary.md` (REQ-KYXO-SESS-001 … 010) | Approved |
| `business-rule.md` BR-KYXO-SESS-001 … 012 | **Approved as intended behavior**, including the ten rules the onboarding document labels "from source code; not verified live". Where the live application differs, tests fail and the difference is reported (application defect or documentation issue to triage). Tests are not adjusted to match the application. |
| BR-KYXO-SESS-013 Search | **New rule, approved.** Typing text in the Sessions Search box shows only sessions whose title contains that text; clearing the box shows the full list again. Nothing is asserted about case sensitivity or other searched fields. Source: business decision 2026-11-19. |
| BR-KYXO-SESS-014 Refresh | **New rule, approved.** Clicking "Refresh session list" reloads the list without leaving the Development page. Source: business decision 2026-11-19. |
| BR-KYXO-SESS-015 Grouping | **New rule, approved.** Sessions are listed under "Today" and "Older" headings; a session created today is listed under "Today". Source: business decision 2026-11-19. |

## Test data and safety decisions

- Archive / unarchive tests may use **only** the session "Define Task Scope and Objectives" (status Failed, created accidentally on 2026-11-18). The test must restore it (unarchive) in a finalizer, whatever the test outcome.
- No test may send a task from the composer, start or resume an agent run, connect a repository, or reach GitHub.
- Share / unshare is permitted only as a reversible change that the test undoes; no share tests were requested this round.
- Single user level: BR-KYXO-SESS-003 (Working), 004 (Needs input) and 011 (Needs owner) cannot be produced in this environment and are **Manual**. Mine vs Shared contents are limited to what one user can observe.

## Test case approval (2026-11-19)

| Decision | Detail |
|---|---|
| BR-KYXO-SESS-007 amended | Added: "An archived session is not shown in the default (non-archived) list until it is unarchived." Approved, so TC-KYXO-SESS-009 is kept. |
| TC-KYXO-SESS-015 withdrawn | The "👥 N" shared-row label is not tested this round (expected N undocumented). The ID is retired, not reused. |
| Unarchive control | Undocumented. `write-test` must first identify it by opening "Show archived" (view only, nothing clicked inside). If it cannot be identified, the archive / unarchive tests (TC-003, 008, 009, 010) must not run, so the session is never left archived. |
| Test cases | TC-KYXO-SESS-001 … 024 approved for automation, except TC-015 (withdrawn) and the Manual cases TC-004, 005, 016, 024. |

## Open questions not decided in this approval

Kept in `business-rule-gap-analysis.md`: state naming ("Ready" vs observed "Completed … Ready"), whether a stopped session should show "Failed", sharing label format ("👥 N" vs observed "Shared with … / N people"), archive confirmation and undo behavior, sort order and the Today/Older boundary, Mine vs Shared definitions, empty / error / loading states. Under the approval above, the documented behavior is the expected result for these rules; any difference observed in testing is reported, not assumed correct.
