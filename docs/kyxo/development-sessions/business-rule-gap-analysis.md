# Business Rule Gap Analysis - Kyxo / Development -> Sessions list

Date: 2026-11-19. Carries forward `requirement-gap-analysis.md` (GAP-C, M, U, E). Nothing is resolved here except items marked resolved by business decision 2026-11-19 (see business-approval.md). Rule IDs are `BR-KYXO-SESS-nnn`.

## Resolved by business decision 2026-11-19

| Item | Resolution |
|---|---|
| OBS-01 Refresh; GAP-M07 (core behavior) | Closed by BR-KYXO-SESS-014 (reload without leaving the page). Loading indication, preserved search/tab and automatic refresh remain undecided. |
| OBS-02 Today / Older; GAP-M02 (grouping) | Closed by BR-KYXO-SESS-015. Sort order and the Today/Older boundary remain open. |
| OBS-04 Search; GAP-M01 (core behavior) | Closed by BR-KYXO-SESS-013 (title contains text; clear restores list). Case sensitivity, other fields, empty-result message and interaction with tabs/archived view remain unasserted. |
| Approval of BR-001 to 012 | Approved as intended behavior, including source-code-only rules (GAP-U01 to U06 accepted as intended). Differences found in testing are reported, not assumed correct. |
| GAP-E04 / GAP-E05 (archive test data) | Archive/unarchive tests may use only the session "Define Task Scope and Objectives"; it must be restored (unarchive) in a finalizer. No composer send, no agent run, no repository connect, no GitHub. Share/unshare only if reversible; none requested this round. |
| GAP-E01 / E02 (manual rules) | BR-003, 004, 011 are Manual (not producible here). Mine vs Shared limited to what one user observes. |

Additional resolution (test case approval, 2026-11-19): the gap "whether archived sessions leave the default list" is closed by the amendment to BR-KYXO-SESS-007 (business decision, see business-approval.md). Archive confirmation, undo and the unarchive control remain open.

## Still open (not decided in the approval)

State naming "Ready" vs observed "Completed ... Ready" (GAP-C01); whether a stopped session shows "Failed" (GAP-C02); sharing label format "N people" style vs "👥 N" (GAP-C03); archive confirmation and undo behavior (GAP-M03, M04, M14); sort order and Today/Older boundary (GAP-M02); Mine vs Shared definitions (GAP-M05); empty, error and loading states (GAP-M06). Under the approval, the documented behavior is the expected result; differences are reported.

## Conflicting Rules (carried forward, unresolved)

| ID | Conflict | Affected rules |
|---|---|---|
| GAP-C01 | Documented list states Working / Needs input / Ready / Failed vs observed row text "Completed ... Ready" and "Failed ... Failed". "Completed" is the document's detail-surface name. | 003-006 (mainly 005) |
| GAP-C02 | Failed covers FAILED / BLOCKED / CANCELLED / ROLLED_BACK; a user-stopped session was observed as "Failed". Intent not stated. | 006 |
| GAP-C03 | Documented "👥 N" and "⚠ Needs owner" vs observed "Shared with <project>" and "2 people"; Private rows show no list indicator. | 009, 010, 011 |
| GAP-C04 | Document names four list controls; observed UI has more (Refresh, tabs, collapse toggle, groups, per-row Archive). | 001 |

## Observed, not documented - needs business confirmation

Each is evidence only (SRC-2). None was turned into a rule.

| ID | Observed behavior | Requirement | Question |
|---|---|---|---|
| OBS-01 | "Refresh session list" button | 005 | Is this intended; what does it refresh? |
| OBS-02 | Today / Older groups, date like "Nov 5" | 006 | Required? Boundary, sort, date basis? |
| OBS-03 | Per-row "Archive session" button | 008 | Intended archive entry point? Confirmation, undo? |
| OBS-04 | Search box "Search..." (existence is documented; behavior is not) | 004 | Fields, matching, empty result? |
| OBS-05 | All tab selected by default | 003 | Required default? |
| OBS-06 | "Loading development tools..." spinner | 001 | Required loading state? |
| OBS-07 | Row content: status prefix, title, sharing, repository, date, state | 001 | What is the row content contract? |
| OBS-08 | Collapse sessions toggle | 001 | In scope? |
| OBS-09 | Title auto-changes from first message to a generated title within about 30 seconds | 001 | Intended? Out of scope? |
| OBS-10 | Stopped session shows Failed | 006 | See GAP-C02 |
| OBS-11 | Open-session header "Sharing: Private" button | 009 | Intended indicator location? |
| OBS-12 | Latest session listed in Today, older under Older (implied sort by recency) | 006 | Sort order |

## Missing Rules

Carried forward unchanged: GAP-M01 (search), M02 (sort, Today/Older boundary), M03 and M14 (archive confirmation/undo), M04 (Show archived, unarchive), M05 (Mine / Shared definitions), M06 (empty, error, loading states), M07 (refresh), M08 (row content), M09 (Can view / Can collaborate effects), M10 (open session details), M11 (meaning of N), M12 (non-functional targets), M13 (acceptance criteria for all ten requirements).

Rule-level consequences:

- No validation rules, approval process, notification or integration rule is documented for this feature. Confirm none is expected.
- REQ-005 and REQ-006 have no business rule. REQ-004 has only control existence (BR-001). REQ-008 and REQ-009 have only BR-007.
- BR-007: unarchive is not documented anywhere in SRC-1, yet SRC-3 allows archive/unarchive tests. The restore path is unconfirmed.

## Hidden / Unverified Rules (source-code-only, listed for business confirmation)

| Rule | Evidence label in SRC-1 | Related |
|---|---|---|
| BR-002 | para 590, 10.3 "not verified live" | GAP-U04 |
| BR-003 | para 544 "Source code. Not verified live." | GAP-U01 |
| BR-004 | para 549 harness fixture | GAP-U02 |
| BR-005 | paras 554, 592, 1083; mapping implied only | GAP-U05, U07 |
| BR-006 | para 569; only "no repository" refusal live | GAP-U03 |
| BR-007 | para 592 | GAP-U05 |
| BR-008 | para 590 | GAP-U04 |
| BR-009, 010, 011 | para 596 | GAP-U06, U09 |

Also: the document states live sessions were never exercised beyond creation (paras 497-499, 1241), so every state past creation is unverified by its authors (GAP-U08). SRC-2 covers one account on one day (GAP-U10).

Other analyst notes: duplicate state set across paras 544-569, 592, 1081 is consistent (no conflict). Deprecated rules: none identified. Configuration difference: the document's environment had no repository or LLM key, while the observed environment had sessions on `bhagyashree794/kyxoAI`.

## Testability Constraints (from classification)

| ID | Constraint | Rules affected |
|---|---|---|
| GAP-E01 | Single user level: Mine vs Shared, Needs owner, other users' counts likely untestable | 008, 010, 011 |
| GAP-E02 | Tests cannot create sessions; Working and Needs input cannot be produced | 002, 003, 004 |
| GAP-E03 | Data is date-relative and mutable; do not hardcode dates; Today group may be empty | 005, 006 |
| GAP-E04 | Archive/unarchive must be reversible and restored on every outcome | 007 |
| GAP-E05 | "Define Task Scope and Objectives" is not agreed seed data | 006, 007 |
| GAP-E06 | Share dialog out of scope; indicators checkable only on existing shared sessions | 009, 010 |

## Questions needing a business decision

1. Is the list state name "Ready" (document) or "Completed ... Ready" (observed)? Which is expected? (GAP-C01)
2. Should a user-stopped session show "Failed"? (GAP-C02)
3. Should sharing display "👥 N" / "⚠ Needs owner" (document) or "Shared with <project>" / "N people" (observed)? Should Private rows show an indicator? (GAP-C03)
4. Search: fields, matching, empty result, interaction with tabs and archived view.
5. Sort order and the Today / Older boundary; are Refresh and grouping required?
6. Archive: confirmation, undo, messages, which statuses may be archived; how is a session unarchived and where?
7. ~~Do archived sessions leave the default list?~~ Resolved by business decision 2026-11-19 (BR-KYXO-SESS-007): an archived session is not shown in the default list until unarchived.
8. Definitions of Mine and Shared; meaning of N.
9. Do the source-code-only rules (BR-002 to BR-011) reflect intended behavior, or must they be verified live first?
10. Which existing sessions may tests archive/unarchive or share/unshare (seed data)? Should the accidental session be excluded or deleted?
11. Will a multi-user setup be provided, or are Mine/Shared and Needs owner permanently manual?
12. Are empty, error and loading states, load time targets and acceptance criteria available?
13. Are there any validation, notification or integration rules for this list, or confirm none?

## Recommended Actions

1. Business owner answers the questions above and supplies acceptance criteria (GAP-M13).
2. Verify the source-code-only statements live, or formally accept them.
3. Agree seed sessions and a restore procedure for archive/unarchive.
4. Run read-only exploration of the unobserved items (SRC-2 "Not yet observed") and record it as evidence only.
5. Re-run business-rule-analyzer after answers arrive; promote observed behaviors (OBS-xx) to rules only with an approved source.

## Risk Assessment

| Area | Risk |
|---|---|
| State badges (003-006) | High: naming conflict, unverified mapping |
| Archive (007) | High: data change, undocumented behavior |
| Search (REQ-004) | High: no rules at all |
| Filter and sharing (008-011) | Medium: undefined, format conflict, single user |
| Grouping, refresh (REQ-005, 006) | Medium / Low: undocumented |
| Open session (012) | Low |

Business approval: **given 2026-11-19** (business-approval.md). test-case-design may start.
