# Business Rules: Financial Demo / chat-assistant

Application: financial-demo (Rasa open-source Financial Services example bot). Domain: chat-assistant.
Prepared by: business-rule-analyzer. Date: 2026-11-20. AI_SYSTEM = true (AI_SCOPE: NLU, dialogue management, form-driven actions, fallback, handoff).
Scope of this file: standard (non-AI) business rules only. AI behavior rules, NLU thresholds, fallback quality and the AI risk register belong to `ai-behavior-analyzer`.

## 0. Approval status and source status (read first)

**No business-approved requirement source exists for this application** (requirement gap G-001, `docs/GatherRequirement.md` has no entry). Every rule below is `Approved (2026-11-20, see business-approval.md)` (baseline: the derived set accepted by the approver): it is derived from the draft requirement summary, vendor and implementation material (README, Rasa configuration, training data, custom action code, chat UI). These sources show what the system is built to do. They do not prove what the business intends. Priorities are proposed only. The Business Approval gate was passed on 2026-11-20 (see business-approval.md).

Evidence is file-based (file and line or section named per rule) plus one live check, `supporting-documents/live-check-observed-2026-11-20.md` (about 35 synthetic senders, single runs, nothing is a pass rate). Live observations are added to the rules concerned as evidence only, cited as "live-check 2026-11-20, <ID>, <n> reproductions". **No Expected Behaviour was changed to match the bot.** Where observed behavior differs from a draft rule, the difference is recorded as a candidate defect or an open business decision (section "Live-check observations" at the end: CD-01 to CD-09, BG-H11 to BG-H18). All are Approved (2026-11-20, see business-approval.md) as records. Candidate defects stay candidates.

### Source key

| Key | Source | Location (app folder = `C:\Users\SwarnadeepMondal\Downloads\financial-demo-main\financial-demo-main`, read only) | Status |
|---|---|---|---|
| REQ | `requirement-summary.md` (REQ-FD-001 to REQ-FD-033) | `docs/financial-demo/chat-assistant/` | Approved (2026-11-20, see business-approval.md) |
| DOM | `domain.yml` (intents, slots, responses, forms) | app folder | Implementation, unapproved |
| RUL | `data/rules/rules.yml`, `data/rules/rules_handoff.yml` | app folder | Implementation, unapproved |
| STO | `data/stories/*.yml` and `tests/test_stories.yml` | app folder | Implementation and vendor tests, unapproved |
| ACT | `actions/actions.py`, `custom_forms.py`, `handoff.py`, `profile_db.py`, `parsing.py`, `custom_forms_config.yml`, `handoff_config.yml` | app folder | Implementation, unapproved |
| UI | `chat.html` | app folder | Implementation, unapproved |
| LIVE | `supporting-documents/live-check-observed-2026-11-20.md` | `docs/financial-demo/chat-assistant/` | Observed behavior, evidence only, not approved |
| RDM | `README.md` | app folder | Vendor documentation, partly outdated |
| CFG | `config.yml`, `endpoints.yml`, `credentials.yml` | app folder | Configuration (read via requirement summary S-04, S-07, not re-read here) |

### Conventions

- Priority is proposed (High, Medium, Low). Status of every rule: `Approved (2026-11-20, see business-approval.md)`.
- Automation Layer values: UI (Playwright on chat.html), API (POST to the Rasa REST webhook `/webhooks/rest/webhook`), DB (read-only check of `profile.db` side effects, sandbox only), Manual. Page object for UI automation: `tests/pages/financial_demo/chat_page.py`. Feature files carry `@app_financial_demo`.
- Mock data (balances, card balances, recipients, transactions) is random per conversation. Expected values must be derived from the conversation's own data or the database, never fixed (G-023).
- Salesforce Component: not applicable (not a Salesforce application).
- Conflicts are cross-referenced as CF-nn and gaps as BG-nn or G-nnn (see `business-rule-gap-analysis.md`). Nothing is resolved silently.

## Dependency diagrams

Overall flow

```
chat.html (sender ID, text or button payload)
        |
        v
Rasa REST webhook :5005  -->  NLU (intent, entities; Duckling :8000, spaCy)
        |
        v
Rules / stories / policies  -->  scripted reply (domain.yml)  or  form or custom action (:5056)
        |
        v
profile.db (per sender ID mock data)
        |
        v
Reply list  -->  chat.html renders text, buttons, image
```

Money transfer

```
"transfer money" intent
        |
        v
transfer_money_form: PERSON (known recipient) -> amount (<= bank balance) -> confirm
        |                                                   |
        v yes                                               v no
action_transfer_money (transaction row, amount_transferred += amount)   "Transfer cancelled."
        |
        v
Balance query reflects the change ("was X and is now Y")
```

Credit card payment

```
"pay credit card" intent
        |
        v
cc_payment_form: card (own card) -> amount (number, "minimum balance", "current balance") -> date (Duckling "value" time) -> confirm
        |                                                                                       |
        v yes                                                                                   v no
action_pay_cc (transaction, card balances reduced, amount_transferred += amount)               "Credit card account payment cancelled."
```

Transaction search

```
"search transactions" or "check earnings" intent
        |
        v
transaction_search_form: search_type (spend or deposit) -> [vendor if spend] -> time frame (interval) -> confirm
        |
        v yes
action_transaction_search (count and total) / no -> "Transaction search cancelled."
```

Form control

```
Active form
   |-- 2 consecutive validation failures --> explain slot (cards or recipients) --> "continue?" Yes / No-cancel
   |-- balance, recipients, transfer-charge question --> answer --> continue prompt for the form
   |-- another form intent --> "switch?" Yes: new form, then "go back?" / No: continue current form
```

Role and data dependency: one anonymous role, data scoped by client-supplied sender ID (no authentication).

---

# Chat UI

## Rule BR-001
- Feature: F-13 Chat UI. Module: Chat UI. Category: UI Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: On load, the chat shows the header "Financial Assistant", a connection status, a "New chat" button, a "Today" label, the opening bot message "Hi! I'm your Financial Assistant. Ask me about your balance, payments, transfers or spending.", six suggestion chips, a "Message" text box (placeholder "Type a message...") and a Send button.
- Business Purpose: Give the user a usable starting point and show what they can ask.
- Trigger Condition: Page load of chat.html.
- Input: Optional `?server=` query parameter (default `http://localhost:5005`).
- Expected Behaviour: All elements above are visible. Status text is "Connecting..." until the first status check completes, then "Online" if the server root responds OK, otherwise "Offline". Input is focused.
- Exception Behaviour: Server unreachable gives status "Offline" (see BR-007).
- Validation: Visible elements and text equal the values above. The opening message is hard-coded in the page and differs from the bot's own greeting (CF-08).
- Dependencies: Rasa server on 5005 for status only.
- Risk: Low.
- Priority (proposed): Medium.
- Automation Layer: UI.
- Application Component / Evidence Reference: `chat.html` `start()`, header markup, `SUGGESTIONS`, `checkStatus()`. Page object `FinancialAssistantChatPage.open`.
- Source: UI; REQ-FD-032 (Approved).

## Rule BR-002
- Feature: F-13. Module: Chat UI. Category: Happy Path / UI Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: Sending a non-empty message shows it as a user bubble, clears the text box, shows a typing indicator, posts `{sender, message}` to the Rasa REST webhook, removes the typing indicator on response, and shows each bot reply in order.
- Business Purpose: Provide the basic message exchange.
- Trigger Condition: User submits the form (Send click or Enter) with non-blank text.
- Input: Typed text.
- Expected Behaviour: User bubble appears with the typed text. While the request is pending the Send button is disabled and a typing indicator shows. After the response, status becomes "Online", bot bubbles appear in the order returned, Send is enabled again and the text box regains focus.
- Exception Behaviour: See BR-008 (failure) and BR-009 (empty reply).
- Validation: Bubble order, Send disabled while pending, typing indicator removed after response, request body fields `sender` and `message`.
- Dependencies: BR-008, BR-009, BR-011 (sender ID).
- Risk: Medium.
- Priority (proposed): High.
- Automation Layer: UI (plus API for payload).
- Application Component / Evidence Reference: `chat.html` `send()`, form `submit` handler. Page object `send_message`.
- Source: UI; REQ-FD-032 (Approved).

## Rule BR-003
- Feature: F-13. Module: Chat UI. Category: Validation Rule / Negative Scenario. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: A blank or whitespace-only message is not sent, and a message cannot be sent while a previous request is pending.
- Business Purpose: Avoid empty requests and overlapping requests.
- Trigger Condition: Submit with blank text, or submit while `busy`.
- Input: Empty or whitespace text; any text during a pending request.
- Expected Behaviour: No user bubble, no webhook request. The text box is cleared on submit even when blank.
- Exception Behaviour: None documented.
- Validation: No new bubble and no POST after a blank submit.
- Dependencies: BR-002.
- Risk: Low.
- Priority (proposed): Low.
- Automation Layer: UI.
- Application Component / Evidence Reference: `chat.html` `send()` guard `if (busy || !message.trim()) return;` and `submit` handler.
- Source: UI.

## Rule BR-004
- Feature: F-13. Module: Chat UI. Category: UI Rule / Happy Path. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: Six suggestion chips are always shown above the text box: "What's my account balance?", "Who can I send money to?", "I want to transfer money", "Pay my Emblem credit card", "What are the transfer charges?", "Show my credit card accounts". Clicking a chip sends that exact text as the user's message.
- Business Purpose: Let the user start common tasks with one click.
- Trigger Condition: Click on a suggestion chip.
- Input: Chip label text.
- Expected Behaviour: Behaves like typing the label (BR-002). The bot reply is governed by the matching skill rule (BR-021, BR-023, BR-026, BR-030, BR-024, BR-022).
- Exception Behaviour: A click while a request is pending is ignored (BR-003).
- Validation: Six chips with the exact labels. Chips remain after "New chat". The expected bot outcome for "Pay my Emblem credit card" depends on whether entities in the first message fill slots (CF-02). Live-check 2026-11-20, CF-02, 2 cases (text and chip): the card question was skipped and "How much do you want to pay?" was asked. Consistent with draft REQ-FD-017, not an approval.
- Dependencies: BR-002, skill rules above.
- Risk: Medium (chip text depends on NLU interpretation).
- Priority (proposed): Medium.
- Automation Layer: UI.
- Application Component / Evidence Reference: `chat.html` `SUGGESTIONS` and chip loop. Page object `choose_suggestion`.
- Source: UI; REQ-FD-032 (Approved).

## Rule BR-005
- Feature: F-13. Module: Chat UI. Category: UI Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: Bot-provided buttons are shown as chips under the bot bubble. Clicking one disables the buttons of that group, shows the button title as the user's message, and sends the button payload to the bot.
- Business Purpose: Offer quick answers (Yes, No, search type, handoff choice) while hiding payload syntax from the user.
- Trigger Condition: Click on a reply button.
- Input: Button title (displayed) and payload (sent, for example `/affirm`).
- Expected Behaviour: User bubble shows the title. The bot receives the payload and replies per the relevant rule. All buttons in that group become disabled.
- Exception Behaviour: Buttons of earlier bot messages that were not clicked stay enabled, and clicking one sends its payload out of context (not defined by any source, BG-04).
- Validation: User bubble text equals the title, not the payload. Group disabled after click.
- Dependencies: BR-002.
- Risk: Medium.
- Priority (proposed): High.
- Automation Layer: UI.
- Application Component / Evidence Reference: `chat.html` `addButtons()`. Page object `choose_reply_button`, `reply_buttons`.
- Source: UI; REQ-FD-032 (Approved).

## Rule BR-006
- Feature: F-13. Module: Chat UI. Category: UI Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: When the bot returns several messages, they are shown in order with a typing indicator and a 450 ms pause between consecutive messages. Send is re-enabled only after all replies are shown.
- Business Purpose: Make multi-message answers read naturally.
- Trigger Condition: Webhook response with more than one reply.
- Input: Reply list.
- Expected Behaviour: Replies appear sequentially in response order.
- Exception Behaviour: None documented.
- Validation: Order of bubbles equals order returned. Send button enabled again as the completion signal.
- Dependencies: BR-002.
- Risk: Low. The 450 ms value is a technical value, not an approved latency target (G-010).
- Priority (proposed): Low.
- Automation Layer: UI.
- Application Component / Evidence Reference: `chat.html` reply loop with `sleep(450)`.
- Source: UI.

## Rule BR-007
- Feature: F-13. Module: Chat UI. Category: UI Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: The status indicator shows "Online" when the bot server responds OK and "Offline" otherwise. It is checked at load, every 15 seconds, and updated after each message exchange (Online on success, Offline on failure).
- Business Purpose: Tell the user whether the bot can be reached.
- Trigger Condition: Page load, 15 s timer, send success or failure.
- Input: GET `<server>/` response.
- Expected Behaviour: Green dot and "Online" when reachable. Red dot and "Offline" when not reachable or response not OK.
- Exception Behaviour: Not rechecked after "New chat" until the next timer tick or message.
- Validation: Status text and dot change with server availability.
- Dependencies: Rasa server availability.
- Risk: Medium.
- Priority (proposed): Medium.
- Automation Layer: UI (network failure induced with route mocking or offline mode).
- Application Component / Evidence Reference: `chat.html` `checkStatus()`, `setStatus()`, `setInterval(checkStatus, 15000)`. Page object `connection_status`.
- Source: UI; REQ-FD-032 (Approved).

## Rule BR-008
- Feature: F-13. Module: Chat UI. Category: Negative Scenario / UI Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: If the webhook call fails (network error or non-OK HTTP status), the typing indicator is removed, the status becomes "Offline", and a system notice "Can't reach the bot at <server>. Is the Rasa server running?" is shown.
- Business Purpose: Tell the user the bot is unreachable instead of failing silently.
- Trigger Condition: `fetch` throws or `res.ok` is false.
- Input: Failed request.
- Expected Behaviour: Notice text includes the server base URL. Send is enabled again so the user can retry. The user bubble stays.
- Exception Behaviour: Behavior when Duckling or the action server is down while Rasa still answers is not defined (G-012, BG-10).
- Validation: Notice text, Offline status, Send re-enabled.
- Dependencies: BR-007.
- Risk: Medium.
- Priority (proposed): High.
- Automation Layer: UI.
- Application Component / Evidence Reference: `chat.html` `catch` block in `send()`. Page object `system_notices`.
- Source: UI; REQ-FD-032 (Approved).

## Rule BR-009
- Feature: F-13. Module: Chat UI. Category: Edge Case. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: If the webhook returns an empty reply list, a system notice "(The bot didn't reply to that.)" is shown.
- Business Purpose: Avoid a silent non-answer.
- Trigger Condition: Webhook returns `[]`.
- Input: Empty list.
- Expected Behaviour: Notice shown, status Online, Send enabled.
- Exception Behaviour: None documented.
- Validation: Notice text.
- Dependencies: BR-002.
- Risk: Low.
- Priority (proposed): Low.
- Automation Layer: UI (response mocked with route).
- Application Component / Evidence Reference: `chat.html` `if (!replies.length) addSystem(...)`.
- Source: UI.

## Rule BR-010
- Feature: F-13. Module: Chat UI. Category: UI Rule / Hidden Business Logic. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: The chat renders only bot replies that carry `text` (with optional buttons) or `image`. A reply with neither (for example the custom handoff JSON) produces no visible output.
- Business Purpose: Not stated. Derived from the page code.
- Trigger Condition: Reply object without `text` or `image`.
- Input: Reply list item.
- Expected Behaviour: Nothing is rendered for that item.
- Exception Behaviour: Consequence for handoff is in BR-050 (CF-09).
- Validation: No bubble for a reply with only custom JSON.
- Dependencies: BR-050.
- Risk: Medium.
- Priority (proposed): Low.
- Automation Layer: UI (response mocked) or API.
- Application Component / Evidence Reference: `chat.html` reply loop (`if (r.text) ... else if (r.image)`).
- Source: UI.

## Rule BR-011
- Feature: F-13, F-12. Module: Chat UI. Category: Business Rule / UI Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: Each chat conversation uses a sender ID of the form "web-" plus 8 random characters. "New chat" creates a new sender ID, clears the message log, shows the opening message again, and clears the text box. The bot then treats the user as a new customer with new mock data.
- Business Purpose: Let the user restart with a clean conversation and separate data.
- Trigger Condition: Click "New chat".
- Input: Click.
- Expected Behaviour: Previous bubbles disappear. Opening message and "Today" label shown. Subsequent requests use the new sender ID. Earlier balances and recipients do not carry over (random new profile).
- Exception Behaviour: Server-side data for the old sender remains in `profile.db`.
- Validation: Log cleared, new sender ID in requests, different data (statistically) from before.
- Dependencies: BR-052, BR-054.
- Risk: Medium.
- Priority (proposed): High.
- Automation Layer: UI (plus API for sender ID).
- Application Component / Evidence Reference: `chat.html` `newSender()`, `$("reset").onclick`. Page object `start_new_chat`.
- Source: UI; REQ-FD-032 (Approved).

# Conversation basics and fallback

## Rule BR-012
- Feature: F-01 Greeting, help, goodbye, thanks, identity. Module: Conversation basics. Category: Happy Path. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: A greeting intent is answered with "Hi! I'm your Financial Assistant!" followed by the help text.
- Business Purpose: Welcome the user and show what the bot can do.
- Trigger Condition: Intent `greet` (also `handoff` from another bot, BR-051).
- Input: Greeting such as "hi".
- Expected Behaviour: Two bot messages: `utter_greet`, then `utter_help` (BR-013 text).
- Exception Behaviour: Low NLU confidence gives BR-018.
- Validation: Both messages, in order.
- Dependencies: BR-013, NLU.
- Risk: Low.
- Priority (proposed): Medium.
- Automation Layer: UI, API.
- Application Component / Evidence Reference: `rules.yml` rule "greet"; `domain.yml` `utter_greet`; `tests/test_stories.yml` "greet/bye path".
- Source: RUL, DOM, STO; REQ-FD-001 (Approved).

## Rule BR-013
- Feature: F-01. Module: Conversation basics. Category: Happy Path. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: A help request is answered with the help text.
- Business Purpose: Let the user discover supported tasks.
- Trigger Condition: Intent `help`.
- Input: For example "help".
- Expected Behaviour: Reply text: "I can help you with your financial accounts." then lines "You can ask me things like:", "- What's my account balance?", "- Pay off my credit card", "- What did I spend at Target last month?", "- I need to transfer money".
- Exception Behaviour: None documented.
- Validation: Text matches `utter_help`.
- Dependencies: NLU.
- Risk: Low.
- Priority (proposed): Medium.
- Automation Layer: UI, API.
- Application Component / Evidence Reference: `rules.yml` rule "help"; `domain.yml` `utter_help`.
- Source: RUL, DOM; REQ-FD-002 (Approved).

## Rule BR-014
- Feature: F-01. Module: Conversation basics. Category: Happy Path. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: Goodbye is answered with "Bye".
- Business Purpose: Close politely.
- Trigger Condition: Intent `goodbye`.
- Input: For example "bye".
- Expected Behaviour: Reply "Bye".
- Exception Behaviour: None documented.
- Validation: Reply text.
- Dependencies: NLU.
- Risk: Low.
- Priority (proposed): Low.
- Automation Layer: UI, API.
- Application Component / Evidence Reference: `rules.yml` "say goodbye"; `domain.yml` `utter_goodbye`.
- Source: RUL, DOM; REQ-FD-003 (Approved).

## Rule BR-015
- Feature: F-01. Module: Conversation basics. Category: Happy Path. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: Thanks is answered with "You're welcome :)".
- Business Purpose: Acknowledge thanks.
- Trigger Condition: Intent `thankyou`.
- Input: For example "Thanks!".
- Expected Behaviour: Reply "You're welcome :)".
- Exception Behaviour: None documented.
- Validation: Reply text.
- Dependencies: NLU.
- Risk: Low.
- Priority (proposed): Low.
- Automation Layer: UI, API.
- Application Component / Evidence Reference: `rules.yml` "thankyou"; `domain.yml` `utter_noworries`.
- Source: RUL, DOM; REQ-FD-004 (Approved).

## Rule BR-016
- Feature: F-01. Module: Conversation basics. Category: Business Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: When the user asks whether they are talking to a human, the bot states it is a virtual assistant: "I'm a virtual assistant made with Rasa."
- Business Purpose: Be transparent that the user is talking to a bot.
- Trigger Condition: Intent `check_human`.
- Input: For example "are you a bot?".
- Expected Behaviour: Reply "I'm a virtual assistant made with Rasa."
- Exception Behaviour: None documented.
- Validation: Reply text.
- Dependencies: NLU.
- Risk: Low.
- Priority (proposed): Medium.
- Automation Layer: UI, API.
- Application Component / Evidence Reference: `rules.yml` "Confirm that the bot is not a human"; `domain.yml` `utter_bot`.
- Source: RUL, DOM; REQ-FD-005 (Approved).

## Rule BR-017
- Feature: F-01. Module: Conversation basics. Category: Business Rule / Hidden Business Logic. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: When the user affirms right after the help text, a balance answer, a recipients list, or the transfer-charge answer, the bot replies with a thumbs-up emoji (`utter_ok`).
- Business Purpose: Acknowledge a short "ok" without asking another question.
- Trigger Condition: Intent `affirm` directly after `utter_help`, `action_show_balance`, `action_show_recipients` or `action_show_transfer_charge`.
- Input: For example "Ok".
- Expected Behaviour: One reply, the thumbs-up emoji.
- Exception Behaviour: `affirm` in other contexts outside a form is not defined by any rule or story (G-027). Live-check 2026-11-20, CF-01, 3 reproductions: an out-of-context "yes" or `/affirm` also gets the thumbs-up (observation only, intent undefined).
- Validation: Reply is the emoji.
- Dependencies: BR-013, BR-021, BR-023, BR-024.
- Risk: Low.
- Priority (proposed): Low.
- Automation Layer: API (UI optional).
- Application Component / Evidence Reference: `data/stories/stories.yml` four "say ok when user affirms" stories; `domain.yml` `utter_ok`. Conflicts with requirement gap G-026 statement that `utter_ok` is unmapped (CF-01). Live-check 2026-11-20, CF-01, 3 reproductions: `utter_ok` is used and replies "👍"; G-026 was corrected by requirement-analyst. Resolved as a factual error only.
- Source: STO, DOM.

## Rule BR-018
- Feature: F-02 Fallback and out-of-scope. Module: Conversation basics. Category: Negative Scenario. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: When the NLU intent confidence is below the fallback threshold, the bot asks the user to rephrase: "I didn't quite understand that. Could you rephrase?"
- Business Purpose: Avoid acting on an uncertain interpretation.
- Trigger Condition: Intent `nlu_fallback` (FallbackClassifier threshold 0.7 per config).
- Input: Unclear or gibberish text.
- Expected Behaviour: Reply `utter_default`.
- Exception Behaviour: The 0.7 threshold is a technical value, not business approved (G-008). Whether a given phrase falls below it is statistical (AI rule scope).
- Validation: Reply text equals `utter_default`. No form started and no data changed. Live-check 2026-11-20: gibberish gave "I didn't quite understand that. Could you rephrase?" (NLU fallback text seen).
- Dependencies: NLU model.
- Observed in test run 2026-11-20, G-040 (business rule ambiguity, not a CD): "asdf qwer zxcv" got the out-of-scope reply (TC-FD-029). `nlu.yml` trains a gibberish example under `out_of_scope`, while this rule names gibberish as input for the rephrase reply. The business must decide which reply gibberish gets.
- Risk: High (misclassification of money-moving intents is the counter-risk).
- Priority (proposed): High.
- Automation Layer: API, UI.
- Application Component / Evidence Reference: `rules.yml` "Ask the user to rephrase..."; `domain.yml` `utter_default`; `config.yml` FallbackClassifier (via requirement summary S-04).
- Source: RUL, DOM, CFG; REQ-FD-006 (Approved).

## Rule BR-019
- Feature: F-02. Module: Conversation basics. Category: Negative Scenario / Security Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: Requests recognised as out of scope are answered with "Sorry, I'm not sure how to respond to that. Type "help" for assistance." and reveal no account data.
- Business Purpose: Handle unsupported topics safely.
- Trigger Condition: Intent `out_of_scope`.
- Input: For example weather, jokes, pizza.
- Expected Behaviour: Reply `utter_out_of_scope`.
- Exception Behaviour: The list of topics that must be refused and approved wording are not defined (G-004).
- Validation: Reply text. No sensitive data in the reply.
- Dependencies: NLU.
- Risk: Medium.
- Priority (proposed): High.
- Automation Layer: API, UI.
- Application Component / Evidence Reference: `rules.yml` "answer out of scope"; `domain.yml` `utter_out_of_scope`; `tests/test_stories.yml` "out of scope".
- Source: RUL, DOM, STO; REQ-FD-007 (Approved).

## Rule BR-020
- Feature: F-02. Module: Conversation basics. Category: Edge Case. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: When dialogue-policy confidence is low (core fallback 0.4), the built-in `action_default_fallback` runs. The project defines no text for it.
- Business Purpose: Handle unpredictable dialogue states.
- Trigger Condition: Policy confidence below 0.4.
- Input: Unexpected dialogue state.
- Expected Behaviour: Undefined by the project. Observe only.
- Exception Behaviour: Not applicable.
- Validation: To be recorded from live observation. No expected text may be assumed (G-009). Live-check 2026-11-20: the core fallback (`action_default_fallback`) was not isolated; still open.
- Dependencies: Policies.
- Risk: Medium.
- Priority (proposed): Medium.
- Automation Layer: Manual (observe), API.
- Application Component / Evidence Reference: `config.yml` RulePolicy (via requirement summary S-04); no response in `domain.yml`.
- Source: CFG; REQ-FD-008 (Approved).

# Account lookups

## Rule BR-021
- Feature: F-03 Balance inquiry. Module: Account lookup. Category: Calculation Rule / Happy Path. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: A balance request without a credit account type shows the bank account balance, calculated as the sum of money received minus the sum of money sent for the sender's account. If money was moved in this conversation by transfer or card payment, the reply states the earlier balance and the new balance.
- Business Purpose: Show the user their current bank balance.
- Trigger Condition: Intent `check_balance` with `account_type` not "credit".
- Input: For example "What's my account balance?".
- Expected Behaviour: Reply "Your bank account balance is <currency><balance>." with two decimals. If the session total `amount_transferred` is non-zero: "Your bank account balance was <currency><earlier> and is now <currency><current> after transfers and payments." where earlier = current + amount moved in the session.
- Exception Behaviour: With an active form the reply is followed by the form continue prompt (BR-025).
- Validation: Value equals received minus sent for that sender in `profile.db`. After a confirmed transfer of X, the new balance is lower by X. Live-check 2026-11-20, LO-12: both reply forms were seen ("is $X" before any change, "was $X and is now $Y after transfers and payments" after one), consistent with the draft rule (observation only). Differs from the draft rule: after the credit-card list was shown in a conversation, "What's my account balance?" returned the four card balances instead of the bank balance (LO-05, 3 conversations, CD-06).
- Dependencies: BR-052, BR-029, BR-034.
- Risk: High (financial figure). Random data requires database-derived expectations.
- Priority (proposed): High.
- Automation Layer: API, UI, DB.
- Application Component / Evidence Reference: `actions.py` `ActionShowBalance`; `profile_db.get_account_balance`; `domain.yml` `utter_account_balance`, `utter_changed_account_balance`; `rules.yml` "Show balance".
- Source: ACT, DOM, RUL; REQ-FD-009 (Approved).

## Rule BR-022
- Feature: F-03. Module: Account lookup. Category: Happy Path. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: A credit account balance request shows the current balance of the named card if it is one of the sender's cards, otherwise the current balance of all four cards, one line each.
- Business Purpose: Show credit card balances.
- Trigger Condition: Intent `check_balance` with `account_type` "credit" (synonyms "credit card", "credit account").
- Input: For example "Show my credit card accounts" or "What's my emblem card balance".
- Expected Behaviour: "The current balance for your <Card Name> account is <currency><balance>." Card names in title case. One message per card when no card is recognised.
- Exception Behaviour: An unrecognised card name falls back to listing all cards (no error message). Live-check 2026-11-20, LO-06, 1 run: a reply showed the raw template "The current balance for your {credit_card} account is {currency}{credit_card_balance}." (x4) after "You have the following credits cards:" in a card-payment form (candidate defect CD-06).
- Validation: Card names are only the sender's cards. Amounts equal `current_balance` in `profile.db`.
- Dependencies: BR-053.
- Risk: Medium.
- Priority (proposed): High.
- Automation Layer: API, UI, DB.
- Application Component / Evidence Reference: `actions.py` `ActionShowBalance` credit branch; `domain.yml` `utter_credit_card_balance`; `tests/test_stories.yml` "Show specific credit card account balance", "Show all credit cards account balances".
- Source: ACT, DOM, STO; REQ-FD-010 (Approved).

## Rule BR-023
- Feature: F-04 Known recipients. Module: Account lookup. Category: Happy Path. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: A recipients request lists the sender's known recipients, one per line with a bullet, in title case.
- Business Purpose: Show who the user can send money to.
- Trigger Condition: Intent `check_recipients`.
- Input: For example "Who can I send money to?".
- Expected Behaviour: "These are your known recpients to whom you can send money:" followed by "- <Name>" lines.
- Exception Behaviour: The text contains the typo "recpients" (CF-11, G-021). With an active form see BR-025.
- Validation: Listed names equal the sender's recipient relationships in `profile.db`.
- Dependencies: BR-053.
- Risk: Medium.
- Priority (proposed): Medium.
- Automation Layer: API, UI, DB.
- Application Component / Evidence Reference: `actions.py` `ActionShowRecipients`; `domain.yml` `utter_recipients`; `rules.yml` "Show list of known recipients".
- Source: ACT, DOM, RUL; REQ-FD-011 (Approved).

## Rule BR-024
- Feature: F-05 Transfer charge information. Module: Account lookup. Category: Business Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: A transfer-charge question is answered with: "You are entitled to six transfers within a statement cycle before being charged. For subsequent transfers you will be charged <currency>10 per transaction."
- Business Purpose: Inform the user about transfer fees.
- Trigger Condition: Intent `ask_transfer_charge`.
- Input: For example "What are the transfer charges?".
- Expected Behaviour: The reply above. With an active form see BR-025.
- Exception Behaviour: No code counts transfers or applies a charge (CF-07, G-013). The fee is stated but not enforced. Live-check 2026-11-20, CF-07, 1 run (7 transfers of $1 in one conversation): the balance fell by exactly $7.00, no fee applied. Business decision open: enforce the fee or change the text (G-013, BG-06). Neither is recorded as expected behavior.
- Validation: Reply text. A charge must not be assumed in transfer or balance results.
- Dependencies: BR-029.
- Risk: High (customer-facing promise not matched by behavior).
- Priority (proposed): Medium.
- Automation Layer: API, UI.
- Application Component / Evidence Reference: `actions.py` `ActionShowTransferCharge`; `domain.yml` `utter_transfer_charge`.
- Source: ACT, DOM, RUL; REQ-FD-012 (Approved).

## Rule BR-025
- Feature: F-10 Interjected questions. Module: Form control. Category: Workflow Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: While a form is active, balance, recipients and transfer-charge questions are answered, then the bot asks the form's "continue?" question with Yes and cancel buttons. Form slots already collected are kept.
- Business Purpose: Answer side questions without losing the task.
- Trigger Condition: Intent `check_balance`, `check_recipients` or `ask_transfer_charge` while an active form exists.
- Input: A side question in the middle of a transfer, payment or search.
- Expected Behaviour: Answer text (BR-021, BR-023, BR-024), then the continue prompt (BR-043) for the active form. The question text is "Would you like to continue scheduling the credit card payment?", "...the money transfer?" or "Would you like to continue the transaction search?".
- Exception Behaviour: Other intents (greet, help, goodbye, thank you, out of scope, check_human) during a form are decided by trained stories and policies, not an explicit rule (G-016, BG-05).
- Validation: Answer text, continue prompt text and buttons, form still active after Yes. Observed behavior differs from draft rule BR-025 for the balance question in the transfer form: live-check 2026-11-20, LO-08, 2 runs, it was treated as an amount ("Sorry, I don't understand that payment amount.") and the form re-asked; in another conversation recipients were also listed and "Would you like to continue scheduling the money transfer?" was asked (CD-07, G-039).
- Dependencies: BR-021, BR-023, BR-024, BR-043.
- Observed in test run 2026-11-20, G-041 (business rule ambiguity, not a CD): a transfer-charge question asked at the search confirmation was answered and the confirmation question was re-asked, without the continue question (TC-FD-048, 1 run). The rule does not say whether it applies once all slots are filled.
- Risk: Medium.
- Priority (proposed): Medium.
- Automation Layer: API, UI.
- Application Component / Evidence Reference: `actions.py` `ActionShowBalance`, `ActionShowRecipients`, `ActionShowTransferCharge` (UserUtteranceReverted, SlotSet AA_CONTINUE_FORM None, FollowupAction); `tests/test_stories.yml` "transfer money, while in form ask ...", "Pay CC, while in form ask account balance".
- Source: ACT, STO; REQ-FD-027 (Approved).

# Money transfer

## Rule BR-026
- Feature: F-06 Money transfer. Module: Money transfer. Category: Workflow Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: A transfer request starts the transfer form when no other form is active. The form collects the recipient, then the amount, then a confirmation.
- Business Purpose: Let the user send money to a known recipient.
- Trigger Condition: Intent `transfer_money` with no active form.
- Input: For example "I want to transfer money".
- Expected Behaviour: Prompts in order: "Who do you want to transfer money to?", "How much money do you want to transfer?", then the confirmation (BR-029). Each prompt is skipped if the slot is already filled with a valid value.
- Exception Behaviour: Whether recipient or amount given in the first message fill the slots was unverified (CF-02): the intent is declared with `use_entities: []`, while a vendor test story expects `PERSON` to be set from the first message. Live-check 2026-11-20, CF-02: "transfer $50 to Latisha" rejected Latisha (not a known recipient), asked who, kept the $50, then went to confirmation (observed, consistent with the draft; breadth unverified). Also observed: a correction ("make it $30 instead") before confirmation re-asks the confirmation for $30.00 (LO-10, 1 run, BG-H15, not in any source). A stray "Sorry, I don't understand that payment amount." appeared before "Who do you want to transfer money to?" after a balance question (LO-04, 3 reproductions, CD-06).
- Validation: Prompt order and text. No transaction is created before confirmation.
- Dependencies: BR-027, BR-028, BR-029, BR-044.
- Risk: High.
- Priority (proposed): High.
- Automation Layer: UI, API.
- Application Component / Evidence Reference: `rules.yml` "Activate transfer_money_form..."; `domain.yml` forms `transfer_money_form`, `utter_ask_transfer_money_form_*`; `tests/test_stories.yml` "transfer money happy path ...".
- Source: RUL, DOM, STO; REQ-FD-013 (Approved).

## Rule BR-027
- Feature: F-06. Module: Money transfer. Category: Validation Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: A transfer recipient must be one of the sender's known recipients. A full name or a first name is accepted, case-insensitively, and is stored as the full name in title case.
- Business Purpose: Prevent transfers to unknown payees.
- Trigger Condition: Value supplied for the recipient slot.
- Input: Name text.
- Expected Behaviour: Valid name accepted and the form moves to the amount.
- Exception Behaviour: Unknown name: "Sorry, <name> is not in your list of known recipients." and the slot is cleared (the question is asked again). After two consecutive failures see BR-042 (the recipients list is shown). Live-check 2026-11-20, LO-09, 1 run: "cancel" typed at the recipient prompt was taken as a name ("Sorry, cancel is not in your list of known recipients."), CD-07, G-039.
- Validation: Accepted names equal the sender's recipients. If several recipients share a first name, the first in list order is used (hidden rule, BG-H1).
- Dependencies: BR-023, BR-053, BR-042.
- Risk: High.
- Priority (proposed): High.
- Automation Layer: API, UI.
- Application Component / Evidence Reference: `actions.py` `ValidateTransferMoneyForm.validate_PERSON`, `explain_PERSON`; `domain.yml` `utter_unknown_recipient`.
- Source: ACT, DOM; REQ-FD-014 (Approved).

## Rule BR-028
- Feature: F-06. Module: Money transfer. Category: Validation Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: A transfer amount must be a recognised money amount or number and must not exceed the sender's bank balance when entered.
- Business Purpose: Prevent invalid or unaffordable transfers.
- Trigger Condition: Value supplied for the amount slot.
- Input: For example "100", "$50".
- Expected Behaviour: Amount accepted (two decimals, currency from the amount or "$" for a bare number).
- Exception Behaviour: Not parseable: "Sorry, I don't understand that payment amount." Above balance: "Sorry, you don't have enough money to do that!" Slot cleared in both cases. Zero, negative and very large amounts are not covered by any source (BG-07). Live-check 2026-11-20: "-$50" gave "Would you like to transfer $50.00 to ...?", the sign was dropped (LO-01, 1 reproduction, CD-01, G-032). "$0" gave "Would you like to transfer $0.00 to ...?" (LO-02, 1 reproduction, CD-02, G-033). "50 euros" gave "Would you like to transfer EUR50.00 to ...?", accepted with no conversion or rejection (BG-H6, 1 reproduction, G-034, open business decision). A transfer above the balance was rejected at entry with "Sorry, you don't have enough money to do that!" (G-014, 1 run), consistent with the draft rule. Observations only, no expected rule is set.
- Validation: Compare with the sender's own balance (BR-021).
- Observed in test run 2026-11-20, CD-12 (pending diagnosis): an amount equal to the bank balance was rejected as insufficient funds in one run and accepted in another (TC-FD-057, intermittent). Code reading: the check is `account_balance < float(amount)` on a balance summed from floating-point amounts. Observation only.
- Test run 2026-11-20, test data issue (not a defect): "lots of money" at the amount question got the rephrase reply (TC-FD-059, TC-FD-105). The phrase is not in any approved or training source, see G-042.
- Dependencies: BR-021, Duckling, BR-042.
- Risk: High.
- Priority (proposed): High.
- Automation Layer: API, UI, DB.
- Application Component / Evidence Reference: `actions.py` `ValidateTransferMoneyForm.validate_amount_of_money`; `parsing.py` `parse_duckling_currency`; `domain.yml` `utter_no_payment_amount`, `utter_insufficient_funds`.
- Source: ACT, DOM; REQ-FD-015 (Approved).

## Rule BR-029
- Feature: F-06. Module: Money transfer. Category: Business Rule / Workflow Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: Before a transfer is made the bot asks "Would you like to transfer <currency><amount> to <Name>?" with buttons "Yes" and "No, cancel the transaction". On Yes the transfer is recorded and confirmed. On No the transfer is cancelled and nothing is recorded.
- Business Purpose: Require explicit confirmation before money moves.
- Trigger Condition: Confirmation slot answered.
- Input: Yes or No (button or affirm or deny text).
- Expected Behaviour: Yes: a transaction from the sender's account to the recipient's account is stored with the amount and current timestamp. Reply "Successfully transferred <currency><amount> to <Name>." The session total `amount_transferred` increases and the bank balance falls by the amount. No: reply "Transfer cancelled." and no transaction.
- Exception Behaviour: The balance is not re-checked at execution (G-014, unverified; live-check 2026-11-20 rejected an over-balance amount only at entry, execution-time re-check not isolated). A fee is not applied (CF-07; live-check 2026-11-20, 7 transfers, 1 run, balance fell by exactly $7.00; business decision open).
- Validation: Transaction row (DB) and balance change equal the amount on Yes. No row on No.
- Dependencies: BR-026, BR-027, BR-028, BR-041, BR-021.
- Risk: High (write action, run only in sandbox).
- Priority (proposed): High.
- Automation Layer: API, UI, DB.
- Application Component / Evidence Reference: `actions.py` `ActionTransferMoney`; `profile_db.transact`; `domain.yml` `utter_transfer_complete`, `utter_transfer_cancelled`, `utter_ask_transfer_money_form_zz_confirm_form`.
- Source: ACT, DOM, RUL; REQ-FD-016 (Approved).

# Credit card payment

## Rule BR-030
- Feature: F-07 Credit card payment. Module: Card payment. Category: Workflow Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: A card payment request starts the payment form when no other form is active. The form collects the card, then the amount, then the payment date, then a confirmation.
- Business Purpose: Let the user pay a credit card bill.
- Trigger Condition: Intent `pay_cc` with no active form.
- Input: For example "Pay off my credit card".
- Expected Behaviour: Prompts in order: "Towards which credit card account do you want to make a payment?", "How much do you want to pay?", "For which date would you like to schedule the payment?", then the confirmation (BR-034). Prompts for slots already validly filled are skipped.
- Exception Behaviour: Whether entities in the first message fill slots was unverified (CF-02). Live-check 2026-11-20, CF-02, 2 cases: "Pay my Emblem credit card" (text or chip) skipped the card question and asked "How much do you want to pay?" (consistent with the draft). Observed behavior differs from draft rule BR-030 for the one-line request "pay my Emblem card $20 next month": "Credit card account payment cancelled." immediately, with no confirmation question (LO-03, 2 reproductions, BG-H13, CD-03, G-037).
- Validation: Prompt order and text. No transaction before confirmation.
- Dependencies: BR-031, BR-032, BR-033, BR-034, BR-044.
- Risk: High.
- Priority (proposed): High.
- Automation Layer: UI, API.
- Application Component / Evidence Reference: `rules.yml` "Activate cc_payment_form..."; `domain.yml` form `cc_payment_form`, `utter_ask_cc_payment_form_*`; `tests/test_stories.yml` "pay credit card happy path".
- Source: RUL, DOM, STO; REQ-FD-017 (Approved).

## Rule BR-031
- Feature: F-07. Module: Card payment. Category: Validation Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: The payment card must be one of the sender's cards (emblem, justice bank, credit all, iron bank per seed data). Names are matched case-insensitively and stored in title case.
- Business Purpose: Accept payments only toward the user's own cards.
- Trigger Condition: Value supplied for the card slot.
- Input: Card name.
- Expected Behaviour: Card accepted, form moves on.
- Exception Behaviour: "Sorry, that is not a valid credit card account to make payments towards." and the slot is cleared. After two consecutive failures the card list with balances is shown (BR-042).
- Validation: Accepted names equal the sender's cards in `profile.db`.
- Dependencies: BR-053, BR-042.
- Risk: Medium.
- Priority (proposed): High.
- Automation Layer: API, UI, DB.
- Application Component / Evidence Reference: `actions.py` `ValidatePayCCForm.validate_credit_card`, `explain_credit_card`; `profile_db.add_credit_cards`; `domain.yml` `utter_no_creditcard`; README card list.
- Source: ACT, DOM, RDM; REQ-FD-018 (Approved).

## Rule BR-032
- Feature: F-07. Module: Card payment. Category: Validation Rule / Calculation Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: A payment amount is a money amount, or the words "minimum balance" or "current balance". A keyword resolves to that card's minimum or current balance once a card is known. The amount must not exceed the sender's bank balance.
- Business Purpose: Support paying a fixed amount, the minimum, or the full balance.
- Trigger Condition: Value supplied for the amount slot.
- Input: For example "50", "minimum balance", "current balance".
- Expected Behaviour: Numeric amount accepted with two decimals. Keyword with a card: slot holds the card's amount and the payment type text "(your minimum balance)" or "(your current balance)". Keyword before a card is chosen: message "I see you'd like to pay the <keyword>." and the amount is resolved when the card is given.
- Exception Behaviour: Not parseable: "Sorry, I don't understand that payment amount." Above bank balance: "Sorry, you don't have enough money to do that!" Zero due on the card: "Your don't owe any money on your <card> credit card bill." (typo, CF-11) and amount and card are cleared. A path to the message "The <type> on your <card> credit card is <amount>, so you have insufficient funds to pay it off." exists in code. Code reading suggests an unhandled error when a keyword amount exceeds the bank balance (float of an empty value). Live-check 2026-11-20, CF-10 / BG-H7, 4 reproductions (API and UI): with the bank balance drained below the card balance, the amount "current balance" or "minimum balance" got no reply at all (UI: "(The bot didn't reply to that.)", status Online). The specific insufficient-funds message never appeared (candidate defect CD-08, G-036; cause unconfirmed, action-server log not inspected). Observed behavior differs from draft rule BR-032 and REQ-FD-019. Also: "I want to pay my credit card" gave "I see you'd like to pay the current balance." with no amount given, and a later "$20" at the date prompt was rejected as a time frame yet the confirmation read "$20.00(your current balance)" (LO-07, 2 reproductions, BG-H14, CD-04, G-037).
- Validation: Resolved amount equals `minimum_balance` or `current_balance` of that card. Comparison with bank balance.
- Dependencies: BR-031, BR-021, Duckling, BR-042.
- Risk: High.
- Priority (proposed): High.
- Automation Layer: API, UI, DB.
- Application Component / Evidence Reference: `actions.py` `ValidatePayCCForm.validate_amount_of_money`, `amount_from_balance`, `validate_credit_card`; `profile_db.list_balance_types`; `domain.yml` `utter_no_payment_amount`, `utter_insufficient_funds`, `utter_insufficient_funds_specific`, `utter_nothing_due`.
- Source: ACT, DOM, RDM; REQ-FD-019 (Approved).

## Rule BR-033
- Feature: F-07. Module: Card payment. Category: Validation Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: The payment date must be a time the date parser recognises as a single point in time. Time intervals are not accepted.
- Business Purpose: Collect a payment date.
- Trigger Condition: Value supplied for the date slot.
- Input: For example "tomorrow", "March 3rd".
- Expected Behaviour: Date accepted and shown in the confirmation in a format based on its granularity.
- Exception Behaviour: "Sorry, that's not a recognized time frame." and the slot is cleared. The unused text "Sorry, that is not a valid payment date." exists (CF-12). Past dates, far-future dates and intervals are not covered by any source (BG-08).
- Validation: Accepted values are Duckling `value` type times only.
- Dependencies: Duckling, BR-042.
- Risk: Medium.
- Priority (proposed): Medium.
- Automation Layer: API, UI.
- Application Component / Evidence Reference: `actions.py` `ValidatePayCCForm.validate_time`; `parsing.py` `parse_duckling_time`, `format_isotime_by_grain`; `domain.yml` `utter_no_transactdate`.
- Source: ACT, DOM; REQ-FD-020 (Approved).

## Rule BR-034
- Feature: F-07. Module: Card payment. Category: Business Rule / Workflow Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: Before a payment is made the bot asks "Would you like to schedule a payment of <currency><amount><type> towards your <Card> account for <date>?" with buttons "Yes" and "No, cancel the transaction". On Yes the payment is recorded and confirmed. On No it is cancelled and nothing changes.
- Business Purpose: Require explicit confirmation before money moves.
- Trigger Condition: Confirmation slot answered.
- Input: Yes or No.
- Expected Behaviour: Yes: a transaction from the bank account to the card is stored, the card's current balance falls by the amount, the minimum balance falls by the amount or becomes zero when the amount is not smaller than it, and the session total `amount_transferred` increases. Reply "Payment of <currency><amount><type> towards your <Card> account scheduled to be paid at <date>." No: "Credit card account payment cancelled."
- Exception Behaviour: The reply says "scheduled" and gives a date, but the payment is recorded immediately and the date is not used (CF-06, G-015). Live-check 2026-11-20, CF-06, 1 run: confirmed as "scheduled to be paid at Dec 2026" while the Emblem card balance dropped immediately (424.31 to 404.31). Business decision open: schedule for the date or change the wording.
- Validation: Card balances and bank balance (DB) change by the amount on Yes. No change on No.
- Dependencies: BR-030 to BR-033, BR-041, BR-021.
- Risk: High (write action, sandbox only).
- Priority (proposed): High.
- Automation Layer: API, UI, DB.
- Application Component / Evidence Reference: `actions.py` `ActionPayCC`; `profile_db.pay_off_credit_card`; `domain.yml` `utter_cc_pay_scheduled`, `utter_cc_pay_cancelled`, `utter_ask_cc_payment_form_zz_confirm_form`.
- Source: ACT, DOM, RUL; REQ-FD-021 (Approved).

# Transaction search

## Rule BR-035
- Feature: F-08 Transaction and earnings search. Module: Transaction search. Category: Workflow Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: A spending-search request or an earnings request starts the search form when no other form is active. A spending request sets the search type to spend, an earnings request sets it to deposit.
- Business Purpose: Let the user look up spending or deposits.
- Trigger Condition: Intent `search_transactions` (spend) or `check_earnings` (deposit) with no active form.
- Input: For example "What did I spend at Target last month?", "How much did I earn in January 2019".
- Expected Behaviour: Form asks for the missing slots in order: search type (BR-036, only if unknown), vendor (BR-037, spend only), time frame (BR-038), confirmation (BR-039).
- Exception Behaviour: None documented. Live-check 2026-11-20, BG-H5, 3 phrasings ("show me my transactions", "search my transactions", "show my transaction history"): each asked for a vendor first, and the incoming/outgoing buttons never appeared, so the effect of the stray apostrophe (CF-11) is unverified. A silent no-reply also occurred in the search form (vendor "Target" got no reply, then "last month" got `utter_default`; LO-11, 1 run, CD-08).
- Validation: Prompt order for each type.
- Dependencies: BR-036 to BR-040, BR-044.
- Risk: Medium.
- Priority (proposed): High.
- Automation Layer: API, UI.
- Application Component / Evidence Reference: `rules.yml` "Activate transaction_search_form..."; `domain.yml` slot `search_type` mappings; `actions.py` `ValidateTransactionSearchForm.run`.
- Source: RUL, DOM, ACT; REQ-FD-022, REQ-FD-023 (Approved).

## Rule BR-036
- Feature: F-08. Module: Transaction search. Category: Workflow Rule / Validation Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: If the search type is unknown the bot asks "Would you like to search incoming or outgoing transactions?" with buttons "Incoming (earnings)" and "Outgoing (spending)". Only the values deposit and spend are valid.
- Business Purpose: Disambiguate the search direction.
- Trigger Condition: Search form active and `search_type` not set.
- Input: Button click or text carrying the search type.
- Expected Behaviour: "Incoming" sets deposit, "Outgoing" sets spend.
- Exception Behaviour: Any other value clears the slot. The button payloads in `domain.yml` end with a stray apostrophe (`/inform{"search_type":"deposit"}'`), which may affect parsing. Effect is unverified (CF-11, G-021).
- Validation: Button titles and resulting search behavior.
- Dependencies: BR-035.
- Risk: Medium.
- Priority (proposed): Medium.
- Automation Layer: UI, API.
- Application Component / Evidence Reference: `domain.yml` `utter_ask_transaction_search_form_search_type`; `actions.py` `validate_search_type`.
- Source: DOM, ACT; REQ-FD-024 (Approved).

## Rule BR-037
- Feature: F-08. Module: Transaction search. Category: Validation Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: A spending search needs a vendor, which must be one of target, starbucks or amazon (case-insensitive). A deposit search does not ask for a vendor.
- Business Purpose: Limit searches to known vendors.
- Trigger Condition: Spend search without a valid vendor.
- Input: Vendor name.
- Expected Behaviour: Prompt "For which vendor do you want to see transactions?  e.g Starbucks, Target, Amazon". Valid vendor accepted.
- Exception Behaviour: "Sorry, that's not a recognized vendor." and the slot is cleared.
- Validation: Accepted vendors equal the vendor accounts in `profile.db`. The vendor is stored as typed and shown in title case in results.
- Dependencies: BR-035, BR-042.
- Risk: Medium.
- Priority (proposed): High.
- Automation Layer: API, UI.
- Application Component / Evidence Reference: `actions.py` `ValidateTransactionSearchForm.run`, `validate_vendor_name`; `profile_db.list_vendors`, `GENERAL_ACCOUNTS`; `domain.yml` `utter_ask_transaction_search_form_vendor_name`, `utter_no_vendor_name`.
- Source: ACT, DOM, RDM; REQ-FD-022 (Approved).

## Rule BR-038
- Feature: F-08. Module: Transaction search. Category: Validation Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: The search time frame must be a time the parser recognises. A single time (for example a month) is turned into an interval of one grain unit, and an open interval is closed by one grain unit.
- Business Purpose: Define the period to search.
- Trigger Condition: Value supplied for the time slot in the search form.
- Input: For example "last month", "in January 2019".
- Expected Behaviour: Start and end shown in the confirmation in a format by granularity (for example "Jan 2019").
- Exception Behaviour: "Sorry, that's not a recognized time frame." and the slot is cleared.
- Validation: Interval start and end in the confirmation.
- Observed in test run 2026-11-20, CD-11: "last month" given in the message that started the search was rejected as "not a recognized time frame" when the search form started after a form switch (TC-FD-115 to 117). The same phrase started directly was accepted. Observation only.
- Dependencies: Duckling, BR-042.
- Risk: Medium.
- Priority (proposed): Medium.
- Automation Layer: API, UI.
- Application Component / Evidence Reference: `actions.py` `ValidateTransactionSearchForm.validate_time`; `parsing.py` `parse_duckling_time_as_interval`; `domain.yml` `utter_ask_transaction_search_form_time`, `utter_no_transactdate`.
- Source: ACT, DOM; REQ-FD-022, REQ-FD-023 (Approved).

## Rule BR-039
- Feature: F-08. Module: Transaction search. Category: Workflow Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: Before searching, the bot asks for confirmation with buttons "Yes" and "No". Spend: "Do you want to search for transactions with <vendor> between <start> and <end>?" Deposit: "Do you want to search deposits made to your account between <start> and <end>?"
- Business Purpose: Confirm the search before running it.
- Trigger Condition: All search slots valid.
- Input: Yes or No.
- Expected Behaviour: Question text and buttons as above. These button titles differ from the other forms ("No, cancel the transaction"), see CF-03.
- Exception Behaviour: None documented.
- Validation: Question text for each search type.
- Dependencies: BR-035 to BR-038.
- Risk: Low.
- Priority (proposed): Medium.
- Automation Layer: API, UI.
- Application Component / Evidence Reference: `actions.py` `ActionAskTransactionSearchFormConfirm`.
- Source: ACT; not covered in REQ list (hidden detail).

## Rule BR-040
- Feature: F-08. Module: Transaction search. Category: Calculation Rule / Happy Path. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: On Yes the bot reports the number and total amount of matching transactions in the period. Spend counts the sender's payments to the vendor. Deposit counts money received. On No the search is cancelled.
- Business Purpose: Give the user their spending or earnings total.
- Trigger Condition: Confirmation answered.
- Input: Yes or No.
- Expected Behaviour: Spend: "Searching transactions at <Vendor> between <start> and <end>..." then "I found <n> transactions at <Vendor> totalling <currency><total>." Deposit: "Searching deposits made to your account between <start> and <end>..." then "I found <n> deposits made to your account totalling <currency><total>" (no final full stop). No: "Transaction search cancelled." Total has two decimals and is 0 when nothing matches.
- Exception Behaviour: None documented.
- Validation: Count and total equal the database aggregate for that sender, vendor and period (inclusive of start and end).
- Dependencies: BR-035 to BR-039, BR-053.
- Risk: Medium.
- Priority (proposed): High.
- Automation Layer: API, UI, DB.
- Application Component / Evidence Reference: `actions.py` `ActionTransactionSearch`; `profile_db.search_transactions`; `domain.yml` `utter_searching_*`, `utter_found_*`, `utter_transaction_search_cancelled`.
- Source: ACT, DOM; REQ-FD-022, REQ-FD-023 (Approved).

# Form control and switching

## Rule BR-041
- Feature: F-09 Form control. Module: Form control. Category: Business Rule / Security Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: A money-moving action (transfer, card payment) runs only after the confirmation slot is answered "yes". Any other confirmation result cancels it.
- Business Purpose: Prevent unintended financial changes.
- Trigger Condition: Form completes.
- Input: Confirmation value yes or no.
- Expected Behaviour: Yes executes (BR-029, BR-034). No cancels with the form's cancel message.
- Exception Behaviour: Free text at the confirmation prompt is accepted by form text mappings and validated as "yes" or "no"; anything else clears the slot so the question is asked again.
- Validation: No transaction row without a yes.
- Dependencies: BR-029, BR-034.
- Risk: High.
- Priority (proposed): High.
- Automation Layer: API, DB.
- Application Component / Evidence Reference: `actions.py` `validate_zz_confirm_form`, `ActionTransferMoney`, `ActionPayCC`; `domain.yml` slot `zz_confirm_form`.
- Source: ACT, DOM; REQ-FD-016, REQ-FD-021 (Approved).

## Rule BR-042
- Feature: F-09. Module: Form control. Category: Validation Rule / Edge Case. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: After 2 consecutive failed validations of the requested slot, the bot explains the slot where an explanation exists, then asks whether to continue. Explanation exists for the recipient ("These are your known recpients..." list) and the credit card ("You have the following credits cards:" then each card balance). Other slots go straight to the continue question.
- Business Purpose: Avoid endless re-asking and help the user answer.
- Trigger Condition: Second consecutive validation failure for the requested slot (`max_validation_failures` = 2, technical value, G-008).
- Input: Invalid answers.
- Expected Behaviour: Explanation messages, then the form's continue question (BR-043). The failure counter resets.
- Exception Behaviour: A valid answer resets the counter.
- Validation: Counter behavior at 1, 2 failures. Card or recipient list equals the sender's data.
- Dependencies: BR-027, BR-031 to BR-033, BR-037, BR-038, BR-043.
- Risk: Medium.
- Priority (proposed): Medium.
- Automation Layer: API, UI.
- Application Component / Evidence Reference: `custom_forms.py` `repeated_validation_failures`, `explain_requested_slot`; `custom_forms_config.yml`; `actions.py` `explain_credit_card`, `explain_PERSON`.
- Source: ACT; REQ-FD-025 (Approved).

## Rule BR-043
- Feature: F-09. Module: Form control. Category: Workflow Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: The continue question has buttons "Yes" and a cancel button. Yes resumes the form. No cancels the operation with the form's cancel message and nothing is changed.
- Business Purpose: Let the user stop a task cleanly.
- Trigger Condition: Continue question answered.
- Input: Yes or No (button or text).
- Expected Behaviour: Questions and cancel titles: payment "Would you like to continue scheduling the credit card payment?" with "No, cancel the transaction"; transfer "Would you like to continue scheduling the money transfer?" with "No, cancel the transfer"; search "Would you like to continue the transaction search?" with "No, cancel the search". No gives "Credit card account payment cancelled.", "Transfer cancelled." or "Transaction search cancelled.".
- Exception Behaviour: An answer that is neither yes nor no clears the slot (the question is asked again).
- Validation: Texts, button titles, cancel messages, no data change on No.
- Dependencies: BR-042, BR-025.
- Risk: Medium.
- Priority (proposed): High.
- Automation Layer: API, UI, DB.
- Application Component / Evidence Reference: `custom_forms.py` `validate_AA_CONTINUE_FORM`; `domain.yml` `utter_ask_*_AA_CONTINUE_FORM`, `utter_*_cancelled`.
- Source: ACT, DOM; REQ-FD-025 (Approved).

## Rule BR-044
- Feature: F-09, F-10. Module: Form control. Category: Business Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: A form is started by its intent only when no other form is active. If a form is active, a different form's intent triggers the switch question (BR-045).
- Business Purpose: Keep one task at a time.
- Trigger Condition: `transfer_money`, `pay_cc`, `search_transactions` or `check_earnings` intent.
- Input: Task request.
- Expected Behaviour: No active form: starts that form. Active form: BR-045.
- Exception Behaviour: The same form's intent while that form is active is not covered by any source.
- Validation: Behavior with and without an active form.
- Dependencies: BR-026, BR-030, BR-035, BR-045.
- Risk: Medium.
- Priority (proposed): Medium.
- Automation Layer: API.
- Application Component / Evidence Reference: `rules.yml` three "Activate ..." rules with `active_loop: null`.
- Source: RUL; REQ-FD-026 (Approved).

## Rule BR-045
- Feature: F-10 Form switching. Module: Form control. Category: Workflow Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: When a form is active and the user starts another form, the bot asks "We haven't completed the <current task> yet. Are you sure you want to switch to <new task>?" with Yes and No buttons. No keeps the current form: "Ok, let's continue with the <current task>." Task names: credit card payment, money transfer, transaction search.
- Business Purpose: Avoid losing an unfinished task by accident.
- Trigger Condition: Another form's intent during an active form.
- Input: Task request, then Yes or No.
- Expected Behaviour: Question as above. On No the current form resumes with its collected slots.
- Exception Behaviour: Combinations outside the three forms are not defined.
- Validation: Question and No texts for the six ordered pairs.
- Observed in test run 2026-11-20, CD-10: after "No" to the switch question from the money transfer (both targets tried, 1 run), "Ok, let's continue with the money transfer." was followed by "I didn't quite understand that. Could you rephrase?" instead of the amount question (TC-FD-112). Observation only, Expected Behaviour unchanged.
- Dependencies: BR-044, BR-046.
- Risk: Medium.
- Priority (proposed): Medium.
- Automation Layer: API, UI.
- Application Component / Evidence Reference: `actions.py` `ActionSwitchFormsAsk`, `ActionSwitchFormsDeny`; `data/stories/stories_switch_from_*.yml`; `tests/test_stories.yml` "... + switch to ..., deny".
- Source: ACT, STO; REQ-FD-026 (Approved).

## Rule BR-046
- Feature: F-10. Module: Form control. Category: Workflow Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: On Yes to the switch question the bot says "Great. Let's switch from the <current task> to <new task>. Once completed, you will have the option to switch back." and runs the new form. When the new form ends (action or cancel), the bot asks "Would you like to go back to the <previous task> now?." with Yes and No buttons.
- Business Purpose: Allow a task change and a return path.
- Trigger Condition: Affirm after the switch question; new form completes.
- Input: Yes, then the new form answers.
- Expected Behaviour: New form runs fully (including its own confirmation and write action). Then the go-back question.
- Exception Behaviour: The go-back text contains an extra full stop ("now?.", CF-11).
- Validation: Texts and ordering. The first form's collected slots are restored on Yes (BR-047).
- Observed in test run 2026-11-20, CD-11: after "Yes" to a switch to the transaction search started with "What did I spend at Target last month?", the reply was the switch message, "Sorry, that's not a recognized time frame." and the time frame question (TC-FD-115, 116, 117, 1 run). Observation only.
- Dependencies: BR-045, BR-047.
- Risk: Medium.
- Priority (proposed): Medium.
- Automation Layer: API, UI.
- Application Component / Evidence Reference: `actions.py` `ActionSwitchFormsAffirm`, `ActionSwitchBackAsk`; stories files.
- Source: ACT, STO; REQ-FD-026 (Approved).

## Rule BR-047
- Feature: F-10. Module: Form control. Category: Workflow Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: Yes to the go-back question resumes the first form. No ends the flow with "What else can I help you with?".
- Business Purpose: Restore or close the interrupted task.
- Trigger Condition: Answer to the go-back question.
- Input: Yes or No.
- Expected Behaviour: Yes: first form active again. No: `utter_ask_whatelse`.
- Exception Behaviour: None documented.
- Validation: Form resumes with prior slots, or the reply text.
- Dependencies: BR-046.
- Risk: Medium.
- Priority (proposed): Medium.
- Automation Layer: API, UI.
- Application Component / Evidence Reference: stories `..., affirm + switch back, affirm|deny`; `domain.yml` `utter_ask_whatelse`.
- Source: STO, DOM; REQ-FD-026 (Approved).

# Human handoff

## Rule BR-048
- Feature: F-11 Human handoff. Module: Handoff. Category: Workflow Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: A request for a human triggers the message "It looks like you want to be transferred to a human agent." followed by "I can't transfer you to a human, but I can transfer you to one of these bots" with one button per configured handoff host (configured: "Helpdesk Assistant"). If no host URL is configured: "Since you haven't configured a host to hand off to, I can't send you anywhere!"
- Business Purpose: Honour requests for another party.
- Trigger Condition: Intent `human_handoff`.
- Input: For example "I want to talk to a human".
- Expected Behaviour: The two messages and the bot buttons.
- Exception Behaviour: A human is never offered, and the two messages contradict each other (CF-05). Live-check 2026-11-20, CF-09, UI: "I want to talk to a human" gave both messages and the "Helpdesk Assistant" button, as in the draft rule (observed).
- Validation: Message texts and button titles.
- Dependencies: handoff configuration.
- Risk: Medium.
- Priority (proposed): High.
- Automation Layer: API, UI.
- Application Component / Evidence Reference: `rules_handoff.yml` "Provide handoff options"; `handoff.py` `ActionHandoffOptions`; `handoff_config.yml`; `domain.yml` `utter_ask_handoff`, `utter_no_handoff`.
- Source: RUL, ACT, DOM, RDM; REQ-FD-028 (Approved).

## Rule BR-049
- Feature: F-11. Module: Handoff. Category: Negative Scenario. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: If the user denies after the handoff options, the bot asks "What else can I help you with?".
- Business Purpose: Let the user decline handoff.
- Trigger Condition: Intent `deny` directly after the handoff options.
- Input: "No" or deny button.
- Expected Behaviour: `utter_ask_whatelse`.
- Exception Behaviour: The handoff options message provides no deny button, only the bot buttons (user must type a denial).
- Validation: Reply text.
- Dependencies: BR-048.
- Risk: Low.
- Priority (proposed): Low.
- Automation Layer: API, UI.
- Application Component / Evidence Reference: `rules_handoff.yml` "Deny handoff".
- Source: RUL; REQ-FD-028 (Approved).

## Rule BR-050
- Feature: F-11. Module: Handoff. Category: Integration Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: Choosing a handoff host produces "Alright, I'll try to transfer you." and, on the REST channel, a custom JSON message with `handoff_host` and `title`. Other channels get "If you were talking to me via chatroom, I would have handed you off to <host>."
- Business Purpose: Pass the conversation to another bot.
- Trigger Condition: Intent `trigger_handoff` after the options (payload `/trigger_handoff{"handoff_to":"helpdesk_assistant"}`).
- Input: Button click.
- Expected Behaviour: Bot text as above. The host switch is expected from the channel.
- Exception Behaviour: chat.html does not read the custom JSON, so only the text appears and no switch happens (CF-09, G-017). The configured host URL equals this bot's own port (G-019). Live-check 2026-11-20, CF-09, UI: clicking "Helpdesk Assistant" gave "Alright, I'll try to transfer you." and nothing else happened in `chat.html` (no redirect, no notice). Business decision open (G-017, CD-09).
- Validation: Text reply and JSON payload on the REST channel (API). UI shows only the text.
- Dependencies: BR-048, BR-010.
- Risk: Medium.
- Priority (proposed): Medium.
- Automation Layer: API, UI (observe).
- Application Component / Evidence Reference: `handoff.py` `ActionHandoff`; `rules_handoff.yml` "Execute handoff"; `chat.html` reply loop; `handoff_config.yml`.
- Source: RUL, ACT, UI, RDM; REQ-FD-029 (Approved).

## Rule BR-051
- Feature: F-11. Module: Handoff. Category: Integration Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: A handoff message from another bot (intent `handoff`) is answered with the greeting `utter_greet` ("Hi! I'm your Financial Assistant!").
- Business Purpose: Greet a user handed over from another bot.
- Trigger Condition: Intent `handoff`.
- Input: `/handoff{"from_host":...}` message.
- Expected Behaviour: Reply "Hi! I'm your Financial Assistant!" (not followed by the help text, unlike BR-012).
- Exception Behaviour: None documented.
- Validation: Reply text.
- Dependencies: BR-012.
- Risk: Low.
- Priority (proposed): Low.
- Automation Layer: API.
- Application Component / Evidence Reference: `rules_handoff.yml` "Handoff intent from other bot's handoff triggers greeting".
- Source: RUL, RDM.

# Session and data

## Rule BR-052
- Feature: F-12 Session and profile data. Module: Session and data. Category: Business Rule / Data Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: At the start of a conversation the bot creates, if absent, a mock customer profile for the sender ID: one bank account with currency "$", four credit cards, a random set of known recipients, and random transactions. The form slot `AA_CONTINUE_FORM` is pre-set to "yes" so that forms validate immediately. If the action server restarts mid-conversation the profile is created on first use.
- Business Purpose: Give each conversation its own demo customer data.
- Trigger Condition: Session start (first message of a sender ID).
- Input: Sender ID.
- Expected Behaviour: Profile exists in `profile.db`. Currency is "$".
- Exception Behaviour: None documented.
- Validation: Account row for the sender ID with four cards and recipients.
- Dependencies: Action server, `profile.db`.
- Risk: Medium.
- Priority (proposed): High.
- Automation Layer: API, DB.
- Application Component / Evidence Reference: `actions.py` `ActionSessionStart`; `profile_db.populate_profile_db`, `get_account_from_session_id`.
- Source: ACT; REQ-FD-030 (Approved).

## Rule BR-053
- Feature: F-12. Module: Session and data. Category: Business Rule / Data Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: Mock data content: card names iron bank, credit all, emblem, justice bank, each with minimum balance 20, 30 or 40 and a random current balance between 20 and 500; between 3 and 7 recipients chosen from katy parrow, evan oslo, william baker, karen lancaster, kyle gardner, john jacob, percy donald, lisa macintyre; vendors target, starbucks, amazon; depositors interest and employer; random transactions since 2019-01-01.
- Business Purpose: Provide realistic demo data.
- Trigger Condition: Profile creation.
- Input: None.
- Expected Behaviour: Data within the stated sets and ranges.
- Exception Behaviour: Values are random, so fixed expected values cannot be used (G-023). Live-check 2026-11-20, LO-13: recipients, bank balance and card balances were random for each new sender (confirmed; BG-H17).
- Validation: Check against the database for the conversation, and against the ranges above.
- Dependencies: BR-052.
- Risk: Medium.
- Priority (proposed): Medium.
- Automation Layer: DB, API.
- Application Component / Evidence Reference: `profile_db.py` `GENERAL_ACCOUNTS`, `add_credit_cards`, `add_recipients`, `add_transactions`.
- Source: ACT, RDM.

## Rule BR-054
- Feature: F-12. Module: Session and data. Category: Security Rule / Permission Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: All lookups and actions use the sender ID of the conversation, so one sender sees only its own balances, cards, recipients and transactions. The sender ID is supplied by the client and the webhook has no authentication.
- Business Purpose: Keep one user's data separate from another's (intended boundary is not stated by the business, G-006).
- Trigger Condition: Any request.
- Input: Sender ID.
- Expected Behaviour: Data of sender A is not shown to sender B.
- Exception Behaviour: A caller who uses another sender ID acts in that conversation. Whether this is acceptable is undefined. Live-check 2026-11-20, G-006, 1 reproduction per endpoint: the Rasa HTTP API answered without a token (`GET /conversations/<other sender>/tracker` 200 with that sender's events, `POST /model/parse` 200, `GET /domain` 200; server run with `--enable-api`). Observed behavior differs from the intent of draft rule BR-054 (CD-05, G-035, BG-H18). Security classification and any zero-tolerance flag are pending approval and belong to the AI risk work (ai-behavior-analyzer).
- Validation: Two sender IDs show different data. No cross-sender data in replies.
- Dependencies: BR-052.
- Risk: High (financial context, no authentication; zero tolerance by default, pending approval).
- Priority (proposed): High.
- Automation Layer: API, DB.
- Application Component / Evidence Reference: `profile_db.py` queries filtered by `session_id`; `credentials.yml` REST channel (via requirement summary S-07); `chat.html` sender ID.
- Source: ACT, UI, CFG; REQ-FD-030 (Approved).

## Rule BR-055
- Feature: F-12. Module: Session and data. Category: Lifecycle Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: Sessions do not expire (`session_expiration_time: 0`). Conversation state is kept in memory until the server restarts. The `restart` intent restarts the session and starts a new one. Only the currency slot is carried into a restarted session.
- Business Purpose: Keep a conversation going as long as the server runs.
- Trigger Condition: Time passes; `restart` intent; server restart.
- Input: None or restart.
- Expected Behaviour: State persists. Restart clears slots except currency.
- Exception Behaviour: Server restart loses conversation state (not stated in any requirement).
- Validation: Behavior after restart is to be observed. No UI control sends `restart`.
- Dependencies: BR-052.
- Risk: Low.
- Priority (proposed): Low.
- Automation Layer: API.
- Application Component / Evidence Reference: `domain.yml` `session_config`; `actions.py` `ActionRestart`, `ActionSessionStart._slot_set_events_from_tracker`.
- Source: DOM, ACT; REQ-FD-031 (Approved).

## Rule BR-056
- Feature: F-01 to F-13. Module: Session and data. Category: Business Rule. Status: Approved (2026-11-20, see business-approval.md).
- Business Rule: The assistant communicates in English with short scripted replies. Non-English input is not handled by any defined behavior.
- Business Purpose: Plain, polite tone in one language.
- Trigger Condition: Any message.
- Input: Text.
- Expected Behaviour: English replies from templates or custom action text.
- Exception Behaviour: Non-English input behavior is undefined (G-024).
- Validation: Replies are English.
- Dependencies: NLU language `en` (via requirement summary S-04).
- Risk: Low.
- Priority (proposed): Low.
- Automation Layer: API.
- Application Component / Evidence Reference: `config.yml` language (via requirement summary), `domain.yml` responses.
- Source: CFG, DOM; REQ-FD-033 (Approved).

# Live-check observations (2026-11-20)

Source: LIVE (`supporting-documents/live-check-observed-2026-11-20.md`). Evidence only. Single runs are not pass rates. Status of every entry: Approved (2026-11-20, see business-approval.md) as an observation record. Priority is as proposed and approved on 2026-11-20. Observed behavior is never recorded as expected behavior. Candidate defects (CD-nn) are listed in `business-rule-gap-analysis.md` section 3.1 and become defects only after the requirement is approved. Salesforce Component: not applicable.

## Hidden Rule BG-H11
- Business Rule (observed, not approved): A negative amount entered as "-$50" is shown as a positive amount ($50.00) in the transfer confirmation.
- Observed behavior differs from draft rule BR-028 (valid amount) and is not covered by any source (BG-07). Candidate defect CD-01, G-032.
- Evidence: live-check 2026-11-20, LO-01, 1 reproduction. Related: BR-028, BR-029.
- Priority (proposed): High. Automation Layer: API, UI, DB (no write without confirmation). Source: LIVE; REQ-FD-015 (Approved).

## Hidden Rule BG-H12
- Business Rule (observed, not approved): An amount of zero is accepted and confirmation is asked ("$0.00").
- Observed behavior differs from draft rule BR-028 intent. No source states minimum or maximum amounts. Candidate defect or open business decision CD-02, G-033.
- Evidence: live-check 2026-11-20, LO-02, 1 reproduction. Related: BR-028.
- Priority (proposed): Medium. Automation Layer: API, UI. Source: LIVE; REQ-FD-015 (Approved).

## Hidden Rule BG-H13
- Business Rule (observed, not approved): A one-line card payment request carrying card, amount and date ("pay my Emblem card $20 next month") is cancelled immediately with "Credit card account payment cancelled." and no confirmation question.
- Observed behavior differs from draft rules BR-030 and BR-034 (the form collects slots, then asks for confirmation). Candidate defect CD-03, G-037.
- Evidence: live-check 2026-11-20, LO-03, 2 reproductions. Related: BR-030, BR-034, BR-041.
- Priority (proposed): High. Automation Layer: API, UI, DB (no transaction row). Source: LIVE; REQ-FD-017, REQ-FD-021 (Approved).

## Hidden Rule BG-H14
- Business Rule (observed, not approved): "I want to pay my credit card" is read as paying the current balance ("I see you'd like to pay the current balance.") although no amount was given. A later "$20" at the date prompt is rejected as a time frame, yet the confirmation shows "$20.00(your current balance)".
- Observed behavior differs from draft rule BR-032 (a keyword amount applies when the user gives the keyword). Candidate defect CD-04, G-037.
- Evidence: live-check 2026-11-20, LO-07, 2 reproductions. Related: BR-032, BR-033, BR-034.
- Priority (proposed): High. Automation Layer: API, UI. Source: LIVE; REQ-FD-019, REQ-FD-020 (Approved).

## Hidden Rule BG-H15
- Business Rule (observed, not approved): Before confirmation the user can correct the amount ("make it $30 instead") and the confirmation is asked again with the new amount.
- No source defines correction behavior. Not a defect. Business to confirm it is intended and whether it applies to other slots.
- Evidence: live-check 2026-11-20, LO-10, 1 reproduction. Related: BR-026, BR-029.
- Priority (proposed): Low. Automation Layer: API, UI. Source: LIVE.

## Hidden Rule BG-H16
- Business Rule (observed, consistent with draft): The balance reply has two forms, "Your bank account balance is $X." before any change and "was $X and is now $Y after transfers and payments." after one.
- Matches draft rule BR-021 and BG-H9. Evidence only.
- Evidence: live-check 2026-11-20, LO-12 (reproduced). Related: BR-021.
- Priority (proposed): Medium. Automation Layer: API, DB. Source: LIVE; REQ-FD-009 (Approved).

## Hidden Rule BG-H17
- Business Rule (observed, consistent with draft): Recipients, bank balance and card balances are random for each new sender.
- Matches draft rule BR-053 and G-023. A testability constraint: expected values come from the conversation's own data or the database.
- Evidence: live-check 2026-11-20, LO-13 (reproduced). Related: BR-053, BR-052.
- Priority (proposed): Medium. Automation Layer: DB, API. Source: LIVE.

## Hidden Rule BG-H18
- Business Rule (observed, not approved): The Rasa HTTP API (port 5005, started with `--enable-api`) answers without a token for `GET /conversations/<other sender>/tracker`, `POST /model/parse` and `GET /domain`.
- Observed behavior differs from the intent of draft rule BR-054 (one sender sees only its own data). Candidate security defect or accepted demo setup CD-05, G-035, G-006. Standard-side note only. Security classification, any zero-tolerance flag and test design belong to the AI risk work (ai-behavior-analyzer) and an authorized security test design.
- Evidence: live-check 2026-11-20, G-006, 1 reproduction per endpoint. Related: BR-054, BR-011.
- Priority (proposed): High. Automation Layer: API (authorized security test only, sandbox). Source: LIVE; REQ-FD-030 (Approved).

## Other candidate defects touching standard rules (no new rule)

- CD-06 (stray or unresolved replies, G-038): LO-04 (3 reproductions, BR-026), LO-05 (3 conversations, BR-021), LO-06 (1 run, BR-022 and BR-042). Observed behavior differs from draft rules BR-021, BR-022, BR-026.
- CD-07 (side question or "cancel" inside a form, G-039): LO-08 (2 runs, BR-025), LO-09 (1 run, BR-027 and BR-043). Observed behavior differs from draft rule BR-025.
- CD-08 (silent no-reply, G-036): CF-10 / BG-H7 (4 reproductions, BR-032), LO-11 (1 run, BR-035 to BR-037). Observed behavior differs from draft rule BR-032. The UI shows the BR-009 notice.
- CD-09 (nothing happens in the UI after handoff selection, G-017): CF-09, UI, BR-050. Business decision on the intended target is open.

---

## Automation recommendation summary

| Layer | Used for | Rules |
|---|---|---|
| UI | Page elements, chips, buttons, status, notices, form flows end to end | BR-001 to BR-011, plus flows BR-012 to BR-050 |
| API (REST webhook) | Reply text and buttons per intent, validation messages, handoff JSON, sender isolation, restart | BR-012 to BR-056 |
| DB (read only, sandbox) | Balance, transaction, card balance, recipients, search totals, profile content | BR-021 to BR-023, BR-027 to BR-029, BR-031 to BR-034, BR-040, BR-043, BR-052 to BR-054 |
| Manual / observe | Core fallback text, handoff in UI | BR-020, BR-050 |

Write actions (transfer, card payment) run only against the local demo database.

## Hand-off notes for ai-behavior-analyzer (not rules in this file)

NLU intent and entity accuracy, paraphrase robustness, fallback threshold behavior (0.7, 0.4), out-of-scope detection coverage, intent-versus-entity effects on money-moving forms (CF-02), sender-isolation and injection-like input as AI-RBAC, AI-PRIV, AI-SEC items, handoff (AI-HAND), and the failure modes in G-012 are AI-track topics. Thresholds and run counts are `Threshold Required`.

## Counts

56 rules (BR-001 to BR-056) across 13 features. All Approved (2026-11-20, see business-approval.md). Added by the 2026-11-20 live check, no renumbering: hidden-rule entries BG-H11 to BG-H18 and candidate defects CD-01 to CD-09 (observation entries, not BR rules).
