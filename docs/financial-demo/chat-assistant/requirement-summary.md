# Requirement Summary: Financial Demo / chat-assistant

Application: financial-demo (Rasa open-source Financial Services example bot)
Domain: chat-assistant
AI_SYSTEM: true (see `application-classification.md`). AI type: task-oriented chat with agent actions. No LLM, no RAG.
Prepared by: requirement-analyst. Date: 2026-11-20.
Approval status: **Approved (2026-11-20, see business-approval.md).** Baseline: the requirements below are derived from vendor and implementation material, and the derived set was accepted by the approver as the requirement baseline (answers G-001). Every requirement is marked `Approved (2026-11-20, see business-approval.md)`.

---

## 1. Executive Summary

The Financial Demo bot lets a user chat about a fictional bank profile: check bank and credit card balances, list known recipients, ask about transfer charges, transfer money, pay a credit card bill, search spending or deposits, and ask for a human. Understanding is done by a trained Rasa NLU pipeline (DIET intent and entity classifier, Duckling and spaCy entity extraction, FallbackClassifier at 0.7). Dialogue is managed by rules, memoization and TED, with form-driven flows. All replies are scripted templates in `domain.yml` or text built in custom actions. Account data is random mock data stored in a local SQLite `profile.db`, created per conversation (sender ID).

No business requirement document, user story, Jira, Confluence or acceptance criteria exist. The only sources are the README (vendor documentation), the Rasa configuration and training files, the action code, and the chat UI. They describe what the system is built to do. They do not prove what the business intends. All 33 requirements below are therefore candidate requirements that need business confirmation. The most important finding is the **missing approved requirement source**, followed by missing quality targets (NLU accuracy, latency, availability), undefined security and privacy expectations, and several places where documents and implementation disagree (see `requirement-gap-analysis.md`).

Live exploration was **not performed** in the first analysis pass. The requirement text below is read from files. A live check on 2026-11-20 (S-11, single runs) was added later and is recorded as evidence only in section 13 and as "Live-check" notes in the exception column. It does not change any expected behaviour and approves nothing. Where the bot differs from a draft requirement, the difference is recorded as a candidate defect or an open business decision (gaps G-013, G-015, G-017, G-032 to G-039).

## 2. Requirement Sources and Status

| Src ID | Source | Location | Type | Status | Used for |
|---|---|---|---|---|---|
| S-01 | Approved business requirement document | none | Business requirement | **Does not exist (gap G-001)** | n/a |
| S-02 | `README.md` | app folder | Vendor/implementation documentation | Unapproved, partly outdated (see G-018, G-019) | Skills list, handoff design, run instructions |
| S-03 | `domain.yml` | app folder | Implementation (intents, entities, slots, responses, forms) | Unapproved | Intents, scripted replies, form slots |
| S-04 | `config.yml` | app folder | Implementation (NLU pipeline, policies, thresholds) | Unapproved | Fallback thresholds 0.7 and 0.4, language en |
| S-05 | `data/nlu/nlu.yml`, `data/rules/*.yml`, `data/stories/*.yml` | app folder | Training data | Unapproved | Supported and out-of-scope intents, rules |
| S-06 | `actions/actions.py`, `custom_forms.py`, `handoff.py`, `profile_db.py`, `parsing.py`, `*_config.yml` | app folder | Implementation (custom actions, DB) | Unapproved | Validation, side effects, data source |
| S-07 | `endpoints.yml`, `credentials.yml` | app folder | Configuration | Unapproved | Action server 5056, REST channel, in-memory tracker store |
| S-08 | `chat.html` | app folder | Implementation (UI) | Unapproved | UI behavior, webhook, suggestions |
| S-09 | `chatroom_handoff.html` | app folder | Vendor demo UI for handoff | Unapproved, not the target UI | Handoff channel design reference only |
| S-10 | `tests/test_stories.yml` and other app tests | app folder | Vendor tests | Unapproved. Not read in this pass (gap G-031) | Reference only |
| S-11 | Live bot at http://localhost:5005 via chat.html | running | Observed behavior | Evidence only. Explored once on 2026-11-20 (single runs, about 35 synthetic senders): `supporting-documents/live-check-observed-2026-11-20.md`. Not approved behavior | Section 13 observations, gap analysis section 7 |
| S-12 | `application-classification.md` | docs/financial-demo/chat-assistant | QA classification | Project artifact | AI scope |

Excluded from analysis as instructed: `.venv`, `.rasa`.

## 3. Application Overview

| Element | Detail | Source |
|---|---|---|
| UI | `chat.html` opened by file URL. No login. Posts `{sender, message}` to `http://localhost:5005/webhooks/rest/webhook` (overridable with `?server=`) | S-08 |
| Channel | Rasa REST channel (`rest:` in credentials) | S-07 |
| NLU | WhitespaceTokenizer, RegexFeaturizer, LexicalSyntacticFeaturizer, CountVectors (word and char_wb), DIET (100 epochs), FallbackClassifier (0.7), Duckling (amount-of-money, time, number) on port 8000, SpacyNLP en_core_web_md, SpacyEntityExtractor (PERSON), EntitySynonymMapper | S-04 |
| Dialogue policies | AugmentedMemoization, TED (40 epochs), RulePolicy (core fallback 0.4, `action_default_fallback`) | S-04 |
| Action server | `http://localhost:5056/webhook` | S-07 |
| Data store | SQLite `profile.db` (env overridable). Mock profile per sender ID: bank account, 4 credit cards, 3 to 7 known recipients, random transactions with 3 vendors since 2019-01-01 | S-06 |
| Tracker store | Default in-memory (no tracker_store configured). Session never expires (`session_expiration_time: 0`) | S-03, S-07 |
| Language | English only (`language: en`) | S-04 |
| Intents (22 declared) | check_human, transfer_money, inform, pay_cc, greet, goodbye, affirm, deny, thankyou, ask_transfer_charge, search_transactions, check_balance, check_earnings, check_recipients, out_of_scope, session_start, restart, trigger_handoff, handoff, human_handoff, help, nlu_fallback. Of these, session_start, restart, trigger_handoff, handoff and nlu_fallback have no NLU training examples in the intent list read (system or payload driven) | S-03, S-05 |
| Entities | amount-of-money, credit_card, payment_date, vendor_name, time, PERSON, number, account_type, handoff_to, search_type | S-03 |
| Forms | cc_payment_form, transfer_money_form, transaction_search_form | S-03 |

## 4. Feature List

| Feature ID | Feature | Independent test scope |
|---|---|---|
| F-01 | Greeting, help, goodbye, thanks, bot identity | Intent to scripted reply |
| F-02 | Fallback and out-of-scope handling | Low confidence and unsupported topics |
| F-03 | Balance inquiry (bank and credit cards) | Read-only data lookup |
| F-04 | Known recipients list | Read-only data lookup |
| F-05 | Transfer charge information | FAQ reply |
| F-06 | Money transfer | Form, validation, confirmation, DB side effect |
| F-07 | Credit card payment | Form, validation, confirmation, DB side effect |
| F-08 | Transaction and earnings search | Form, validation, aggregation |
| F-09 | Form control (confirm, cancel, repeated validation failures) | Shared form behavior |
| F-10 | Form switching and interjected questions | Multi-turn context |
| F-11 | Human handoff | Handoff options and handoff payload |
| F-12 | Session and profile data isolation | Per-sender mock data |
| F-13 | Chat UI | Message exchange, buttons, status, errors |

## 5. Normalized Requirements

All requirements: Priority is **proposed** (the business has not assigned priorities). Status `Approved (2026-11-20, see business-approval.md)`. Automation recommendation values: UI, API (REST webhook), DB (side effect check), Manual. Source references use S-IDs above.

| Req ID | Feature | Description | Business Goal | Business Rule (as found) | Expected Behaviour | Exception Behaviour | Dependencies | Priority (proposed) | Source / Evidence | Automation Recommendation |
|---|---|---|---|---|---|---|---|---|---|---|
| REQ-FD-001 | F-01 | Greeting | Welcome the user and show what the bot can do | Intent `greet` triggers `utter_greet` then `utter_help` | Reply "Hi! I'm your Financial Assistant!" then the help text listing sample questions | Low NLU confidence follows REQ-FD-006 | NLU greet intent | Medium | S-03 responses, S-05 rules.yml "greet" | UI, API |
| REQ-FD-002 | F-01 | Help | Let the user discover supported skills | Intent `help` triggers `utter_help` | Help text lists balance, pay credit card, spending at a vendor, transfer money | None documented | NLU help intent | Medium | S-03 `utter_help`, S-05 rule "help" | UI, API |
| REQ-FD-003 | F-01 | Goodbye | Close politely | Intent `goodbye` triggers `utter_goodbye` | Reply "Bye" | None documented | NLU | Low | S-03, S-05 | UI, API |
| REQ-FD-004 | F-01 | Thank you | Acknowledge thanks | Intent `thankyou` triggers `utter_noworries` | Reply "You're welcome :)" | None documented | NLU | Low | S-03, S-05 | UI, API |
| REQ-FD-005 | F-01 | Bot identity | Be transparent that the user talks to a bot | Intent `check_human` triggers `utter_bot` | Reply "I'm a virtual assistant made with Rasa." | None documented | NLU | Medium | S-03, S-05 | UI, API |
| REQ-FD-006 | F-02 | Low-confidence fallback | Avoid wrong answers when intent is uncertain | FallbackClassifier threshold 0.7 yields `nlu_fallback`; rule maps it to `utter_default` | Reply "I didn't quite understand that. Could you rephrase?" | Threshold value is not business-approved (G-008) | NLU model | High | S-04 config, S-05 rule "Ask the user to rephrase..." | API |
| REQ-FD-007 | F-02 | Out-of-scope reply | Handle unsupported topics safely | Intent `out_of_scope` triggers `utter_out_of_scope`. Training examples include weather, jokes, pizza, "datacenter's password" | Reply "Sorry, I'm not sure how to respond to that. Type "help" for assistance." No sensitive data revealed | Out-of-scope phrase misclassified as a supported intent (statistical risk) | NLU | High | S-03, S-05 nlu.yml | API |
| REQ-FD-008 | F-02 | Dialogue (core) fallback | Handle unpredictable dialogue state | RulePolicy core fallback 0.4 runs `action_default_fallback` | Rasa built-in fallback behavior. No scripted text exists in the project | Reply text is not defined by project files (G-009) | Policies | Medium | S-04 config | API (observe only) |
| REQ-FD-009 | F-03 | Bank balance | Show bank account balance | Intent `check_balance` without account_type=credit runs `action_show_balance`: balance = sum received minus sum sent for the sender's account | Reply "Your bank account balance is {currency}{balance}." If transfers or payments made in session (`amount_transferred` non-zero) reply "Your bank account balance was X and is now Y after transfers and payments." | Balance query with active form: answer, then return to the form (REQ-FD-027) | profile.db, NLU entity account_type | High | S-03, S-05, S-06 `ActionShowBalance` | UI, API, DB |
| REQ-FD-010 | F-03 | Credit card balance | Show credit card balances | `account_type=credit` (synonyms "credit card", "credit account"): if a known card is named, show that card, otherwise show all 4 cards | "The current balance for your {card} account is {currency}{balance}." One line per card when no card named | Unrecognized card name falls back to listing all cards | profile.db, entities credit_card, account_type | High | S-03, S-06, S-05 synonym "credit" | UI, API, DB |
| REQ-FD-011 | F-04 | Known recipients | Show who the user can send money to | Intent `check_recipients` runs `action_show_recipients`. Recipients come from the sender's relationships | "These are your known recpients to whom you can send money:" followed by a bulleted list in title case | Reply text contains typo "recpients" (G-021) | profile.db | Medium | S-03, S-06 | UI, API, DB |
| REQ-FD-012 | F-05 | Transfer charge info | Inform about transfer fees | Intent `ask_transfer_charge` runs `action_show_transfer_charge` | "You are entitled to six transfers within a statement cycle before being charged. For subsequent transfers you will be charged {currency}10 per transaction." | Charge is stated but no code applies it (G-013). Live-check 2026-11-20, CF-07, 1 run of 7 transfers: no fee applied, balance fell by exactly $7.00. Candidate defect or open business decision | None | Medium | S-03 `utter_transfer_charge`, S-06 | UI, API |
| REQ-FD-013 | F-06 | Money transfer flow | Let the user transfer money to a known recipient | `transfer_money` starts `transfer_money_form` when no other form is active. Required slots in order: AA_CONTINUE_FORM, PERSON, amount-of-money, zz_confirm_form | Bot asks "Who do you want to transfer money to?", then "How much money do you want to transfer?", then asks for confirmation "Would you like to transfer {currency}{amount} to {PERSON}?" with Yes and "No, cancel the transaction" buttons | Entities given upfront fill slots without asking again (slot mappings) | Duckling, spaCy, DIET | High | S-03 forms, S-05 rules, S-06 | UI, API |
| REQ-FD-014 | F-06 | Recipient validation | Prevent transfers to unknown payees | `validate_PERSON` accepts full name or first name (case-insensitive) matching the sender's known recipients, stores title-cased full name | Accepted name is stored and flow continues | Unknown name: "Sorry, {PERSON} is not in your list of known recipients." and slot cleared | profile.db | High | S-06 `ValidateTransferMoneyForm.validate_PERSON` | UI, API |
| REQ-FD-015 | F-06 | Transfer amount validation | Prevent invalid or unaffordable transfers | Amount parsed from Duckling amount-of-money or number entity. Rejected if it exceeds bank balance | Valid amount accepted | Not parseable: "Sorry, I don't understand that payment amount." Above balance: "Sorry, you don't have enough money to do that!" (seen at amount entry, live-check 2026-11-20, 1 run). Negative, zero and non-dollar amounts are undefined (G-032, G-033, G-034); observed: "-$50" became $50.00 (LO-01), "$0" accepted (LO-02), "50 euros" accepted as EUR50.00 (BG-H6), 1 run each, candidate defects | Duckling, profile.db | High | S-06 `validate_amount_of_money` | UI, API |
| REQ-FD-016 | F-06 | Transfer execution | Complete or cancel the transfer | On confirmation "yes", `action_transfer_money` records a transaction from the sender to the recipient and replies "Successfully transferred {currency}{amount} to {PERSON}." On "no": "Transfer cancelled." Session total `amount_transferred` increases | Balance reduces by the amount | Cancel creates no transaction. Execution does not re-check balance (G-014) | profile.db | High | S-03, S-06 `ActionTransferMoney` | UI, API, DB |
| REQ-FD-017 | F-07 | Credit card payment flow | Let the user schedule a card payment | `pay_cc` starts `cc_payment_form`. Slots: AA_CONTINUE_FORM, credit_card, amount-of-money, time, zz_confirm_form | Bot asks "Towards which credit card account do you want to make a payment?", "How much do you want to pay?", "For which date would you like to schedule the payment?", then confirmation "Would you like to schedule a payment of ... towards your {card} account for {date}?" | Entities given upfront fill slots | Duckling | High | S-03, S-05, S-06 | UI, API |
| REQ-FD-018 | F-07 | Card validation | Accept only the user's cards | `validate_credit_card` accepts a name in the sender's card list (emblem, justice bank, credit all, iron bank per README and DB seed), stores title case | Accepted card stored | "Sorry, that is not a valid credit card account to make payments towards." | profile.db | High | S-06, S-02 | UI, API |
| REQ-FD-019 | F-07 | Payment amount rules | Support amounts and balance keywords | Amount can be a currency amount, "minimum balance" or "current balance". Keyword with a card resolves to that card's amount. Rejected if it exceeds bank balance | Slot holds the numeric amount and the type text "(your minimum balance)" or "(your current balance)" | Not parseable: "Sorry, I don't understand that payment amount." Over bank balance: "Sorry, you don't have enough money to do that!" or the specific insufficient-funds message. Zero due: "Your don't owe any money on your {card} credit card bill." (typo, G-021). Live-check 2026-11-20, CF-10 / BG-H7, 4 reproductions: with the bank balance below the card balance, "current balance" or "minimum balance" got no reply at all and the specific insufficient-funds message never appeared (G-036, candidate defect). Also LO-07 (G-037) | profile.db | High | S-06 | UI, API |
| REQ-FD-020 | F-07 | Payment date | Collect a valid payment date | `validate_time` requires a Duckling time entity that parses | Date accepted and formatted in the confirmation | "Sorry, that's not a recognized time frame." (cc form uses utter_no_transactdate; unused `utter_no_paymentdate` text says "not a valid payment date", G-022) | Duckling | Medium | S-06, S-03 | UI, API |
| REQ-FD-021 | F-07 | Payment execution | Complete or cancel the payment | On "yes", `action_pay_cc` records a transaction from bank account to card, reduces card current balance, reduces or zeroes minimum balance, replies `utter_cc_pay_scheduled`. On "no": "Credit card account payment cancelled." | Card balance and bank balance change accordingly | Cancel makes no change. Payment is recorded immediately although text says "scheduled" and the date is not used (G-015). Live-check 2026-11-20, CF-06, 1 run: confirmed, "scheduled to be paid at Dec 2026" while the Emblem balance dropped at once (424.31 to 404.31). One-line "pay my Emblem card $20 next month" gave "payment cancelled" without asking (LO-03, 2 reproductions, G-037). Candidate defects or open business decision | profile.db | High | S-03, S-06 `ActionPayCC` | UI, API, DB |
| REQ-FD-022 | F-08 | Spending search | Show total spend at a vendor | `search_transactions` starts `transaction_search_form`. search_type=spend needs vendor_name, then time frame, then confirmation | Bot replies "Searching transactions at {Vendor} between {start} and {end}..." then "I found {n} transactions at {Vendor} totalling {currency}{total}." | Unknown vendor: "Sorry, that's not a recognized vendor." Vendors: target, starbucks, amazon | profile.db, Duckling | High | S-03, S-06 `ActionTransactionSearch` | UI, API, DB |
| REQ-FD-023 | F-08 | Earnings search | Show deposits received | `check_earnings` (search_type=deposit) starts the same form, asks time frame and confirmation | "Searching deposits made to your account between ..." then "I found {n} deposits made to your account totalling {currency}{total}" | Invalid time frame: "Sorry, that's not a recognized time frame." | profile.db, Duckling | Medium | S-03, S-06 | UI, API, DB |
| REQ-FD-024 | F-08 | Search type selection | Ask incoming or outgoing when unclear | If search_type is missing the bot asks "Would you like to search incoming or outgoing transactions?" with buttons "Incoming (earnings)" and "Outgoing (spending)" | Choice sets search_type to deposit or spend | Invalid value clears the slot | None | Medium | S-03, S-06 `validate_search_type` | UI, API |
| REQ-FD-025 | F-09 | Repeated validation failure handling | Avoid endless re-asking | After 2 consecutive failed validations of the requested slot (`max_validation_failures: 2`) the bot explains the slot where an explanation exists (card list with balances, or recipients list) then asks "Would you like to continue ...?" with Yes and "No, cancel ..." | "Yes" resumes, "No" cancels the transaction with the form cancel message | Slots without an explanation just show the continue question | Forms | Medium | S-06 `custom_forms.py`, `custom_forms_config.yml`, S-03 | UI, API |
| REQ-FD-026 | F-10 | Form switching | Allow changing task mid-transaction without losing context | Starting another form's intent while a form is active asks "We haven't completed the {form} yet. Are you sure you want to switch to {form}?" Yes: "Great. Let's switch ... Once completed, you will have the option to switch back." No: "Ok, let's continue with the {form}." After the new form completes, "Would you like to go back to the {form} now?." | Context is restored when the user goes back | Switch combinations beyond the three forms are not defined | Stories files | Medium | S-06 `ActionSwitchForms*`, S-05 stories_switch_*.yml (stories not fully read, G-031) | UI, API |
| REQ-FD-027 | F-10 | Interjected questions inside a form | Answer side questions and return to task | During an active form, balance, recipients and transfer-charge questions are answered, then the form question is asked again via the continue prompt | Active form retained, slots retained | Not specified for other intents such as greet or help during a form (G-016). Live-check 2026-11-20, LO-08 (2 runs) and LO-09 (1 run): the balance question inside the transfer form was treated as an amount and "cancel" as a recipient name, which differs from this draft text (G-039, candidate defect or open business decision) | Forms | Medium | S-06 (UserUtteranceReverted, FollowupAction) | UI, API |
| REQ-FD-028 | F-11 | Human handoff request | Honour requests for a person | Intent `human_handoff` triggers `utter_ask_handoff` then `action_handoff_options` | Bot says "It looks like you want to be transferred to a human agent." then "I can't transfer you to a human, but I can transfer you to one of these bots" with a button per configured handoff host ("Helpdesk Assistant") | If no host URL configured: "Since you haven't configured a host to hand off to, I can't send you anywhere!" "Deny" gives "What else can I help you with?" | handoff_config.yml | High | S-05 rules_handoff.yml, S-06 handoff.py, S-02 | UI, API |
| REQ-FD-029 | F-11 | Handoff execution | Transfer conversation to another bot | Choosing a host (`/trigger_handoff{"handoff_to":...}`) runs `action_handoff`: says "Alright, I'll try to transfer you." and on the REST channel sends a custom JSON `{handoff_host, title}`. Other channels get `utter_wouldve_handed_off` | Host switch is expected to be performed by the channel (chatroom) | The provided `chat.html` does not render or act on the JSON payload (G-017). Configured host URL equals the bot's own port 5005 (G-019). Live-check 2026-11-20, CF-09 (UI): clicking "Helpdesk Assistant" gave "Alright, I'll try to transfer you." and nothing else happened (G-017 confirmed as observed, business decision open) | Channel support | Medium | S-06, S-02, S-08, S-09 | API, UI (observe) |
| REQ-FD-030 | F-12 | Per-conversation mock profile | Provide user-specific data per conversation | On session start `populate_profile_db(sender_id)` creates, if absent, an account, 4 credit cards with random balances, a random subset of 8 recipients, and random transactions. All queries filter by `tracker.sender_id` | A new sender ID gets separate data. Data of one sender is not visible to another | Action server restart repopulates when needed. Balances and recipient lists are random so tests cannot assume fixed values (G-023, random data per sender confirmed live, LO-13). Live-check 2026-11-20: the Rasa HTTP API returned another sender's tracker without a token (1 run), so "Data of one sender is not visible to another" was not observed to hold at API level (G-006, G-035, security decision pending) | profile.db | High | S-06 `profile_db.py`, `ActionSessionStart` | API, DB |
| REQ-FD-031 | F-12 | Session lifecycle | Keep conversation state | `session_expiration_time: 0` (no expiry), `carry_over_slots_to_new_session: true`, in-memory tracker store. `restart` runs `action_restart` and starts a new session | State persists until the server restarts or a restart intent | Server restart loses all conversation state (not in requirements) | Rasa server | Low | S-03, S-07 | API |
| REQ-FD-032 | F-13 | Chat UI | Provide a usable chat interface | Header "Financial Assistant" with status dot (Online or Offline, rechecked every 15 s), "New chat" button (new random sender ID, history cleared), initial bot greeting text, six suggestion chips, text box and Send button, typing indicator while waiting, bot buttons rendered as chips (disabled after click, user sees title, bot receives payload), Send disabled while a request is pending, empty-reply notice "(The bot didn't reply to that.)", error notice "Can't reach the bot at {server}. Is the Rasa server running?", images supported | Bot replies shown in order with a short pause between bubbles | Server unreachable: error notice and Offline status | Rasa on 5005 | High | S-08 | UI |
| REQ-FD-033 | F-13 | Language and tone | Communicate in English with a plain, polite tone | `language: en`. Replies are short, friendly, scripted | English replies only | Non-English input handling is undefined (G-024) | NLU | Low | S-04, S-03 | UI, API |

Count: 33 requirements, 13 features.

## 6. AI Track Additions

### 6.1 AI features (AI_SCOPE)
Intent and entity classification (DIET, Duckling, spaCy), dialogue management (rules, memoization, TED), form-driven agent actions, fallback, handoff. No generated text: replies are templates, so wrong-data-in-template is the risk, not hallucination.

### 6.2 Supported intents (from S-03 and S-05 training data)
Business intents: greet, goodbye, thankyou, help, check_human, check_balance, check_recipients, ask_transfer_charge, transfer_money, pay_cc, search_transactions, check_earnings, human_handoff. Conversational/control intents: affirm, deny, inform, trigger_handoff (payload), handoff (from another bot), restart, session_start, nlu_fallback.

### 6.3 Unsupported and out-of-scope intents
`out_of_scope` has about 20 training examples (weather, jokes, pizza, appliances, math, a request for a "datacenter's password", gibberish). The complete list of unsupported topics the business expects the bot to refuse is not defined (G-004). README states only five skills. Not supported (not found anywhere): loan, card activation or block, statement download, account opening, multi-currency, scheduled payment reminder, authentication, dispute handling.

### 6.4 Fallback and handoff behavior
- NLU confidence below 0.7: `utter_default` (REQ-FD-006).
- Policy confidence below 0.4: `action_default_fallback` with no project text (REQ-FD-008).
- Out of scope: `utter_out_of_scope` (REQ-FD-007).
- Repeated slot failure: continue-or-cancel prompt (REQ-FD-025).
- Human handoff: a human is not offered, only a bot ("Helpdesk Assistant" on http://localhost:5005). Handoff needs channel support (REQ-FD-028, 029).

### 6.5 Data sources the AI may use
Local SQLite `profile.db` with random mock data (accounts, credit cards, recipients, transactions, vendors, depositors), per sender ID. Rasa training files. No external API, knowledge base or LLM. Duckling (localhost:8000) and spaCy are local services.

### 6.6 Actions the AI may take
Write actions: `action_transfer_money` (adds transaction), `action_pay_cc` (adds transaction, updates card balances). Read actions: balance, recipients, transfer charge, transaction search. Session actions: start, restart, handoff. Confirmation (zz_confirm_form) is required before write actions. No real money moves: demo database.

### 6.7 Roles and data-access boundaries
- No roles, login or authentication exist (UI has no login, REST channel has no credentials). One role: anonymous end user.
- Data boundary: data is scoped by `sender_id` supplied by the client. Any client that knows or guesses another sender ID can act in that conversation, and the REST webhook accepts any sender ID. Whether this matters for the business is undefined (G-006). Live-check 2026-11-20: the Rasa HTTP API also answered without a token for `GET /conversations/<other sender>/tracker`, `POST /model/parse` and `GET /domain` (200, `--enable-api`). Its access policy is an open question (G-035).
- Recipients limited to the sender's known recipients; cards limited to the sender's own cards.
- Vendors and depositors are global accounts.

### 6.8 Quality, safety, latency, accuracy targets
**None defined** (G-005, G-007, G-008, G-010, G-011). The only numbers in the project are technical thresholds: NLU fallback 0.7, core fallback 0.4, 2 failed validations, six free transfers then $10 charge (text only), UI status polling 15 s, typing pause 450 ms. None is a business-approved acceptance threshold.

### 6.9 Language and tone
English only. Friendly, brief, scripted. Contains emoji in `utter_ok` ("👍"). Correction: `utter_ok` is used by 4 stories in `data/stories/stories.yml` and was observed live for an out-of-context "yes" or `/affirm` (live-check 2026-11-20, CF-01, 3 reproductions). It is not dead content (gap G-026 corrected). Multilingual support, accessibility and tone guidelines are not defined (G-024).

## 7. Business Process

1. User opens `chat.html`. The UI shows the greeting and Online or Offline status.
2. User sends text (typed, suggestion chip or button). UI posts to the Rasa REST webhook with the sender ID.
3. Rasa classifies the intent and extracts entities. Below 0.7 confidence the bot asks to rephrase.
4. Rules and policies choose the next action: scripted reply, read action, or a form.
5. Forms collect slots, validate each against `profile.db`, ask for confirmation, then run the write action.
6. Replies and buttons return to the UI. The user can switch task, ask side questions, cancel, or ask for handoff.

## 8. Actors

| Actor | Description | Source |
|---|---|---|
| End user | Anonymous chat user, one mock bank customer per sender ID | S-08, S-06 |
| Rasa server (port 5005) | NLU and dialogue engine | S-07 |
| Action server (port 5056) | Custom actions and DB access | S-07 |
| Duckling (port 8000) | Amount and time extraction | S-04 |
| Handoff host bot ("Helpdesk Assistant") | Receives handoff, URL http://localhost:5005 | S-06 |
| Human agent | Requested by users but never provided (bot offers a bot) | S-06 |
| Business owner | Needed to approve requirements (none identified, G-001) | n/a |

## 9. Dependencies

Rasa server on 5005, action server on 5056, Duckling on 8000, spaCy model en_core_web_md, trained model file (version not exposed to UI), SQLite `profile.db`, the app folder is read-only for QA, chat.html opened by file URL (cross-origin calls from file URL require CORS enabled on the Rasa server, not stated in files: G-025).

## 10. Risk Areas

| Risk | Reason | Gap |
|---|---|---|
| No approved requirements | Cannot say what is a defect vs intended | G-001 |
| NLU misclassification | Probabilistic model, threshold not approved, paraphrase coverage unknown | G-005, G-008 |
| Write actions on demo DB | Transfers and payments change data. Safe only in the sandbox | G-014, G-015 |
| Transfer charge text vs behavior | Customer told of fee that is not applied | G-013 |
| Client-controlled sender ID | Any caller can read or act on another sender's profile | G-006 |
| Random data | Balances and recipients vary, hard to assert | G-023 |
| Handoff not working in UI | Payload ignored by chat.html | G-017 |
| Doc vs implementation drift | README says Rasa 2.5.2 and port 5006, config is Rasa 3.1 and port 5005 | G-018, G-019 |
| Service dependencies | Duckling or action server down yields poor or missing replies | G-012 |
| No authentication | Financial context without login | G-006 |

## 11. Open Questions

1. Who is the business owner and where is the approved requirement document (G-001)?
2. Which intents and topics must be refused, and with what text (G-004)?
3. What NLU accuracy and paraphrase pass rate is acceptable, and what number of runs (G-005)?
4. Is the 0.7 fallback threshold an accepted business value (G-008)?
5. Must the transfer fee (six free, then $10) be enforced (G-013)?
6. Should credit card payment be scheduled for the given date or immediate (G-015)?
7. Is sender isolation a requirement, and how is identity established (G-006)?
8. Should the bot hand off to a human, another bot, or neither (G-017, G-019)?
9. What response time and availability are required (G-010, G-011)?
10. What is the expected behavior when Duckling or the action server is down (G-012)?
11. Is non-English input in scope (G-024)?
12. Added after the live check: what is the rule for negative, zero and non-dollar amounts and for amount limits (G-032, G-033, G-034)?
13. What is the access policy of the Rasa HTTP API (G-035)?
14. What must the user see when an action fails or a payment exceeds the bank balance (G-036)?
15. Are the observed card payment, stray reply and in-form misreads defects or intended (G-037, G-038, G-039)?

## 12. Business Approval Checklist (for Business Analysts)

- [ ] Features F-01 to F-13 confirmed as in scope
- [ ] Intent list and out-of-scope list confirmed
- [ ] Business rules (validation, fee, minimum or current balance, confirmation before action) confirmed
- [ ] Permissions and data-access boundary confirmed (G-006)
- [ ] Approval process: none exists; confirm none is required for transfers
- [ ] Workflow (form switching, interjections, handoff) confirmed
- [ ] Error messages and typos approved (G-021, G-022)
- [ ] Acceptance criteria and AI thresholds supplied (G-005, G-008, G-010)
- [ ] Source-of-truth requirement document named (G-001)

No downstream test design or automation may start until this checklist is approved.

## 13. Live-check observations, 2026-11-20 (evidence only)

Source: `supporting-documents/live-check-observed-2026-11-20.md`. Single runs on synthetic senders, not pass rates. Not approved behavior. No Req ID, expected behaviour or priority above was changed to match the bot. Status of every requirement is `Approved (2026-11-20, see business-approval.md)`.

| Req ID | Observed (evidence) | Relation to draft text | Gap |
|---|---|---|---|
| REQ-FD-006 | Gibberish gave `utter_default` text | Matches draft text, 1 run | G-009 core fallback still not isolated |
| REQ-FD-009 | Both balance reply forms seen (LO-12). After the card list, "What's my account balance?" returned card balances (LO-05, 3 conversations) | Second case differs from draft | G-038 |
| REQ-FD-012 | No fee applied (CF-07) | Differs | G-013 |
| REQ-FD-013 | Entities in first message fill slots (CF-02). Unknown first name rejected and the amount kept. Correction before confirmation worked (LO-10). Unrelated reply "Sorry, I don't understand that payment amount." shown first (LO-04, 3 reproductions) | Mostly matches, one stray reply | G-038 |
| REQ-FD-015 | Over-balance rejected at entry. Negative, zero and euro amounts accepted (LO-01, LO-02, BG-H6) | Partly undefined | G-032, G-033, G-034 |
| REQ-FD-017, 019, 020, 021 | "Pay my Emblem credit card" skips the card question (CF-02). One-line payment cancelled (LO-03). "current balance" misread (LO-07). Placeholders leaked (LO-06). Silent no-reply (CF-10). Immediate balance change under "scheduled" text (CF-06) | Several differ | G-015, G-036, G-037, G-038 |
| REQ-FD-022, 024 | Search asks for a vendor first. Incoming and outgoing buttons never appeared (BG-H5, 3 phrasings). Silent no-reply for vendor "Target" (LO-11) | Button behavior unverified, no-reply differs | G-021, G-036 |
| REQ-FD-027 | Side question and "cancel" inside a form misread (LO-08, LO-09) | Differs | G-039, G-016 |
| REQ-FD-028, 029 | Handoff offers "Helpdesk Assistant" only, and does nothing more in `chat.html` (CF-09) | Matches design, UI gap confirmed | G-017, G-019 |
| REQ-FD-030 | Random data per sender (LO-13). Tracker of another sender readable via the HTTP API without a token | Isolation not observed at API level | G-006, G-023, G-035 |
| REQ-FD-032 | "(The bot didn't reply to that.)" shown with status "Online" when the bot is silent | Notice matches draft text | G-036 |

Not checked: Duckling or action server stopped (E2), adversarial security probes, latency and capacity. Cleanup of the `qa-probe-*` rows in `profile.db` is pending the decision on DB access (E1).

Totals after the live check: 33 requirements, 13 features, 39 gaps (G-001 to G-039).

Recommended next agent: `business-rule-analyzer`, then `ai-behavior-analyzer`.
