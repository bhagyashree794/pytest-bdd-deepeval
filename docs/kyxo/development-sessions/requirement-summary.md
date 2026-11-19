# Requirement Summary - Kyxo / Development -> Sessions list

- Application: Kyxo
- Domain: Development -> Sessions list
- Date: 2026-11-19
- Prepared by: requirement-analyst
- Approval status: **Pending business review** (see checklist at the end)
- AI_SYSTEM: false for this domain (see `application-classification.md`)

## ID scheme note

The approved source document has **no requirement IDs**. The IDs `REQ-KYXO-SESS-nnn` below were **assigned by the analyst** for traceability only. They are not taken from any source and are not official.

## Sources

| Ref | Source | Status |
|---|---|---|
| SRC-1 | `docs/requirements/KYXO_CURRENT_STATE_FRONTEND_ONBOARDING.docx` (via `supporting-documents/onboarding-doc-text-extract.txt`; "para N" = extract paragraph index) | Only approved source. Sections 10.1, 10.2, 10.3, glossary, limitations. |
| SRC-2 | `supporting-documents/sessions-list-observed-2026-11-18.md` | Evidence of current behavior only. Not a requirement. |
| SRC-3 | `application-classification.md` | Scope and environment decisions |

`docs/GatherRequirement.md` does not exist. The live application was not browsed (Microsoft SSO, no credentials).

Evidence labels in SRC-1 that matter here: 10.1 (para 500) is "verified in the running app", but only for the landing page layout, which merely names "search, New Session, Show archived and Repositories" (para 502). The Working badge (10.2 row 2), the Failed list badge (row 7, except the "no repository" refusal) and all of 10.3 (paras 589-596) are **"from source code; not verified live"** (paras 499, 584).

## Executive Summary

The Sessions list is the left panel of the Development page. The approved document describes it very briefly: a list with search, New Session, Show archived and Repositories (para 502); filterable All / Mine / Shared (para 590); simplified states Working, Needs input, Ready, Failed, with Archived separate from status (paras 592, 1081-1083); sessions Private by default, with "👥 N" and "⚠ Needs owner" shown in the list (para 596). Almost all of this is documented from source code and not verified live. The observed live structure (SRC-2) shows additional behavior (Today / Older groups, per-row Archive button, Refresh, row text "Completed ... Ready") that the approved document does not mention. Many behaviors (search rules, sort order, archive confirmation, tab definitions, empty states) are undocumented and are recorded as gaps, not assumed.

## Application Overview

- Route: `/workspaces/:ws/projects/:p/development`; a session opens at `/.../development/sessions/:sessionId` (SRC-2)
- Page heading "Development"; left panel "Sessions"; right panel composer or selected session (SRC-2)
- Precondition: signed in through Microsoft SSO; project "Kyxo Overview Bhagyashree" (SRC-3)
- Test environment constraints: single user level; sessions cannot be created without starting an agent run; reversible Kyxo-only changes allowed (archive/unarchive, share/unshare) and must be undone (SRC-3)

## Feature List (normalized requirements)

Priority is the analyst's proposal for review, not taken from a source.

| ID | Feature | Description | Business Goal | Business Rule (as documented) | Expected Behaviour | Exception Behaviour | Dependencies | Priority | Source | Evidence | Automation Recommendation |
|---|---|---|---|---|---|---|---|---|---|---|---|
| REQ-KYXO-SESS-001 | Sessions list display | Left panel lists the project's sessions with a search box, New Session, Show archived, Repositories | Let users find and reuse past sessions | The list "holds many sessions across repositories"; "each session is independent" (para 590) | List renders after the page loads, one row per non-archived session | Not documented: empty list, load error | Existing sessions in project | High | SRC-1 paras 502, 590 (landing verified; content from source code) | SRC-2 structure table; "Loading development tools..." spinner | UI; depends on existing data |
| REQ-KYXO-SESS-002 | Session status states | Each row shows a simplified state: Working, Needs input, Ready, Failed | See at a glance what needs attention | Working = agent working; Needs input = agent paused for question/approval, user answers; Ready = review and PR; Failed covers FAILED, BLOCKED, CANCELLED, ROLLED_BACK (paras 544, 549, 569, 592, 1081-1083) | Row shows the mapped state | Not documented: unknown backend status | Backend status mapping | High | SRC-1 paras 544, 549, 569, 592, 1081-1083 (source code, not verified live) | SRC-2: observed "Completed ... Ready", "Failed ... Failed", transient "Working" | UI; only Ready and Failed observable from existing data; Working and Needs input cannot be created without an agent run |
| REQ-KYXO-SESS-003 | All / Mine / Shared filter | Tabs All, Mine, Shared filter the list | Narrow list by ownership/sharing | "can be filtered (All / Mine / Shared)" (para 590). Definitions not documented | Selecting a tab shows the matching sessions; All selected by default (observed) | Not documented | Ownership and sharing data; several users for Mine vs Shared | Medium | SRC-1 para 590 (source code) | SRC-2: tablist "Which sessions"; tab contents not observed | UI; limited by single user level |
| REQ-KYXO-SESS-004 | Search | Search box in the list | Find a session quickly | None documented | Not documented | Not documented | - | Medium | SRC-1 para 502 (existence only) | SRC-2: textbox "Search..."; results not observed | Behavior must be defined before test design |
| REQ-KYXO-SESS-005 | Refresh list | Refresh control reloads the list | Pick up changes | None documented | Not documented in SRC-1 | Not documented | - | Low | None in SRC-1 | SRC-2: button "Refresh session list" | UI; expected behavior to be confirmed |
| REQ-KYXO-SESS-006 | Today / Older grouping | Rows grouped under Today and Older | Orient by recency | None documented | Not documented in SRC-1 | Not documented | Session dates; sort order | Medium | None in SRC-1 | SRC-2: groups "Today", "Older"; date format "Nov 5" | UI; no rule beyond observation until approved |
| REQ-KYXO-SESS-007 | Open a past session | Selecting a row opens the session for viewing | Review earlier work | User "opens a session" (para 490); list-row behavior not documented | Session opens showing its title and header | Not documented | Existing session | High | SRC-1 para 490 (general) | SRC-2: session route, header elements | UI; view only, no run or resume |
| REQ-KYXO-SESS-008 | Archive from list | Per-row "Archive session" action | Declutter list | "Archived is separate from status" (para 592). Archive action not documented | Archived session leaves the default list | Not documented: confirmation, undo, failure | REQ-009 for recovery | High | SRC-1 para 592 (partial) | SRC-2: button "Archive session" per row; behavior not observed | UI; reversible change, must be undone by the test |
| REQ-KYXO-SESS-009 | Show archived / unarchive | "Show archived" reveals archived sessions; they can be unarchived | Recover archived work | "Show archived" exists (paras 502, 592). Unarchive not documented | Archived sessions are listed when enabled | Not documented | REQ-008 | High | SRC-1 paras 502, 592 (partial) | SRC-2: button "Show archived"; view not observed | UI; existence and location of unarchive must be confirmed |
| REQ-KYXO-SESS-010 | Sharing indicators in list | Row shows Private, Shared, 👥 N, ⚠ Needs owner | Show visibility and ownership risk | Private by default; list shows 👥 N for shared and ⚠ Needs owner when the owner is gone (para 596) | Indicator matches the session's sharing state | Not documented | Share dialog (out of scope); ownership data; DEVTOOLS_* flags | Medium | SRC-1 para 596 (source code) | SRC-2: "Shared with <project>", "2 people"; no indicator on private rows; open-session header shows "Private" | UI; Needs owner likely untestable (single user) |

## Business Process (list level)

1. User signs in (precondition) and opens Development.
2. Page loads; Sessions list appears (All tab, grouped Today / Older).
3. User optionally searches, switches tab, refreshes, or turns on Show archived.
4. User opens a session to view it, or archives it from the row (and unarchives to restore).
5. Needs input sessions await a user answer; Ready sessions await review/PR (para 1083). Those actions are outside this feature.

## Dependencies

- Existing sessions with varied states, dates and sharing (tests cannot create them without an agent run)
- Agreed test-data sessions allowed for archive/unarchive (SRC-3 open point 2)
- Backend status to list-state mapping (source code only)
- Sharing feature and `DEVTOOLS_*` flags for session sharing (para 1163)

## Actors

- Authenticated project user (single level in the test environment)
- Session owner, collaborator/viewer (Can view / Can collaborate, para 596); not distinguishable in this environment
- Administrator (sets runtime; out of scope)

## Risk Areas

- Almost all list behavior rests on source-code statements not verified live.
- Observed row text differs from documented state names (GAP-C01).
- Archive/unarchive modify data; a failed unarchive would leave test data altered.
- Working, Needs input, Needs owner and Mine-vs-Shared states cannot be produced safely.
- The accidental session "Define Task Scope and Objectives" (Failed) exists and is not agreed seed data.
- Observed data drifts (Today/Older shifts with the date).

## Open Questions

See `requirement-gap-analysis.md`. Main ones: search rules, sort order, Mine/Shared definitions, archive confirmation/undo, Completed vs Ready naming, which sessions tests may archive.

## Business Approval Checklist

- [ ] Features REQ-KYXO-SESS-001 to 010 correct and complete
- [ ] Business rules as recorded (to be normalized by business-rule-analyzer)
- [ ] Validation rules: none documented; confirm none expected
- [ ] Permissions: owner / collaborator / viewer effects on the list
- [ ] Approval process: not applicable; confirm
- [ ] Workflow: archive / unarchive, state mapping
- [ ] Error messages and empty states supplied
- [ ] Acceptance criteria supplied for undocumented items (search, sort, grouping, refresh)
- [ ] Test data sessions agreed

No downstream test design or automation should start until this is approved.
