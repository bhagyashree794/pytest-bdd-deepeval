# Business Rule Matrix - Kyxo / Development -> Sessions list

Date: 2026-11-19. Rule IDs are local (`BR-KYXO-SESS-nnn`). No `AI-RULES` section (AI_SYSTEM = false). Status for every rule: Approved (2026-11-19, business-approval.md). Coverage: no test cases exist yet (test design not started).

| Rule ID | Requirement | Feature | Priority | Automation Layer | Risk | Confidence | Status | Coverage | Testability note |
|---|---|---|---|---|---|---|---|---|---|
| BR-KYXO-SESS-001 | REQ-001 | List controls present | High | UI | Low | Documented | Approved | None | Testable |
| BR-KYXO-SESS-002 | REQ-001 | Many independent sessions | Medium | UI | Medium | Source-code-only | Approved | None | Limited by data |
| BR-KYXO-SESS-003 | REQ-002 | Working state | High | Manual | High | Source-code-only | Approved | None | Manual; not producible here |
| BR-KYXO-SESS-004 | REQ-002 | Needs input state | High | Manual | High | Source-code-only | Approved | None | Manual; not producible here |
| BR-KYXO-SESS-005 | REQ-002 | Ready state | High | UI | High | Source-code-only | Approved | None | Blocked by GAP-C01 wording |
| BR-KYXO-SESS-006 | REQ-002 | Failed state | High | UI | High | Source-code-only | Approved | None | Partly testable; GAP-E05 |
| BR-KYXO-SESS-007 | REQ-008, 009 | Archived separate from status | High | UI (reversible) | High | Source-code-only | Approved | None | Only session "Define Task Scope and Objectives"; restore required |
| BR-KYXO-SESS-008 | REQ-003 | All / Mine / Shared filter | Medium | UI | Medium | Source-code-only | Approved | None | Limited (single user) |
| BR-KYXO-SESS-009 | REQ-010 | Private by default | Medium | UI | Medium | Source-code-only | Approved | None | Testable on existing data |
| BR-KYXO-SESS-010 | REQ-010 | 👥 N shared indicator | Medium | UI | Medium | Source-code-only | Approved | None | Blocked by GAP-C03 wording |
| BR-KYXO-SESS-011 | REQ-010 | ⚠ Needs owner | Low | Manual | Medium | Source-code-only | Approved | None | Manual; not producible here |
| BR-KYXO-SESS-012 | REQ-007 | Open a session (view only) | High | UI | Low | Documented (general) | Approved | None | Testable |
| BR-KYXO-SESS-013 | REQ-004 | Search by title | Medium | UI | Medium | Business decision | Approved | None | Testable |
| BR-KYXO-SESS-014 | REQ-005 | Refresh list | Low | UI | Low | Business decision | Approved | None | Testable |
| BR-KYXO-SESS-015 | REQ-006 | Today / Older grouping | Low | UI | Low | Business decision | Approved | None | Testable on existing data |

## Requirement to rule coverage

| Requirement | Rules | Note |
|---|---|---|
| REQ-KYXO-SESS-001 | 001, 002 | |
| REQ-KYXO-SESS-002 | 003, 004, 005, 006 | |
| REQ-KYXO-SESS-003 | 008 | |
| REQ-KYXO-SESS-004 | 001, 013 | |
| REQ-KYXO-SESS-005 | 014 | |
| REQ-KYXO-SESS-006 | 015 | |
| REQ-KYXO-SESS-007 | 012 | |
| REQ-KYXO-SESS-008 | 007 (partial) | Archive action undocumented |
| REQ-KYXO-SESS-009 | 007 (partial) | Unarchive undocumented |
| REQ-KYXO-SESS-010 | 009, 010, 011 | |
