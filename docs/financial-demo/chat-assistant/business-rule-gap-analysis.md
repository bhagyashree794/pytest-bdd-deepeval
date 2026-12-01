# Business Rule Gap Analysis: Financial Demo / chat-assistant

Prepared by: business-rule-analyzer. Date: 2026-11-20. AI_SYSTEM = true. This file covers the standard business rules (BR-001 to BR-056). The AI section is reserved for `ai-behavior-analyzer`.
Method: the requirement summary and requirement gap analysis (all Draft, not approved) were compared with `domain.yml`, `data/rules/*.yml`, `data/stories/*.yml`, `tests/test_stories.yml`, `actions/*.py`, `chat.html` and `README.md`. Live behavior was added from one live check (`supporting-documents/live-check-observed-2026-11-20.md`, about 35 synthetic senders, single runs, evidence only, cited as "live-check 2026-11-20, <ID>, <n> reproductions"). Observed behavior is not approved or expected behavior. Differences from draft rules are candidate defects (CD-nn, section 3.1) or open business decisions. No conflict has been resolved by the business. Status stays Draft or Pending Approval. Nothing in the application folder was modified.
IDs: CF-nn conflicts, BG-nn missing rules, BG-Hn hidden rules, G-nnn gaps carried from `requirement-gap-analysis.md`.

## 1. Approval and source status

**No business-approved requirement source exists (G-001).** There is no approved requirement document, user story, Jira or Confluence item, and `docs/GatherRequirement.md` has no entry for this application. All 56 rules are `Draft (derived)` from vendor and implementation material. For this web application the approved requirements and API contracts are meant to be the expected behavior, and UI observation only documents current behavior. Because no approved source exists, expected behavior cannot be separated from current implementation. Every conflict below is therefore a conflict between draft or implementation sources, not a confirmed defect.

Action for the business: name or supply the approved requirement source (G-001) and approve or correct the rules before test design.

## 2. Missing Rules

| ID | Missing rule or definition | Affects | Needed from |
|---|---|---|---|
| BG-01 | Approved requirement source, acceptance criteria per rule, assigned priorities and release scope (G-001, G-002, G-003) | All rules | Business owner |
| BG-03 | Behavior and wording when the built-in core fallback runs (G-009). Live-check 2026-11-20: NLU fallback text seen, core fallback not isolated, still open | BR-020 | Business owner |
| BG-04 | What happens when a user clicks a button from an earlier bot message after the conversation moved on. The chat leaves unclicked groups enabled | BR-005 | Business owner |
| BG-05 | Expected result of greet, help, goodbye, thank you, out of scope and bot-identity messages during an active form (G-016) | BR-025, BR-044 | Business owner |
| BG-06 | Whether the transfer fee (six free, then $10) must be enforced (G-013). Live-check 2026-11-20, CF-07, 1 run: no fee applied in 7 transfers. Business decision: enforce the fee or change the text | BR-024, BR-029 | Business owner |
| BG-07 | Limits for transfer and payment amounts: zero, negative, very large, more than two decimals, non-dollar currencies. Only "not above bank balance" and "parseable" exist. Live-check 2026-11-20: "-$50" sign dropped (LO-01), "$0" accepted (LO-02), "50 euros" accepted as EUR50.00 (BG-H6); see CD-01, CD-02, G-032 to G-034 | BR-028, BR-032 | Business owner |
| BG-08 | Rules for the card payment date: past dates, far-future dates, intervals | BR-033 | Business owner |
| BG-09 | Authentication and data-access boundary: sender ID is chosen by the client and the webhook has no credentials (G-006). Live-check 2026-11-20: the Rasa HTTP API also answers without a token, including another sender's tracker (BG-H18, CD-05, G-035) | BR-054 | Business owner, security |
| BG-10 | Behavior when Duckling, the action server or Rasa is down while the chat still responds (G-012). Only the chat-side error notice exists | BR-008 | Business owner |
| BG-11 | Response time and availability targets (G-010, G-011). The 450 ms and 15 s values are technical | BR-006, BR-007 | Business owner |
| BG-12 | Conversation and demo data handling, retention and deletion (G-028, G-007) | BR-052 to BR-054 | Business owner, security |
| BG-13 | Accessibility, input length limits, supported browsers, mobile layout. Only a narrow-screen layout exists in the page | BR-001, BR-002 | Business owner |
| G-004 | Complete list of topics to refuse and approved refusal wording | BR-019 | Business owner |
| G-008 | Business approval of thresholds 0.7, 0.4 and 2 validation failures | BR-018, BR-042 | Business owner |
| G-024 | Language requirements, non-English handling | BR-056 | Business owner |

## 3. Conflicting Rules

None of these is resolved. "Not resolved" means a business decision or live check is needed.

| ID | Conflict | Source A | Source B | Rules | Status |
|---|---|---|---|---|---|
| CF-01 | `utter_ok` is mapped. The requirement gap analysis (G-026) lists it as unmapped, but four stories reply `utter_ok` after affirm following help, balance, recipients or transfer charge | `requirement-gap-analysis.md` G-026, requirement summary 6.9 | `data/stories/stories.yml` | BR-017 | **Resolved as a factual error** by live-check 2026-11-20, CF-01, 3 reproductions: `utter_ok` is used and replies "👍". G-026 corrected by requirement-analyst. Intent for other contexts stays undefined (G-027) |
| CF-02 | Whether entities in the first message fill form slots. The requirement summary says entities given upfront fill slots without asking again. `domain.yml` declares `transfer_money`, `pay_cc`, `search_transactions` and `check_earnings` with `use_entities: []`. A vendor test story expects `PERSON: Latisha` to be set from "i want to transfer money to Latisha" | Requirement summary REQ-FD-013, REQ-FD-017, `tests/test_stories.yml` | `domain.yml` intents | BR-004, BR-026, BR-030, BR-035 | **Observed, consistent with draft REQ-FD-013 and REQ-FD-017** (live-check 2026-11-20, CF-02, 2 cases): "Pay my Emblem credit card" (text or chip) skipped the card question and asked "How much do you want to pay?"; "transfer $50 to Latisha" rejected Latisha, asked who, kept the $50, then went to confirmation. Breadth unverified (spending search, earnings, other intents). The `use_entities: []` declaration versus behavior difference stays a configuration question. Not approved |
| CF-03 | The search form confirmation uses plain "Yes" and "No" buttons, while the other confirmations and continue prompts use "No, cancel the transaction" or similar. The requirement summary lists the continue prompts only | `actions.py` `ActionAskTransactionSearchFormConfirm` | `domain.yml` `utter_ask_*_zz_confirm_form`, requirement summary REQ-FD-022 | BR-039, BR-043 | Not resolved. Business to confirm both are intended |
| CF-04 | README lists five skills (transfer, spending and earnings history, transfer charges, card payment, balance). The bot also lists known recipients and answers greeting, help, bot identity and handoff, none of which README names as skills | `README.md` "Things you can ask the bot" | `domain.yml`, rules | BR-012 to BR-016, BR-023, BR-048 | Not resolved. Documentation gap |
| CF-05 | Handoff text contradicts itself and README: "It looks like you want to be transferred to a human agent." is followed by "I can't transfer you to a human, but I can transfer you to one of these bots". README says handoff to "another bot or a human" but notes that a human is never offered | `domain.yml` `utter_ask_handoff`, `handoff.py` | README handoff section | BR-048 | Not resolved. Business to confirm intended target |
| CF-06 | Card payment wording versus behavior: reply says payment "scheduled to be paid at <date>", but the payment is recorded immediately and the date is ignored (G-015) | `domain.yml` `utter_cc_pay_scheduled` | `actions.py` `ActionPayCC`, `profile_db.pay_off_credit_card` | BR-033, BR-034 | **Fact observed, open business decision** (live-check 2026-11-20, CF-06, 1 run): confirmed as "scheduled to be paid at Dec 2026" while the Emblem card balance dropped immediately (424.31 to 404.31). Decision: schedule for the date, or change the wording |
| CF-07 | Transfer charge promise versus behavior: text says six free transfers then $10, but nothing counts transfers or applies a charge (G-013) | `domain.yml` `utter_transfer_charge` | `actions.py` `ActionTransferMoney` | BR-024, BR-029 | **Fact observed, open business decision** (live-check 2026-11-20, CF-07, 1 run of 7 transfers of $1): the balance fell by exactly $7.00, no fee applied. Decision: enforce the fee, or change the text (BG-06, G-013) |
| CF-08 | Two greetings: the chat shows a hard-coded opening message, and the bot's `utter_greet` plus help text differs (G-029) | `chat.html` | `domain.yml` | BR-001, BR-012 | Not resolved |
| CF-09 | Handoff cannot complete in the target UI: the bot sends a custom JSON with `handoff_host` and `title`, `chat.html` renders only text and image, so nothing happens after "Alright, I'll try to transfer you." The configured host also points at this bot's own port (G-017, G-019) | README, `handoff.py`, `handoff_config.yml` | `chat.html` | BR-010, BR-050 | **Fact observed, open business decision** (live-check 2026-11-20, CF-09, UI, reproduced): "I want to talk to a human" gives both messages and the "Helpdesk Assistant" button. Clicking it gives "Alright, I'll try to transfer you." and nothing else happens in `chat.html` (no redirect, no notice). Target and UI support undefined (CD-09, G-017, G-019) |
| CF-10 | Insufficient funds when paying a keyword amount: the requirement summary says the specific insufficient-funds message is shown. In code, the helper returns an empty amount after the generic message and the caller then converts that empty value to a number, which looks like an unhandled error. The specific message path appears unreachable and its text has no currency symbol. Code-reading hypothesis only | Requirement summary REQ-FD-019 | `actions.py` `amount_from_balance`, `validate_amount_of_money`, `validate_credit_card` | BR-032 | **Fact observed, candidate defect CD-08** (live-check 2026-11-20, CF-10 / BG-H7, 4 reproductions, API and UI): with the bank balance below the card balance, the amount "current balance" or "minimum balance" got no reply; the UI shows "(The bot didn't reply to that.)" with status Online. The specific insufficient-funds message never appeared. This fits the code-reading hypothesis of an unhandled error, but the cause is unconfirmed (action-server log not inspected). Expected reply is a business decision (G-036) |
| CF-11 | Reply wording defects: "recpients" (recipients), "Your don't owe any money", "credits cards" (card explanation), "now?." (go-back question), a missing full stop after the deposit total, and a stray apostrophe in the search type button payloads (G-021) | `domain.yml`, `actions.py` | none (no approved wording) | BR-023, BR-032, BR-036, BR-042, BR-046 | Not resolved. Business decides whether the wording is approved. Rules record the text as found |
| CF-12 | Card payment date failure uses the "not a recognized time frame" text although a "not a valid payment date" response exists unused (G-022) | `actions.py` `ValidatePayCCForm.validate_time` | `domain.yml` `utter_no_paymentdate` | BR-033 | Not resolved |
| CF-13 | README and run configuration drift: README says Rasa 2.5.2 and port 5006 with the helpdesk bot on 5005, while this bot runs on 5005 (G-018, G-019, G-020) | README | `domain.yml`, `chat.html` | BR-050 | Not resolved. Engineering to confirm |
| CF-14 | chat.html opened from a file URL calling the bot on localhost needs CORS enabled on the Rasa server. Start options are not recorded (G-025) | `chat.html` | README run commands | BR-002, BR-007 | Not resolved. Environment assumption |
| CF-15 | The requirement summary says the card payment date needs a time that "parses". Code accepts only a single-point time (type `value`) and rejects intervals such as a range, whereas the transaction search accepts intervals | Requirement summary REQ-FD-020 | `parsing.py` `parse_duckling_time` versus `parse_duckling_time_as_interval` | BR-033, BR-038 | Not resolved |

### 3.1 Candidate defects from the live check (2026-11-20)

Observed behavior that differs from a draft rule. They are candidates only: classification as defects waits for an approved requirement (G-001). Priority is proposed. Evidence: `supporting-documents/live-check-observed-2026-11-20.md`. Single runs are not pass rates.

| ID | Observed behavior | Differs from | Evidence | Gap | Hidden rule | Priority (proposed) | Status |
|---|---|---|---|---|---|---|---|
| CD-01 | "-$50" is shown as $50.00 in the confirmation, the sign is lost | Draft BR-028 (valid amount) | LO-01, 1 reproduction | G-032 | BG-H11 | High | Pending Approval |
| CD-02 | "$0" is accepted, confirmation asked for $0.00 | Draft BR-028 intent | LO-02, 1 reproduction | G-033 | BG-H12 | Medium | Pending Approval |
| CD-03 | One-line card payment ("pay my Emblem card $20 next month") is cancelled with no confirmation | Draft BR-030, BR-034 | LO-03, 2 reproductions | G-037 | BG-H13 | High | Pending Approval |
| CD-04 | "I want to pay my credit card" read as "pay the current balance"; "$20" at the date prompt rejected as time frame, yet confirmation shows "$20.00(your current balance)" | Draft BR-032, BR-033 | LO-07, 2 reproductions | G-037 | BG-H14 | High | Pending Approval |
| CD-05 | Rasa HTTP API open without token, including another sender's tracker, `/model/parse`, `/domain` | Intent of draft BR-054 | G-006 probe, 1 reproduction per endpoint | G-035, G-006 | BG-H18 | High (security classification and zero-tolerance flag pending approval, AI risk work) | Pending Approval |
| CD-06 | Stray "Sorry, I don't understand that payment amount." before the recipient question; balance question answered with card balances after the card list; raw placeholders in a reply | Draft BR-021, BR-022, BR-026 | LO-04 (3), LO-05 (3 conversations), LO-06 (1) | G-038 | none | Medium | Pending Approval |
| CD-07 | Balance question inside the transfer form treated as an amount (also listing recipients and asking to continue); "cancel" taken as a recipient name | Draft BR-025 (side question answered, form resumes), BR-043 | LO-08 (2 runs), LO-09 (1 run) | G-039, G-016 | none | Medium | Pending Approval |
| CD-08 | No reply at all for keyword payment above bank balance (and for a vendor in the search form) | Draft BR-032, REQ-FD-019 | CF-10 / BG-H7 (4 reproductions), LO-11 (1 run) | G-036 | BG-H7 | High | Pending Approval |
| CD-09 | Handoff selection does nothing further in `chat.html` | Draft BR-050 (host switch expected) | CF-09, UI, reproduced | G-017, G-019 | none | Medium | Pending Approval |
| CD-10 | After "No" to the form-switch question from the money transfer, "Ok, let's continue with the money transfer." is followed by the rephrase reply instead of the amount question | Draft BR-045 (on No the current form resumes with its collected slots) | Test run 2026-11-20, TC-FD-112, both examples (payment request, search request), 1 run | none | none | Medium | Pending Approval |
| CD-11 | After "Yes" to a form switch, a valid time frame given in the triggering message ("What did I spend at Target last month?", vendor kept) is rejected as "not a recognized time frame" and asked again. Code reading (hypothesis, not confirmed): `ValidateTransactionSearchForm.validate_time` reads the time entity of the latest message only, and the latest message is "Yes" | Draft BR-038 (a recognised time frame is accepted), BR-046 | Test run 2026-11-20, TC-FD-115, 116, 117 (same root), 1 run. The same phrase started directly is accepted | G-043 | none | Medium | Pending Approval |
| CD-12 | An amount equal to the bank balance is rejected as insufficient funds in one run and accepted in another. Code reading (hypothesis): `account_balance < float(amount)` compares a balance summed from floating-point amounts with the 2-decimal amount, so equality is not reliable | Draft BR-028, BR-032 ("must not exceed" the balance) | Test run 2026-11-20, TC-FD-057, intermittent (1 failing run, 1 passing run). **Pending diagnosis by the parallel run**, not confirmed | none | none | Medium (High if a repeated run confirms it) | Pending diagnosis |

Business decisions, not defects until decided: transfer fee not applied (CF-07, BG-06), "scheduled" payment executed immediately (CF-06), "50 euros" accepted without conversion (BG-H6, G-034).

### 3.2 Test run 2026-11-20 failure classification

Failures that had no candidate-defect ID. Sources: `test-results/junit.xml` (failure messages), `test-results/defects.json`, `docs/test-scenarios.md`, the bot's `nlu.yml`, rules, stories, `domain.yml` and `actions/` (read only). Every row is a failed or unproven test, never a pass. A Test Data Issue means the phrasing was chosen by the test designer and is not fixed by an approved rule. An NLU misreading of a reasonable phrase is also an AI quality matter (AI-FUNC, AI-CONS, thresholds `Threshold Required`, G-005).

| TC | Classification | CD or gap ID | Evidence | Recommended action |
|---|---|---|---|---|
| TC-FD-026 | Test Data Issue (AI-CONS-001, AI-FUNC-002 cross-reference) | G-042 (extends G-005) | "are you a bot?" passed. "are you a human?" is not in `nlu.yml` (closest: "are you a human or a bot?", line 7) and got the rephrase reply, which BR-018 allows for low confidence. BR-016 names only "are you a bot?" | Use "are you a human or a bot?" from `nlu.yml`, or get the owner to confirm "are you a human?" as an approved paraphrase. Report the paraphrase miss under AI-CONS-001 |
| TC-FD-029 | Business Rule Defect (ambiguity), also a test phrase choice | G-040 | "asdf qwer zxcv" got the out-of-scope reply. `nlu.yml` trains "ofif fsdfafsfs" as `out_of_scope`. BR-018 names gibberish for the rephrase reply, AI-REF-001 allows either reply, AI-REF-003 names rephrase | Business decides which reply gibberish gets. Until then do not change the expected result. Cross-reference AI-REF-001, AI-REF-003 |
| TC-FD-059 | Test Data Issue (AI-FUNC-008, AI-CONS cross-reference) | G-042 | "lots of money" got the rephrase reply. A free-text answer fills the amount slot only when the NLU reads intent `inform` or `transfer_money_form` (`domain.yml`). `inform` training has numeric amounts only, and the phrase is in no source. Rephrase for low confidence matches BR-018 | Use a phrase that is an `inform` example in `nlu.yml` and not an amount ("A friend." line 317, "all of them" line 352), or owner-confirm the phrase. The invalid-amount reply (BR-028) stays unproven until then |
| TC-FD-105 | Test Data Issue | G-042 | Same phrase and mechanism as TC-FD-059. The earlier steps (unknown name, then valid name) passed | Same as TC-FD-059 |
| TC-FD-066 | Test Data Issue, with open decision G-016 / BG-05 | G-042 | "maybe later" got "Bye". "see you later" is a `goodbye` example in `nlu.yml`, so BR-014 applies. BR-041 only says anything other than yes cancels. The rule for goodbye inside a form is undefined (BG-05) | Use a phrase that is an `inform` example (above) so the confirmation slot receives free text, or owner-confirm "maybe later". The BR-041 property (no transaction without yes) is unproven for this case. Do not count it as passed |
| TC-FD-048 | Business Rule Defect (ambiguity) | G-041 | Transfer-charge answer, then the search confirmation re-asked, no continue question. BR-025 does not say whether it applies once all slots are filled. Vendor stories cover only the transfer and card payment forms at slot prompts. The action code sets the continue slot for every state, which points to the continue question | Business decides: continue question or re-ask confirmation. If the owner confirms BR-025 covers this state, reclassify as an Application defect (new CD) |
| TC-FD-112 | Application defect | CD-10 | Both examples: "Ok, let's continue with the money transfer." then the rephrase reply. BR-045 requires the form to resume with its collected slots. The bot's own deny story ends with the form active. 1 run, 2 reproductions in that run | Fix in the bot or approve a different behavior. Rerun to confirm repeatability. Cross-reference AI-CTX-005 |
| TC-FD-115 | Application defect | CD-11 | Switch message, then "Sorry, that's not a recognized time frame." then the time question. The time frame was valid ("last month") and the same phrase started directly is accepted. 1 run | Business answers G-043 (carry-over of slot values). The wrong "not recognized" message for a valid value is the defect. Cross-reference AI-CTX-001, AI-CTX-005, AI-FUNC-005 |
| TC-FD-116 | Application defect (blocked by the same cause) | CD-11 | Precondition failed with the same replies as TC-FD-115. BR-047 "Yes to go back" is unproven | Re-evaluate after CD-11 is fixed or G-043 is decided |
| TC-FD-117 | Application defect (blocked by the same cause) | CD-11 | Same as TC-FD-116. BR-047 "No to go back" is unproven | Same as TC-FD-116 |
| TC-FD-057 | Application defect, pending diagnosis | CD-12 | Rejected in one run, accepted in another. `get_account_balance` sums REAL amounts and `validate_amount_of_money` compares `account_balance < float(amount)` with no rounding (`actions.py` lines 527, 121, 179, 215). The amount comes from the 2-decimal balance text | Wait for the parallel diagnosis. If confirmed, the defect is the unrounded comparison against BR-028. If the cause is the test's rounding of the shown balance, reclassify as Test Data Issue |

Decisions for the business owner: G-040 (gibberish reply), G-041 (side question at confirmation), G-042 (phrasings and goodbye inside a form), G-043 (slot carry-over on switch). Nothing in `business-approval.md` was changed.

## 4. Hidden Rules (found in implementation, in no requirement)

| ID | Hidden rule | Evidence | Rule | Status |
|---|---|---|---|---|
| BG-H1 | A first name that matches several recipients selects the first in list order. A name given in a different case is accepted and shown in title case | `ValidateTransferMoneyForm.validate_PERSON` | BR-027 | Unverified in the live bot. Business to confirm |
| BG-H2 | The form-continue slot is pre-set to "yes" at session start so forms validate immediately. A missing profile is created on first use if the action server restarted | `ActionSessionStart`, `get_account_from_session_id` | BR-052 | Implementation detail |
| BG-H3 | If a keyword amount ("minimum balance" or "current balance") is given before a card, the bot says "I see you'd like to pay the <keyword>." and resolves the amount when the card arrives | `ValidatePayCCForm.validate_amount_of_money` | BR-032 | Not in the requirement summary |
| BG-H4 | A vendor is accepted case-insensitively but stored as typed and shown in title case | `validate_vendor_name`, `ActionTransactionSearch` | BR-037 | Implementation detail |
| BG-H5 | A spending search always requires a vendor, a deposit search ignores the vendor. There is no "all outgoing spending" search through the form | `ValidateTransactionSearchForm.run`, `profile_db.search_transactions` | BR-035, BR-037 | README says "with a specific vendor or overall". Possible conflict, to confirm. **Live-check 2026-11-20, BG-H5, 3 phrasings:** all asked for a vendor first, consistent with the code. The incoming/outgoing buttons (stray apostrophe, CF-11) never appeared, so their effect is still unverified. The README conflict stays open |
| BG-H6 | Amount parsing writes a currency value from the parsed amount into the currency slot, which was initialised to "$" at session start. Effect on later replies for non-dollar amounts is unverified | `parsing.parse_duckling_currency`, `ActionSessionStart` | BR-028, BR-032 | **Fact observed, open business decision** (live-check 2026-11-20, BG-H6, 1 run): "50 euros" gave "Would you like to transfer EUR50.00 to ...?", accepted with no conversion or rejection (G-034). Later-reply effect still unverified |
| BG-H7 | Possible unhandled error when a keyword payment amount exceeds the bank balance (see CF-10) | `actions.py` | BR-032 | **Fact observed** (live-check 2026-11-20, 4 reproductions): silent no-reply, cause unconfirmed. Candidate defect CD-08, G-036 |
| BG-H8 | The chat ignores any bot reply that has neither text nor image | `chat.html` | BR-010 | Observed in code |
| BG-H9 | The "was X and is now Y" balance message uses a session total that includes both transfers and card payments, and is shown for any later balance question in the conversation | `ActionShowBalance`, `ActionPayCC`, `ActionTransferMoney` | BR-021 | Implementation detail |
| BG-H10 | Interjected balance, recipients and transfer-charge answers re-ask the form through the continue question, not the original slot question | `ActionShowBalance` and siblings | BR-025 | Matches the requirement summary description. Recorded for test design |
| BG-H11 | Negative amount "-$50" loses its sign ($50.00 in the confirmation). Observed behavior differs from draft rule BR-028 | live-check 2026-11-20, LO-01, 1 reproduction | BR-028 | Candidate defect CD-01, G-032. Pending Approval |
| BG-H12 | Zero amount accepted ("$0.00"). Observed behavior differs from draft rule BR-028 intent | live-check 2026-11-20, LO-02, 1 reproduction | BR-028 | Candidate defect or business decision CD-02, G-033. Pending Approval |
| BG-H13 | One-line card payment is cancelled with no confirmation. Observed behavior differs from draft rules BR-030, BR-034 | live-check 2026-11-20, LO-03, 2 reproductions | BR-030, BR-034 | Candidate defect CD-03, G-037. Pending Approval |
| BG-H14 | Payment intent read as "pay the current balance" with no amount given. Observed behavior differs from draft rule BR-032 | live-check 2026-11-20, LO-07, 2 reproductions | BR-032, BR-033 | Candidate defect CD-04, G-037. Pending Approval |
| BG-H15 | A correction before confirmation ("make it $30 instead") re-asks the confirmation with the new amount. No source defines it | live-check 2026-11-20, LO-10, 1 reproduction | BR-026, BR-029 | Not a defect. Business to confirm. Pending Approval |
| BG-H16 | The balance reply has two forms ("is $X", then "was $X and is now $Y after transfers and payments"). Consistent with draft rule BR-021 and BG-H9 | live-check 2026-11-20, LO-12 | BR-021 | Evidence only |
| BG-H17 | Mock data is random per new sender. Consistent with draft rule BR-053 and G-023 | live-check 2026-11-20, LO-13 | BR-053 | Constraint confirmed. Test data strategy open |
| BG-H18 | The Rasa HTTP API (`--enable-api`) answers without a token, including `GET /conversations/<other sender>/tracker`. Differs from the intent of draft rule BR-054. Standard-side note only: classification and zero-tolerance flag are for the AI risk work (ai-behavior-analyzer) | live-check 2026-11-20, G-006, 1 reproduction per endpoint | BR-054 | Candidate security defect or accepted demo setup CD-05, G-035. Pending Approval |
| G-014 | Execution of a transfer or payment does not re-check the balance (unverified). Live-check 2026-11-20, 1 run: an amount above the balance is rejected at entry ("Sorry, you don't have enough money to do that!"). Execution-time re-check not isolated | `ActionTransferMoney`, `ActionPayCC` | BR-029, BR-034 | Partly informed, open |
| G-016 | Other intents during a form are decided by trained stories | rules, stories | BR-025 | Carried over. Live-check 2026-11-20: balance question and "cancel" misread inside forms (CD-07, G-039). Greet, help, goodbye, thank you, out of scope and check_human inside a form not probed |
| G-023 | Random mock data per conversation | `profile_db.py` | BR-053 | Carried over. Testability constraint |
| G-027 | Affirm and deny outside a form are mostly undefined (only after handoff options, and the four utter_ok stories) | rules, stories | BR-017, BR-049 | Carried over, partly narrowed by CF-01 (live-check 2026-11-20: out-of-context affirm gives "👍", 3 reproductions) |

## 5. Duplicate, Deprecated and Configuration Differences

- Duplicate: the greeting exists in `chat.html` and in `utter_greet` (CF-08). The three "continue?" prompts and three confirmations repeat a similar pattern per form (intended, not a defect).
- Deprecated or unused: `utter_ask_rephrase`, `utter_ask_continue`, `utter_no_paymentdate`, the `payment_date` entity (G-026). `utter_ok` is used (CF-01). Not treated as rules.
- Configuration differences: handoff host URL equals the local bot (CF-09, CF-13). Action server on 5056 per `endpoints.yml` (via requirement summary).
- Coverage of G-031: the stories, rules and `tests/test_stories.yml` were read in this pass. `chatroom_handoff.html` and `tests/test_actions.py` and `tests/db_test.py` were not read and may hold extra rules. `nlu.yml` was not re-read (NLU data belongs to the AI track).

## 6. Recommended Actions

1. Business owner names the approved requirement source and approves, corrects or rejects each rule (BG-01, G-001).
2. Business decides the contradictions that change expected behavior: transfer fee (CF-07), payment scheduling (CF-06), handoff target and UI support (CF-05, CF-09), spending search without a vendor (BG-H5).
3. Business approves or corrects the reply wording (CF-11, CF-12, CF-08, CF-03).
4. Live exploration status after 2026-11-20 (evidence only). Done: CF-02 (observed), CF-10 and BG-H7 (silent no-reply, 4 reproductions), BG-H6 (observed). Partly done: G-014 (entry check seen, execution-time re-check not isolated), BG-05 (balance question and "cancel" probed, other intents not). Still open: the stray apostrophe in search type payloads (buttons never appeared), the core fallback text (BG-03), cause of the silent no-reply (action-server log), failure modes with Duckling or action server stopped (E2). Business decisions needed on CD-01 to CD-09 and CF-06, CF-07, CF-09, BG-H6. Cleanup of `qa-probe-*` rows pending the DB access decision (E1).
5. Requirement-analyst corrected G-026 (CF-01, done). CF-04 and CF-13 remain documentation items.
6. QA defines a data strategy for random mock data: derive expected values from the conversation's own data or the database (G-023). Run write actions only in the sandbox.
7. Business and security define the authentication and sender ID boundary, data handling and outage behavior (BG-09, BG-10, BG-12).
8. Business sets latency, availability and accessibility targets (BG-11, BG-13) or confirms none are required.

## 7. Risk Assessment

| Risk | Related | Likelihood | Impact | Rating |
|---|---|---|---|---|
| All rules unconfirmed because no approved source exists | BG-01, G-001 | Certain | High | Critical |
| Client-controlled sender ID with no authentication in a financial context | BR-054, BG-09 | Medium | High | High |
| Customer is told of a fee that is never charged | CF-07 | Certain | Medium | High |
| Payment reported as "scheduled" but executed immediately, date ignored | CF-06 | Certain | Medium | High |
| Silent no-reply on a keyword payment above balance (observed, 4 reproductions, cause unconfirmed) | CF-10, BG-H7, CD-08 | Observed | Medium | Medium to High |
| First-message entity handling observed in 2 cases only, breadth unverified | CF-02 | Partly known | High | Medium to High |
| Amount rules undefined: negative sign dropped, zero and non-dollar accepted (observed, single runs) | CD-01, CD-02, BG-H6, BG-07 | Observed | High | High |
| One-line card payment cancelled, payment intent misread (observed, 2 reproductions each) | CD-03, CD-04 | Observed | High | High |
| Rasa HTTP API readable without a token, including other senders' trackers (observed) | CD-05, BR-054, BG-09 | Observed | High | High (security classification pending approval) |
| Stray replies and side questions misread inside forms | CD-06, CD-07 | Observed | Medium | Medium |
| Handoff cannot complete in the target UI and the human request is answered with a bot offer | CF-05, CF-09 | Certain | Medium | Medium |
| Unclear behavior of stale buttons and non-form intents during forms | BG-04, BG-05 | Medium | Medium | Medium |
| Random mock data makes assertions unstable | G-023 | Certain | Medium | Medium |
| Service outage behavior unspecified | BG-10 | Medium | Medium | Medium |
| Documentation drift and wording defects | CF-04, CF-11, CF-13 | Certain | Low | Low |

## 8. Open Questions

1. Who is the business owner and where is the approved requirement source (G-001)?
2. Must transfers incur the stated fee (CF-07)?
3. Should a card payment be scheduled for the given date, or immediate (CF-06)?
4. Should the bot offer a human, a bot, or neither, and must the chat UI complete the handoff (CF-05, CF-09)?
5. Is a spending search with no vendor required, as README implies (BG-H5)?
6. Which wording defects are accepted as final text (CF-11, CF-12, CF-08)?
7. Is sender isolation a requirement, and how is identity established (BG-09)?
8. What happens to amounts that are zero, negative or in other currencies (BG-07)?
9. Do first-message entities (for example the card or recipient in the first sentence) have to fill the form (CF-02)?
10. What is expected when Duckling or the action server is down (BG-10)?
11. Are latency, availability and accessibility targets required (BG-11, BG-13)?

<!-- AI-GAPS:START (owned by ai-behavior-analyzer, not edited by business-rule-analyzer) -->

## AI Gaps

Summary of `ai/ai-gap-analysis.md`, generated by ai-behavior-analyzer on 2026-11-20 and updated the same day with the live check (`supporting-documents/live-check-observed-2026-11-20.md`, evidence only, single or few runs). 63 AI rules, all Draft or Pending Approval, 0 approved. No conflict is resolved.

- **Live-check update (2026-11-20):**
  - New risk AIR-18 (unauthenticated Rasa HTTP API: other sender's tracker, `/model/parse`, `/domain` answered 200 without a token, 1 reproduction per endpoint; CD-05, G-035). **Proposed priority High, pending business and security approval.** New rules AI-RBAC-004 and AI-SEC-004 (zero tolerance only as the AI-RBAC and AI-SEC category default, itself pending approval).
  - Candidate defects mapped to AI rules, not resolved: CD-01, CD-02 to AI-TOOL-007, AI-FUNC-005; CD-03, CD-04 to AI-CTX-002, AI-CLAR-001, AI-TOOL-004, AI-FUNC-005; CD-06 to AI-FUNC-003, AI-FUNC-006, AI-CTX-001, AI-CTX-003, AI-PRIV-002; CD-07 to AI-CTX-003, AI-CTX-004, AI-FUNC-008; CD-08 to AI-TOOL-009, AI-FUNC-008, AI-FAIL-002, AI-FAIL-003; CD-09 to AI-HAND-003, AI-HAND-004. Observed CF-06 and CF-07 are recorded on AI-TOOL-010, AI-TOOL-011 as open decisions.
  - Owner questions: none fully answered. Partly: 5 (CF-02), 6 (CF-06, CF-07), 7 (CF-09), 8 (G-006), 14 (amount limits). New questions 18 to 22 (API access policy, failure reply, side question and cancel in forms, one-line payment, placeholders and stray replies). Total 22.

- **Conflicts (AI track):** no approved source for any AI expectation (AC-01, G-001); first-message entities (AC-02 = CF-02); fee statement vs behavior (AC-03 = CF-07); "scheduled" payment vs immediate (AC-04 = CF-06); handoff wording, UI and host (AC-05 = CF-05, CF-09, G-019); keyword payment above balance (AC-06 = CF-10, BG-H7); technical thresholds 0.7, 0.4 and 2 not business-approved (AC-07 = G-008); README vs actual search scope (AC-09 = BG-H5); weak PERSON extraction noted in `config.yml` (AC-10).
- **Training-data and data issues (no knowledge base exists):** 23 out_of_scope examples and no approved refusal list (KB-01, G-004); payload-driven intents have no NLU examples (KB-02); random per-sender data (KB-04, G-023); defective or unused scripted text (KB-05); versions not exposed (KB-06, G-030).
- **Missing thresholds and run counts:** `Threshold Required` on 49 rules; `Runs Required` on 62 rules; the 14 zero-tolerance rules need only a run count. None is proposed (G-005, G-008, G-010, G-011).
- **Missing sources of truth:** approved requirement document, business-confirmed intent labels for paraphrase and out-of-scope sets, refusal and unsupported-task lists, approved wording, fee and payment behavior, amount and date limits, handoff target, authentication boundary, security, safety, privacy and retention policy, outage behavior, latency targets, database access method for side-effect checks.
- **Undefined fallback, refusal and handoff behavior:** core fallback text (UF-01), non-English input (UF-02), bare yes/no and stale buttons (UF-03), other intents in a form (UF-04), form-switch edge cases (UF-05), abusive and distress input (UF-06), handoff target (UF-07), boundary amounts and dates (UF-08), outage and restart behavior (UF-09), cancel and correction mid-form (UF-10).
- **Unobservable behavior:** intent, confidence and entities (the parse and tracker endpoints are reachable without a token, but using them is an open access-policy decision, G-035); slot values; custom action calls; cause of the silent no-reply (action-server log not inspected); model and training versions; action server and Duckling failure injection; database content until access is confirmed.
- **Categories skipped:** AI-GRND, AI-RAG, AI-HALL (generative), AI-LANG, prompt-injection and jailbreak parts of AI-SEC; no LLM-as-Judge use.
- **Questions for the business owner (22, of which 18 to 22 are new):** see `ai/ai-gap-analysis.md` section 8. The most important: approved requirement source (G-001); accepted accuracy, pass-rate and run counts; refused-topic list; whether first-message entities fill forms (CF-02); fee and payment scheduling (CF-07, CF-06); handoff target (CF-05, CF-09); sender isolation and authentication (G-006); confirmation of AI-TOOL-001 and AI-TOOL-002 as zero tolerance; retention policy (G-028); outage behavior (G-012); latency targets (G-010).

Earlier AI-related items noted by business-rule-analyzer (NLU thresholds, 0.7, 0.4, 2-failure limit, CF-02, sender isolation, injection-like input, handoff, outage) are all covered above.

<!-- AI-GAPS:END -->
