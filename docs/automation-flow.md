# Automation Flow

Shared file for all applications. Each section is headed with Application / Domain.

## Financial Demo / chat-assistant

Written by write-test on 2026-11-20. Standard (non-AI) cases only: the AI cases are not automated because their thresholds and run counts are not approved (`business-approval.md`). Feature tag `@app_financial_demo` selects the private browser context (`tests/fixtures/context.py`).

### Flow

```
Business Rule (BR-001 to BR-056, docs/financial-demo/chat-assistant/business-rule.md)
        ↓
Scenario (tests/features/financial_demo/*.feature, tags @TC_FD_nnn @BR_nnn @REQ_FD_nnn)
        ↓
User Action (step definition → FinancialAssistantChatPage, or FinancialAssistantBotApi for API cases)
        ↓
Validation (Rasa form validation actions: recipient, amount, card, date, vendor, time frame)
        ↓
Application Workflow (Rasa rules, stories and forms; form switching and continue questions)
        ↓
Backend Processing (action server actions.py; Duckling for amounts and dates)
        ↓
Database (sandbox profile.db: written by confirmed transfers and payments; never read or cleaned by the tests, E1)
        ↓
Expected UI (chat.html bubbles, buttons, notices, status, Send state)
        ↓
Assertions (Then steps: expect() on browser state; plain assert on the returned reply list
            against the approved reply templates)
```

### Data and state

- The sender's mock data is random. Steps read it first ("the customer has noted their bank balance / known recipients / credit card balances") and choose recipients, cards and amounts from it. A whole-dollar amount below the balance (at most $25) is used; cards are chosen by lowest balance.
- Static inputs come from `docs/testdata.xlsx`: sheet `FinancialDemo` (one row per TC ID, read through the scenario's `@TC_` tag by the `fd_testdata` fixture) and sheet `FinancialDemoText` (customer phrasings, approved reply templates and chat labels, read by `fd_texts`). Built by `scripts/build_testdata.py`.
- State between steps lives in the function-scoped `chat_state` fixture (no module globals).
- Reply checks render the approved template with the values the scenario knows; placeholders with unknown values match any text.
- A response is complete when the webhook response has arrived and Send is enabled again (the page keeps it disabled until the last reply is shown). No fixed waits.
- Network conditions for BR-001 and BR-007 to BR-010 are induced with `page.route` (hold, abort, HTTP 500, empty list, custom-only reply).
- API cases (TC-FD-121, 123, 127, 129) post to `/webhooks/rest/webhook` with Playwright's APIRequestContext and synthetic senders `qa-probe-<hex>`.

### Feature map

| Feature file | Business rules | Test cases | Step modules |
|---|---|---|---|
| chat_interface.feature | BR-001 to BR-011 | TC-FD-001 to 009, 011 to 016, 018 to 021 | chat_ui, common |
| conversation_basics.feature | BR-012 to BR-019 | TC-FD-022 to 027, 029 to 031 | common, account |
| account_information.feature | BR-021 to BR-024, BR-053, BR-056 | TC-FD-033, 035, 037 to 040, 042, 044, 125, 130 | account, transfer, common |
| money_transfer.feature | BR-026 to BR-029, BR-041, BR-044 | TC-FD-049, 052 to 059, 063 to 066 | transfer, common |
| credit_card_payment.feature | BR-030 to BR-034, BR-044 | TC-FD-068 to 072, 074 to 077, 079 to 082, 084, 087 | payment, transfer, common |
| transaction_search.feature | BR-035, BR-037 to BR-040, BR-044 | TC-FD-089, 090, 093 to 098, 101, 102 | search, common |
| form_failure_recovery.feature | BR-042, BR-043 | TC-FD-104 to 111 | transfer, account, search, common |
| form_interruptions.feature | BR-025, BR-045 to BR-047 | TC-FD-046 to 048, 112 to 117 | interruption, transfer, payment, search, common |
| human_handoff.feature | BR-048 to BR-051 | TC-FD-118, 120, 121, 123 | api, common |
| customer_sessions.feature | BR-054, BR-055 | TC-FD-127, 129 | api |

Step modules are `tests/steps/financial_demo_<name>_steps.py`. Page objects: `tests/pages/financial_demo/chat_page.py` (`FinancialAssistantChatPage`) and `tests/pages/financial_demo/bot_api.py` (`FinancialAssistantBotApi`). Bindings: `tests/test_<feature>.py`.

Not automated (reasons in `docs/rtm.xlsx`, Gaps sheet): open business decisions PD-1 to PD-9, environment decision E1 (profile.db access), the unauthorized sandbox configuration change (TC-FD-119) and the security probe needing authorized design (TC-FD-128).