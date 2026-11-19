# Requirement Gap Analysis - Kyxo / Development -> Sessions list

Date: 2026-11-19. Requirement IDs are analyst-assigned (see requirement-summary.md). Nothing below is resolved; each item needs a business decision.

## Conflicting Rules

| ID | Conflict | Source A | Source B | Affects |
|---|---|---|---|---|
| GAP-C01 | Document says the list shows Working / Needs input / Ready / Failed. Observed rows carry a status prefix "Completed" or "Failed" plus a trailing state "Ready" or "Failed", e.g. "Completed ... Nov 5 Ready". "Completed" is not in the document's list-state set (the document uses "Completed" for the detail surface, paras 553-555, 1085). | SRC-1 paras 544-592, 1081 | SRC-2 rows table | REQ-002 |
| GAP-C02 | Failed covers FAILED, BLOCKED, CANCELLED, ROLLED_BACK (para 569). A session stopped by the user was observed as "Failed". Whether a stopped session should show "Failed" is not stated as intended. | SRC-1 para 569 | SRC-2 transient states | REQ-002 |
| GAP-C03 | Document describes sharing as "👥 N" and "⚠ Needs owner". Observed list text is "Shared with Kyxo Overview Bhagyashree" (project share) and "2 people". Private rows show no list indicator, while the document says Private (lock) is the default and the open-session header shows "Private". | SRC-1 para 596 | SRC-2 rows, header | REQ-010 |
| GAP-C04 | Document names the list controls as search, New Session, Show archived, Repositories (para 502). Observed list also has Refresh, All/Mine/Shared tabs (documented only in 10.3), a collapse toggle, Today/Older groups and a per-row Archive button, none of them in 10.1. | SRC-1 para 502 | SRC-2 structure | REQ-001, 005, 006, 008 |

## Missing Requirements

| ID | Missing | Affects |
|---|---|---|
| GAP-M01 | Search: fields searched (title, repository, state?), matching rules (case, partial), when it applies, interaction with tab and archived view, empty-result message, clear behavior | REQ-004 |
| GAP-M02 | Sort order within and across groups; Today/Older boundary (calendar day, timezone, created vs last-activity date) | REQ-006 |
| GAP-M03 | Archive: confirmation, undo, success/failure message, whether Working or Needs input sessions may be archived, who may archive, effect on shared sessions and on the open session | REQ-008 |
| GAP-M04 | Show archived: toggle vs separate view, how archived rows look, how to unarchive (action, location, label), whether archived sessions are searchable and filterable | REQ-009 |
| GAP-M05 | "Mine" and "Shared" definitions: Mine = created by me? Does Shared include sessions I shared, sessions shared with me, or both? Do project-wide shares count? | REQ-003 |
| GAP-M06 | Empty states (no sessions, no results, empty tab, empty archived) and error/loading states | REQ-001, 003, 004 |
| GAP-M07 | Refresh: what is refreshed, loading indication, preserved search/tab/selection; whether the list refreshes automatically while a session is Working (a title changed within about 30 seconds in observation) | REQ-005 |
| GAP-M08 | Row content contract: fields shown (title, repository, date, sharing, state), date format, truncation | REQ-001 |
| GAP-M09 | What Can view vs Can collaborate users see or can do in the list | REQ-010, 008 |
| GAP-M10 | Opening a session from the list: selected-row indication, URL, inaccessible or deleted session | REQ-007 |
| GAP-M11 | Meaning of N in "👥 N" (owner included? viewers and collaborators?) and whether a project-wide share shows a count | REQ-010 |
| GAP-M12 | Non-functional targets: list load time, maximum size, pagination or virtual scrolling | REQ-001 |
| GAP-M13 | Acceptance criteria for all ten requirements (none in source) | All |
| GAP-M14 | No documented archive confirmation or undo (see GAP-M03) and no documented sort order (see GAP-M02); listed again here because both were explicit review points | REQ-006, 008 |

## Hidden or Unverified Rules (documented only from source code)

| ID | Item | Evidence label in SRC-1 |
|---|---|---|
| GAP-U01 | Working badge and backend status chain QUEUED ... REVIEWING (para 544) | "Source code. Not verified live." |
| GAP-U02 | Needs input from AWAITING_APPROVAL (para 549) | Component harness fixture; not verified live |
| GAP-U03 | Failed from FAILED/BLOCKED/CANCELLED/ROLLED_BACK (para 569) | Only the "no repository" refusal verified live |
| GAP-U04 | All / Mine / Shared filter (para 590) | 10.3 "from source code; not verified live" (para 584) |
| GAP-U05 | List states and "Archived is separate from status" (para 592) | Same |
| GAP-U06 | Private default, Share dialog, 👥 N, ⚠ Needs owner (para 596) | Same |
| GAP-U07 | Ready is never defined as its own state; implied only by glossary "Ready: review and PR" (para 1083) and by observation | Glossary |
| GAP-U08 | The document says live sessions were never exercised beyond creation (paras 497-499, 1241), so every list state past creation is unverified by its authors | Limitations |
| GAP-U09 | `DEVTOOLS_*` flags control session sharing (para 1163); flag state in the test environment is unknown, so sharing indicators may not apply | Document |
| GAP-U10 | SRC-2 is one account, one day (2026-11-18). Not yet observed: search results, Mine/Shared contents, Show archived, archive/unarchive, Share dialog, Needs input, Needs owner, empty and error states | SRC-2 |

## Environment and Testability Constraints

| ID | Constraint | Effect |
|---|---|---|
| GAP-E01 | Single user level (one SSO account) | Mine vs Shared, Needs owner, Can view / Can collaborate, and 👥 N from other users are likely untestable. Mine may equal All. |
| GAP-E02 | Tests cannot create sessions (that starts an agent run, forbidden) | All tests depend on existing sessions. Working and Needs input cannot be produced or reliably observed. |
| GAP-E03 | Existing data is mutable and date-relative (Today vs Older, "Nov 5") | Expected values must not hardcode dates; the Today group may be empty. |
| GAP-E04 | Archive/unarchive changes real data | Must be reversible; tests need an agreed session and must restore it on every outcome. |
| GAP-E05 | Accidental session "Define Task Scope and Objectives" exists | Ineligible as seed data until agreed |
| GAP-E06 | Share dialog is out of scope | Indicators can be checked only against existing shared sessions (observed: two project-shared, two "2 people") |

## Duplicate / Deprecated / Configuration Differences

- Duplicate: the state set appears three times (paras 544-569, 592, 1081); names are consistent among them.
- Deprecated features: none identified.
- Configuration difference: the document's environment had no repository and no LLM key (para 497); the observed environment had sessions on repository `bhagyashree794/kyxoAI`. Different environments, so documented evidence is not directly comparable.

## Recommended Updates

1. Business owner to supply rules for GAP-M01 to M13 (search, sort, archive, unarchive, Mine/Shared, empty/error states, acceptance criteria).
2. Verify live, or formally accept, the source-code statements GAP-U01 to U06.
3. Decide the state naming: Completed vs Ready (GAP-C01).
4. Decide whether the sharing text and indicators should follow the document or the current UI (GAP-C03).
5. Agree test data: which sessions may be archived/unarchived, and whether Mine/Shared and Needs owner stay untested or get a multi-user setup.
6. Observe the unobserved items (SRC-2 "Not yet observed") with read-only exploration, recorded as evidence only.

## Risk Assessment

| Area | Risk | Rating |
|---|---|---|
| State badges (REQ-002) | Naming conflict and unverified mapping; wrong expected values likely | High |
| Archive / unarchive (REQ-008, 009) | Undocumented behavior with data modification | High |
| Search (REQ-004) | No rules at all | High |
| Mine / Shared (REQ-003) | Undefined and likely untestable with one user | Medium |
| Sharing indicators (REQ-010) | Format conflict; Needs owner untestable | Medium |
| Grouping / sort (REQ-006) | Undefined, date-dependent | Medium |
| Refresh, open session (REQ-005, 007) | Undocumented but low impact | Low |

Business approval: **not given**. Downstream agents must not start until the open items are reviewed.
