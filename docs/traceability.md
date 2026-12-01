# Traceability

Shared file for all applications. Each section is headed with Application / Domain. Update only your own section.

## Financial Demo / chat-assistant

Source status: no business-approved requirement document exists (G-001). All requirements are `Draft (derived)` from vendor and implementation files. Business Rule IDs are assigned by `business-rule-analyzer` (not yet run). Test Case IDs and Automation Scripts are assigned by downstream agents. "Application Evidence" means the app file or component, since this is not Salesforce.

| Requirement ID | Business Rule | Feature | Application Evidence | Future Test Case | Automation Script |
|---|---|---|---|---|---|
| REQ-FD-001 | Pending (business-rule-analyzer) | F-01 | domain.yml `utter_greet`, rules.yml "greet" | Pending (test-case-design) | tests/features/financial_demo/conversation_basics.feature (1 TC) |
| REQ-FD-002 | Pending | F-01 | domain.yml `utter_help`, rules.yml "help" | Pending | tests/features/financial_demo/conversation_basics.feature (1 TC) |
| REQ-FD-003 | Pending | F-01 | domain.yml `utter_goodbye`, rules.yml | Pending | tests/features/financial_demo/conversation_basics.feature (1 TC) |
| REQ-FD-004 | Pending | F-01 | domain.yml `utter_noworries`, rules.yml | Pending | tests/features/financial_demo/conversation_basics.feature (1 TC) |
| REQ-FD-005 | Pending | F-01 | domain.yml `utter_bot`, rules.yml "Confirm that the bot is not a human" | Pending | tests/features/financial_demo/conversation_basics.feature (1 TC) |
| REQ-FD-006 | Pending | F-02 | config.yml FallbackClassifier 0.7, rules.yml nlu_fallback | Pending | tests/features/financial_demo/conversation_basics.feature (1 TC) |
| REQ-FD-007 | Pending | F-02 | domain.yml `utter_out_of_scope`, nlu.yml out_of_scope | Pending | tests/features/financial_demo/conversation_basics.feature (2 TC) |
| REQ-FD-008 | Pending | F-02 | config.yml RulePolicy core fallback 0.4 | Pending | Not automated (blocked, see docs/rtm.xlsx Gaps) |
| REQ-FD-009 | Pending | F-03 | actions.py `ActionShowBalance`, profile_db.py | Pending | tests/features/financial_demo/account_information.feature (3 TC) |
| REQ-FD-010 | Pending | F-03 | actions.py `ActionShowBalance` (credit branch) | Pending | tests/features/financial_demo/account_information.feature (3 TC) |
| REQ-FD-011 | Pending | F-04 | actions.py `ActionShowRecipients` | Pending | tests/features/financial_demo/account_information.feature (1 TC) |
| REQ-FD-012 | Pending | F-05 | domain.yml `utter_transfer_charge` | Pending | tests/features/financial_demo/account_information.feature (1 TC) |
| REQ-FD-013 | Pending | F-06 | domain.yml transfer_money_form, rules.yml | Pending | tests/features/financial_demo/money_transfer.feature (1 TC) |
| REQ-FD-014 | Pending | F-06 | actions.py `validate_PERSON` | Pending | tests/features/financial_demo/money_transfer.feature (4 TC) |
| REQ-FD-015 | Pending | F-06 | actions.py `ValidateTransferMoneyForm.validate_amount_of_money` | Pending | tests/features/financial_demo/money_transfer.feature (4 TC) |
| REQ-FD-016 | Pending | F-06 | actions.py `ActionTransferMoney`, profile_db `transact` | Pending | tests/features/financial_demo/money_transfer.feature (4 TC) |
| REQ-FD-017 | Pending | F-07 | domain.yml cc_payment_form, rules.yml | Pending | tests/features/financial_demo/credit_card_payment.feature (2 TC) |
| REQ-FD-018 | Pending | F-07 | actions.py `validate_credit_card` | Pending | tests/features/financial_demo/credit_card_payment.feature (2 TC) |
| REQ-FD-019 | Pending | F-07 | actions.py `ValidatePayCCForm.validate_amount_of_money` | Pending | tests/features/financial_demo/credit_card_payment.feature (6 TC) |
| REQ-FD-020 | Pending | F-07 | actions.py `ValidatePayCCForm.validate_time` | Pending | tests/features/financial_demo/credit_card_payment.feature (3 TC) |
| REQ-FD-021 | Pending | F-07 | actions.py `ActionPayCC`, profile_db `pay_off_credit_card` | Pending | tests/features/financial_demo/credit_card_payment.feature, tests/features/financial_demo/money_transfer.feature (4 TC) |
| REQ-FD-022 | Pending | F-08 | actions.py `ActionTransactionSearch`, `validate_vendor_name` | Pending | tests/features/financial_demo/transaction_search.feature (8 TC) |
| REQ-FD-023 | Pending | F-08 | actions.py `ActionTransactionSearch` (deposit) | Pending | tests/features/financial_demo/transaction_search.feature (4 TC) |
| REQ-FD-024 | Pending | F-08 | domain.yml `utter_ask_transaction_search_form_search_type`, `validate_search_type` | Pending | Not automated (blocked, see docs/rtm.xlsx Gaps) |
| REQ-FD-025 | Pending | F-09 | custom_forms.py, custom_forms_config.yml | Pending | tests/features/financial_demo/form_failure_recovery.feature (8 TC) |
| REQ-FD-026 | Pending | F-10 | actions.py `ActionSwitchForms*`, stories_switch_from_*.yml | Pending | tests/features/financial_demo/form_interruptions.feature (6 TC) |
| REQ-FD-027 | Pending | F-10 | actions.py (UserUtteranceReverted, FollowupAction) | Pending | tests/features/financial_demo/form_interruptions.feature (3 TC) |
| REQ-FD-028 | Pending | F-11 | rules_handoff.yml, handoff.py `ActionHandoffOptions` | Pending | tests/features/financial_demo/human_handoff.feature (2 TC) |
| REQ-FD-029 | Pending | F-11 | handoff.py `ActionHandoff`, handoff_config.yml, chat.html | Pending | tests/features/financial_demo/human_handoff.feature (1 TC) |
| REQ-FD-030 | Pending | F-12 | profile_db.py `populate_profile_db`, `ActionSessionStart` | Pending | tests/features/financial_demo/customer_sessions.feature (1 TC) |
| REQ-FD-031 | Pending | F-12 | domain.yml session_config, endpoints.yml | Pending | tests/features/financial_demo/customer_sessions.feature (1 TC) |
| REQ-FD-032 | Pending | F-13 | chat.html | Pending | tests/features/financial_demo/chat_interface.feature (13 TC) |
| REQ-FD-033 | Pending | F-13 | config.yml language en, domain.yml responses | Pending | tests/features/financial_demo/account_information.feature (1 TC) |

### Business Rule and Test Case mapping (test-case-design, 2026-11-20)

Standard cases `TC-FD-001` to `TC-FD-131` in `docs/test-scenarios.md` (marker `@TC_FD_nnn`, feature tag `@app_financial_demo`). The table above keeps its original "Pending" cells; this table replaces them. Automation Script stays Pending (write-test). BR-IDs per `business-rule.md`. Cases marked CD assert the rule and are expected to fail until fixed. Not executed.

| Requirement ID | Business Rule | Test Cases |
|---|---|---|
| REQ-FD-001 | BR-012 | TC-FD-022 |
| REQ-FD-002 | BR-013 | TC-FD-023 |
| REQ-FD-003 | BR-014 | TC-FD-024 |
| REQ-FD-004 | BR-015 | TC-FD-025 |
| REQ-FD-005 | BR-016 | TC-FD-026 |
| REQ-FD-006 | BR-018 | TC-FD-029 |
| REQ-FD-007 | BR-019 | TC-FD-030, TC-FD-031 |
| REQ-FD-008 | BR-020 | TC-FD-032 (observe only, PD-7) |
| REQ-FD-009 | BR-021 | TC-FD-033 to TC-FD-037 |
| REQ-FD-010 | BR-022 | TC-FD-038 to TC-FD-041 |
| REQ-FD-011 | BR-023 | TC-FD-042, TC-FD-043 |
| REQ-FD-012 | BR-024 | TC-FD-044, TC-FD-045 (PD-1) |
| REQ-FD-013 | BR-026, BR-044 | TC-FD-049 to TC-FD-051 |
| REQ-FD-014 | BR-027 | TC-FD-052 to TC-FD-055 |
| REQ-FD-015 | BR-028 | TC-FD-056 to TC-FD-062 |
| REQ-FD-016 | BR-029, BR-041 | TC-FD-063 to TC-FD-067 |
| REQ-FD-017 | BR-030, BR-044 | TC-FD-068, TC-FD-069 |
| REQ-FD-018 | BR-031 | TC-FD-070, TC-FD-071 |
| REQ-FD-019 | BR-032 | TC-FD-072 to TC-FD-079 |
| REQ-FD-020 | BR-033 | TC-FD-080 to TC-FD-083 |
| REQ-FD-021 | BR-034, BR-041 | TC-FD-066, TC-FD-067, TC-FD-069, TC-FD-084 to TC-FD-088 |
| REQ-FD-022 | BR-035, BR-037, BR-038, BR-040 | TC-FD-089, TC-FD-091, TC-FD-093 to TC-FD-097, TC-FD-099, TC-FD-101 to TC-FD-103 |
| REQ-FD-023 | BR-035, BR-038, BR-040 | TC-FD-090, TC-FD-095 to TC-FD-097, TC-FD-100 |
| REQ-FD-024 | BR-036 | TC-FD-092 (PD-9) |
| REQ-FD-025 | BR-042, BR-043 | TC-FD-104 to TC-FD-111 |
| REQ-FD-026 | BR-045, BR-046, BR-047 | TC-FD-112 to TC-FD-117 |
| REQ-FD-027 | BR-025 | TC-FD-046 to TC-FD-048 |
| REQ-FD-028 | BR-048, BR-049 | TC-FD-118 to TC-FD-120 |
| REQ-FD-029 | BR-050 | TC-FD-121, TC-FD-122 (PD-3) |
| REQ-FD-030 | BR-052, BR-054 | TC-FD-124, TC-FD-127, TC-FD-128 |
| REQ-FD-031 | BR-055 | TC-FD-129 |
| REQ-FD-032 | BR-001 to BR-002, BR-004, BR-005, BR-007, BR-008, BR-011 | TC-FD-001 to TC-FD-004, TC-FD-008 to TC-FD-011, TC-FD-013 to TC-FD-017, TC-FD-020, TC-FD-021 |
| REQ-FD-033 | BR-056 | TC-FD-130, TC-FD-131 |

Rules with no REQ-FD ID in `business-rule.md` (REQ_ID left blank in the cases, mapping flagged): BR-003 (TC-FD-005 to 007), BR-006 (TC-FD-012), BR-009 (TC-FD-018), BR-010 (TC-FD-019), BR-017 (TC-FD-027, 028), BR-039 (TC-FD-098), BR-051 (TC-FD-123), BR-053 (TC-FD-125, 126).
Open gaps linked to this section: see `docs/financial-demo/chat-assistant/requirement-gap-analysis.md` (G-001 to G-039).

Live-check 2026-11-20 (evidence only, not approved behavior; `docs/financial-demo/chat-assistant/supporting-documents/live-check-observed-2026-11-20.md`). Gaps affecting each requirement, to be considered by downstream agents. All statuses remain Draft / Pending Approval.

| Requirement ID | Related gaps after live check | Live evidence reference |
|---|---|---|
| REQ-FD-006, 008 | G-009 | NLU fallback seen, core fallback not isolated |
| REQ-FD-009, 010 | G-038 | LO-05, LO-12 |
| REQ-FD-012 | G-013 | CF-07 |
| REQ-FD-013, 014 | G-038 | CF-02, LO-04, LO-10 |
| REQ-FD-015 | G-014, G-032, G-033, G-034 | LO-01, LO-02, BG-H6 |
| REQ-FD-016 | G-014, G-013 | CF-07 |
| REQ-FD-017, 019, 020 | G-036, G-037, G-038 | CF-02, CF-10 / BG-H7, LO-03, LO-06, LO-07 |
| REQ-FD-021 | G-015, G-037 | CF-06, LO-03 |
| REQ-FD-022, 023, 024 | G-021, G-036 | BG-H5, LO-11 |
| REQ-FD-027 | G-016, G-039 | LO-08, LO-09 |
| REQ-FD-028, 029 | G-017, G-019 | CF-09 |
| REQ-FD-030 | G-006, G-023, G-035 | LO-13, tracker readable without a token |
| REQ-FD-032 | G-036 | "(The bot didn't reply to that.)" with status Online |
| REQ-FD-033 | G-026 (corrected: `utter_ok` is used) | CF-01 |
