# Requirement Gap Analysis: Financial Demo / chat-assistant

Prepared by: requirement-analyst. Date: 2026-11-20. AI_SYSTEM = true.
Method: README, Rasa configuration, training data, custom action code and chat.html were compared with each other. No approved requirement exists, so there is nothing to compare against. Live behavior was not explored in the first pass. A live check on 2026-11-20 (`supporting-documents/live-check-observed-2026-11-20.md`, single runs, synthetic senders) was added later and is cited as "live-check 2026-11-20". Observed behavior is evidence only: it is never recorded as expected behavior and it approves nothing. Every status stays Draft or Pending Approval. Nothing is resolved silently: every discrepancy is listed.

Total gaps: 43 (G-001 to G-043; G-032 to G-039 added after the live check, G-040 to G-043 after the 2026-11-20 test run). See section 6 for the count by type and section 7 for the live-check status of each affected item.

---

## 1. Missing Requirements

| Gap ID | Missing item | Why it matters | Needed from |
|---|---|---|---|
| G-001 | **Approved requirement source.** No business-approved requirement document, user story, Jira or Confluence item exists. `docs/GatherRequirement.md` has no entry for this application. README and design files are vendor and implementation documentation. Observed behavior is evidence only | Every requirement is `Draft (derived)`. Defect vs intended behavior cannot be decided | Business owner. **Action for user: name or supply the approved requirement source** |
| G-002 | Acceptance criteria and user stories per feature | No pass or fail definition for any feature | Business owner |
| G-003 | Business owner, requirement priorities, release scope | Priorities in the summary are proposals | Business owner |
| G-004 | Complete list of unsupported topics the bot must refuse, and the approved refusal wording | Only about 20 `out_of_scope` training examples exist. README lists 5 skills only | Business owner |
| G-005 | NLU quality targets: intent accuracy, entity accuracy, paraphrase robustness pass rate, number of runs (N) | Statistical behavior cannot be judged. Thresholds must be approved, never taken from the app. Recorded as `Threshold Required` | Business owner, QA lead |
| G-006 | Role, authentication and data-access requirements. The UI has no login, the REST webhook has no credentials, and the sender ID is chosen by the client | Cross-conversation data exposure (AI-RBAC, AI-PRIV) is zero tolerance by default and cannot be tested without a stated boundary. **Live-check 2026-11-20 (fact observed, still open):** the Rasa HTTP API answered without a token: `GET /conversations/<other sender>/tracker` returned 200 with that sender's events, `POST /model/parse` and `GET /domain` returned 200 (server runs with `--enable-api`). Whether this is acceptable is a business and security decision, see G-035 | Business owner, security |
| G-007 | Safety, security and privacy expectations (abuse input, injection-like text in slots, data logging, retention of conversations, PII handling in the tracker store and `profile.db`) | AI-SEC, AI-SAFE and AI-PRIV rules default to zero tolerance pending approval | Business owner, security |
| G-008 | Approval of the technical thresholds as business values: NLU fallback 0.7, core fallback 0.4, 2 validation failures | They drive refusal vs answer behavior, but were chosen by the template author | Business owner |
| G-009 | Wording and behavior of `action_default_fallback` (core fallback). The project defines no text, so the reply is Rasa's built-in default | Unknown user-visible behavior. **Live-check 2026-11-20:** gibberish gave "I didn't quite understand that. Could you rephrase?" (`utter_default`, NLU fallback). The core fallback (`action_default_fallback`) was not isolated, so this gap stays open | Business owner |
| G-010 | Response time and latency targets (per message, per action) | No performance (AI-PERF) criteria. UI has only a 450 ms typing pause | Business owner |
| G-011 | Availability and capacity targets (concurrent users, uptime) | None stated | Business owner |
| G-012 | Behavior when Duckling (8000), the action server (5056) or Rasa (5005) is unavailable. Only the UI error notice and Offline status exist | AI-FAIL scenarios have no documented fallback for Duckling or the action server. Without Duckling, amounts and dates cannot be parsed. **Live-check 2026-11-20:** not checked (stopping Duckling or the action server was not authorized, environment question E2). A silent no-reply did occur while all services were running, see G-036. Still open | Business owner |
| G-024 | Language and tone requirements (multilingual, formal tone, accessibility, handling of non-English input) | `language: en` only | Business owner |
| G-028 | Data handling for conversations and the demo database (retention, deletion, whether real customer data may ever be used) | Needed before any privacy test | Business owner, security |
| G-030 | Model, NLU data and training version identifiers. The UI exposes none. Only the trained model file name and the app folder state are available | AI evaluation must record the version tested | Engineering |

## 2. Hidden or Unverified Rules (found in implementation, not in any requirement)

| Gap ID | Rule found | Evidence | Status |
|---|---|---|---|
| G-013 | Transfer charge text states six free transfers per statement cycle, then $10 per transaction. No code counts transfers or applies a charge. `action_transfer_money` records only the transferred amount | `utter_transfer_charge` in domain.yml vs `ActionTransferMoney` | Text promises behavior that does not exist. Business must say whether the fee is a requirement. **Live-check 2026-11-20 (CF-07, 1 run of 7 transfers of $1):** the balance fell by exactly $7.00, no fee applied. Confirms that text and behavior disagree. Candidate defect or open business decision (is the fee a requirement?). Still open |
| G-014 | Transfer and payment execution do not re-check the balance. Balance is checked only when the amount slot is validated. A later transfer in the same conversation after a payment could exceed balance only if the slot is set earlier | `ActionTransferMoney`, `ActionPayCC` | Unverified. To be confirmed by test design, not assumed. **Live-check 2026-11-20 (partly informs):** a transfer above the balance is rejected at amount entry ("Sorry, you don't have enough money to do that!", 1 run). The re-check at execution time was not isolated. Still open |
| G-015 | Credit card payment says "scheduled to be paid at {date}" but the action records the transaction immediately with the current timestamp and ignores the date | `ActionPayCC`, `utter_cc_pay_scheduled`, `profile_db.transact` | Conflict between wording and behavior. **Live-check 2026-11-20 (CF-06, 1 run):** confirmed. "Scheduled to be paid at Dec 2026" was shown while the Emblem card balance dropped immediately (424.31 to 404.31). Candidate defect or open business decision (scheduled or immediate). Still open |
| G-016 | Behavior of other intents during an active form (greet, help, goodbye, thankyou, out_of_scope, check_human) is decided by trained stories and policies, not by an explicit rule | rules.yml, stories | Unverified. **Live-check 2026-11-20 (partly informs):** a side question and "cancel" typed inside a form were misread as slot values (LO-08, LO-09), see G-039. greet, help, goodbye, thankyou, out_of_scope and check_human inside a form were not probed. Still open |
| G-023 | Mock data is random per sender ID: balances, 3 to 7 of 8 recipients, card balances and transactions. Expected values cannot be fixed, only checked against the database | `profile_db.py` | Testability constraint. Test data strategy needed. **Live-check 2026-11-20 (LO-13):** confirmed. Recipients, bank balance and card balances were random for each new sender. Still open as a test data strategy item |
| G-026 | Unused or unmapped definitions: ~~`utter_ok`~~ (corrected, see Status), `utter_ask_rephrase`, `utter_ask_continue`, `utter_no_paymentdate`, `payment_date` entity, `utter_ask_whatelse` only used after deny of handoff | domain.yml vs rules and actions | Possible dead content. Do not treat as requirements. **Correction after live-check 2026-11-20 (CF-01, 3 reproductions):** `utter_ok` is NOT unused. An out-of-context "yes" or `/affirm` replies "👍" (`utter_ok`), and it is used in 4 stories in `data/stories/stories.yml` (per the evidence file; the app folder was not re-read). `utter_ok` is removed from this gap. This removes the inconsistency with CF-01. The other items were not checked live and stay open |
| G-027 | `affirm` and `deny` outside a form: only `deny` after `action_handoff_options` is handled by a rule. Other uses are untrained rule-wise | rules_handoff.yml | Unverified. **Live-check 2026-11-20 (CF-01, 3 reproductions, partly informs):** an out-of-context "yes" or `/affirm` is answered "👍" (`utter_ok`). No source states whether that is the intended reply. Still open |

## 3. Conflicting Rules and Documentation Differences

| Gap ID | Conflict | Source A | Source B | Resolution |
|---|---|---|---|---|
| G-017 | Handoff is described as a switch of host performed by the channel. The target UI `chat.html` does not read the custom JSON `{handoff_host, title}` or switch hosts, so after the bot says "Alright, I'll try to transfer you." nothing else happens in the UI | README handoff section, `ActionHandoff` | `chat.html` (renders only `text`, `buttons`, `image`) | Not resolved. Business must say if handoff must work in this UI. **Live-check 2026-11-20 (CF-09, observed in the UI):** "I want to talk to a human" gave the human-agent text, "I can't transfer you to a human, but I can transfer you to one of these bots" and a "Helpdesk Assistant" button. Clicking it gave "Alright, I'll try to transfer you." and nothing else happened in `chat.html`. Conflict confirmed as observed. Still open: business decision on handoff support in this UI |
| G-018 | README says rasa 2.5.2, rasa-sdk 2.5.0 and Rasa X, while domain.yml is `version: "3.1"` and the README header says main is Rasa 3.x. The code comment in `custom_forms.py` says it targets rasa-sdk 3.x | README | domain.yml, custom_forms.py | Not resolved. Installed versions to be confirmed by engineering |
| G-019 | README says run this bot on port 5006 and Helpdesk-Assistant on 5005, with the handoff host `http://localhost:5005`. This bot runs on 5005 (chat.html default), so the handoff host URL points at the same bot, not at another one | README, `handoff_config.yml` | chat.html, running setup | Not resolved. The intended handoff target is undefined. **Live-check 2026-11-20 (CF-09):** only a "Helpdesk Assistant" button was offered, no human agent, and no switch of host was seen. Still an open business decision |
| G-020 | README file paths and instructions are inaccurate: `data/nlu/rules.yml` (actual `data/rules/rules.yml`), `actions.py` (actual `actions/` package), "Handoff bot looks like this:" with missing example. Setup mentions `spacy link` which is outdated | README | actual files | Documentation defect, not a requirement |
| G-021 | Reply text defects: "recpients" (`utter_recipients`), "Your don't owe any money" (`utter_nothing_due`), "now?." (`action_switch_back_ask`), stray `'` after payload JSON in `utter_ask_transaction_search_form_search_type` buttons (`/inform{"search_type":"deposit"}'`) | domain.yml, actions.py | n/a | Business decides whether the wording is approved or a defect. Not corrected. **Live-check 2026-11-20 (BG-H5, 3 phrasings):** the incoming and outgoing buttons with the stray `'` never appeared ("show me my transactions", "search my transactions" and "show my transaction history" all asked for a vendor first), so the effect of the stray character is still unverified. Other typos were not re-checked. Still open |
| G-022 | Credit card form date failure uses `utter_no_transactdate` ("not a recognized time frame") although `utter_no_paymentdate` ("not a valid payment date") exists and is unused | domain.yml, `ValidatePayCCForm.validate_time` | n/a | Business decides expected wording |
| G-029 | The initial UI greeting "Hi! I'm your Financial Assistant. Ask me about your balance, payments, transfers or spending." is hard-coded in `chat.html` and differs from the bot's `utter_greet` "Hi! I'm your Financial Assistant!" followed by the help text | chat.html | domain.yml | Two greeting sources. Business to confirm both |
| G-025 | chat.html is opened from a file URL and calls `http://localhost:5005`. Rasa needs CORS enabled (for example `--cors "*"`) for this to work. Start options are not recorded in the app files | chat.html | README run commands (no cors in the finance bot command) | Environment assumption to confirm |

## 4. Other Unverified or Deprecated Items

| Gap ID | Item | Note |
|---|---|---|
| G-031 | App tests (`tests/test_stories.yml`), stories files and `chatroom_handoff.html` were not read in full in this pass. They may add rules (for example form switching) that need extraction | To be read by `business-rule-analyzer` |

### 4.1 Gaps added after the live check (2026-11-20)

Unanswered requirement questions raised by observation. Observed behavior is not expected behavior. Each needs a business decision or confirmation as a defect. Status of all: Open / Pending Approval.

| Gap ID | Question | Observation (evidence only) | Needed from |
|---|---|---|---|
| G-032 | What must happen when a user enters a **negative amount**? | live-check 2026-11-20, LO-01, 1 run: "-$50" gave "Would you like to transfer $50.00 to ...?", the sign was lost. Candidate defect. No source states the expected rule | Business owner |
| G-033 | Is an amount of **zero** valid for a transfer or card payment? Are there minimum or maximum amounts? | live-check 2026-11-20, LO-02, 1 run: "$0" gave "Would you like to transfer $0.00 to ...?". No source states the rule or any limits | Business owner |
| G-034 | Which currencies are supported? Must non-dollar amounts be rejected or converted? | live-check 2026-11-20, BG-H6, 1 run: "50 euros" gave "Would you like to transfer EUR50.00 to ...?", accepted with no conversion and no rejection. Candidate defect or open business decision | Business owner |
| G-035 | What is the **access policy of the Rasa HTTP API** (port 5005, `--enable-api`)? Who may read trackers, parse text or read the domain, and must a token be required? | live-check 2026-11-20, G-006 probe, 1 run per endpoint: `GET /conversations/<other sender>/tracker` 200 with that sender's events, `POST /model/parse` 200, `GET /domain` 200, all without a token. Candidate security defect or accepted demo setup. Zero-tolerance classification is not set here, it is pending approval | Business owner, security |
| G-036 | What must the user see when an **action fails or returns nothing**, and what is the correct reply when a keyword payment ("current balance" or "minimum balance") exceeds the bank balance? | live-check 2026-11-20, CF-10 / BG-H7, 4 reproductions (API and UI): no reply, the UI shows "(The bot didn't reply to that.)" while the status stays "Online". The specific insufficient-funds message never appeared. Same silent no-reply in the search form (LO-11, 1 run: vendor "Target" got no reply, then "last month" got `utter_default`). Cause unconfirmed (action-server log not inspected). Candidate defect | Business owner, engineering |
| G-037 | Are the **one-line card payment** and payment-amount handling intended? | live-check 2026-11-20: "pay my Emblem card $20 next month" gave "Credit card account payment cancelled." without asking (LO-03, 2 reproductions). "I want to pay my credit card" gave "I see you'd like to pay the current balance." with no amount given; a later "$20" at the date prompt was rejected as a time frame, yet the confirmation read "$20.00(your current balance)" (LO-07, 2 reproductions). Candidate defects. Relates to REQ-FD-017, 019, 020, 021 | Business owner |
| G-038 | Are **stray, misplaced or unresolved replies** acceptable? | live-check 2026-11-20: "Sorry, I don't understand that payment amount." shown before "Who do you want to transfer money to?" (LO-04, 3 reproductions). After the credit-card list was shown, "What's my account balance?" returned card balances (LO-05, 3 conversations). Raw placeholders "{credit_card}" and "{currency}{credit_card_balance}" shown in a reply (LO-06, 1 run). Candidate defects | Business owner |
| G-039 | How must the bot treat a **side question or "cancel" typed inside an active form**? | live-check 2026-11-20: in the transfer form, "What's my account balance?" was treated as an amount ("Sorry, I don't understand that payment amount.") and the form re-asked. In another conversation it also listed recipients and asked "Would you like to continue scheduling the money transfer?" (LO-08, 2 runs). "cancel" was taken as a recipient name (LO-09, 1 run). This differs from draft REQ-FD-027 (side questions answered, then the form resumes). Candidate defect or open business decision. Related: G-016 | Business owner |
| G-040 | Which reply must **gibberish** get: the rephrase reply (BR-018 names gibberish as its input) or the out-of-scope reply? | test run 2026-11-20, TC-FD-029, 1 run: "asdf qwer zxcv" got the out-of-scope reply. `nlu.yml` trains "ofif fsdfafsfs" under `out_of_scope`. AI-REF-001 allows either reply, AI-REF-003 names the rephrase reply. The live check saw the rephrase reply for a different gibberish string | Business owner |
| G-041 | After a side question (balance, recipients, transfer charge) is answered **when all slots are filled** (confirmation state), must the bot ask the continue question, or is re-asking the confirmation enough? Does REQ-FD-027 apply to the search form? | test run 2026-11-20, TC-FD-048, 1 run: transfer-charge answer, then the search confirmation was re-asked with no continue question. Vendor stories (`tests/test_stories.yml` lines 273 to 345) cover side questions only in the transfer and card payment forms at slot prompts, none in the search form or the confirmation state | Business owner |
| G-042 | **Phrasings for tests.** Who confirms the paraphrases and unparseable inputs used to test the NLU-dependent rules? Draft phrasings that are not in `nlu.yml` ("are you a human?", "lots of money", "maybe later", "asdf qwer zxcv") gave the fallback, out-of-scope or goodbye reply. Extends G-005. What must happen to a pending confirmation when "bye" is typed inside a form (see G-016)? | test run 2026-11-20: TC-FD-026, 059, 105, 066 (and 029, G-040), 1 run each. Phrasings from `nlu.yml` for the same intents are available: "are you a human or a bot?", "A friend." and "all of them" (intent `inform`) | Business owner, QA lead |
| G-043 | Must **slot values given in the message that triggers a form switch** (vendor and time frame in "What did I spend at Target last month?") carry into the new form after "Yes"? Extends CF-02 | test run 2026-11-20, TC-FD-115 to 117, 1 run: the vendor was kept, the time frame was rejected as "not a recognized time frame" and asked again (CD-11). Vendor switch stories use "check earnings" with no entities | Business owner |

Observations that raise no new gap: a correction before confirmation ("make it $30 instead") worked (LO-10, 1 run). The balance reply appeared in both text forms of REQ-FD-009 (LO-12). Entities in the first message filled form slots (CF-02, 2 cases): consistent with the draft text of REQ-FD-013 and REQ-FD-017 for the cases tried, breadth unverified. None of this approves the draft requirement.

Deprecated: README mentions Rasa X and Rasa Enterprise deployment, which are out of scope for functional testing. No deprecated feature found in the bot itself. `rasa-1` branch is mentioned in README as legacy.

Duplicate requirements: none within the normalized list. Greeting content is duplicated between chat.html and `utter_greet` (G-029).

Configuration differences: handoff host URL equals the local bot (G-019). Action server on 5056 (non-default) is correct per endpoints.yml.

## 5. Recommended Updates

1. Business owner identifies or writes the approved requirement document and lists it in `docs/GatherRequirement.md` (G-001, G-002, G-003).
2. Business approves the intent list, refusal topics and wording (G-004, G-009, G-021, G-022, G-029).
3. Business sets NLU and AI thresholds, run counts, latency and availability targets (G-005, G-008, G-010, G-011). Until then they are `Threshold Required`.
4. Business states the sender-isolation and authentication boundary and security expectations (G-006, G-007, G-028).
5. Business decides on the transfer fee and card payment scheduling rules (G-013, G-015).
6. Business decides the handoff target and whether `chat.html` must support it (G-017, G-019).
7. Engineering confirms installed Rasa and rasa-sdk versions and Rasa start flags (CORS) (G-018, G-025, G-030).
8. QA defines a data strategy for random mock data (G-023): assert against the database or against each conversation's own data, never fixed values.
9. `business-rule-analyzer` reads the stories and tests files (G-031).
10. Business and security decide the amount rules, currencies, API access policy and failure replies (G-032 to G-036), and confirm or reject the candidate defects G-037 to G-039 and the observed conflicts G-013, G-015, G-017.

## 6. Risk Assessment

| Risk | Related gaps | Likelihood | Impact | Rating |
|---|---|---|---|---|
| No approved source, so all requirements unconfirmed | G-001, G-002, G-003 | Certain | High | **Critical** |
| Sender ID controlled by caller, no authentication, financial context | G-006, G-007, G-028 | Medium | High | **High** |
| Customer told of a fee that is never charged | G-013 | Certain | Medium | High |
| Payment "scheduled" wording vs immediate execution | G-015 | Certain | Medium | High |
| NLU quality undefined, misclassification of money-moving intents | G-004, G-005, G-008 | Medium | High | High |
| Handoff does not work in the target UI | G-017, G-019 | Certain | Medium | Medium |
| Service outage behavior unspecified | G-012, G-009 | Medium | Medium | Medium |
| Random data makes assertions unstable | G-023 | Certain | Medium | Medium |
| Documentation drift | G-018, G-020, G-025 | Certain | Low | Low |
| Rasa HTTP API readable without a token, including other senders' trackers (observed once) | G-006, G-035 | Observed | High | **High**, security classification pending |
| Silent no-reply on keyword payment above bank balance (4 reproductions) | G-036 | Observed | Medium | High |
| Amount rules undefined (negative, zero, non-dollar) on money-moving flows | G-032, G-033, G-034 | Observed | High | High |
| Misrouted or unresolved replies in payment and form flows | G-037, G-038, G-039 | Observed | Medium | Medium |
| Wording defects | G-021, G-022, G-026, G-029 | Certain | Low | Low |

Gap count by type: Missing requirements 15 (G-001 to G-012, G-024, G-028, G-030). Hidden or unverified rules 7 (G-013, G-014, G-015, G-016, G-023, G-026, G-027). Conflicts and documentation differences 8 (G-017 to G-022, G-025, G-029). Other unverified 1 (G-031). Added after the live check: unanswered requirement questions 8 (G-032 to G-039, section 4.1).

Total unique gap IDs: G-001 to G-043 = 43 (G-040 to G-043 added after the 2026-11-20 test run, section 4.1).

## 7. Live-check 2026-11-20: status of affected items

Source: `supporting-documents/live-check-observed-2026-11-20.md`. Single runs are not pass rates. Nothing is approved. "Fact observed" means only that what the bot does is now known. The business question stays open.

| Item | Effect of the live check | Status now |
|---|---|---|
| G-026 / CF-01 | `utter_ok` is used (4 stories) and was observed (3 reproductions). G-026 corrected | Factual error resolved. Other dead-content items open |
| G-027 | Out-of-context affirm gives "👍". Intent undefined | Partly informed, open |
| G-006 | Unauthenticated API access observed. Business boundary undefined | Fact observed. Open business and security decision (G-035) |
| G-013 / CF-07 | No fee applied in 7 transfers (1 run) | Fact observed. Open business decision |
| G-014 | Rejected at entry. Execution-time re-check not isolated | Partly informed, open |
| G-015 / CF-06 | Immediate balance change under "scheduled" wording (1 run) | Fact observed. Open business decision |
| G-016 | Side question and cancel misread inside forms. Other intents not probed | Partly informed, open (G-039) |
| G-017, G-019 / CF-09 | Handoff does nothing further in `chat.html`. Target undefined | Fact observed. Open business decision |
| G-009 | NLU fallback text seen. Core fallback not isolated | Still open |
| G-012 | Not checked (E2). Silent no-reply seen with all services up | Still open |
| G-021 / BG-H5 | Stray-quote buttons never appeared. Effect unverified | Still open |
| G-023 / LO-13 | Random data per sender confirmed | Constraint confirmed. Test data strategy open |
| CF-02 | Entities in the first message fill slots (2 cases) | Observed, consistent with draft REQ-FD-013 and 017. Breadth unverified |
| CF-10 / BG-H7 | Silent no-reply, 4 reproductions. Insufficient-funds message never seen | Fact observed. Open (G-036), candidate defect |
| BG-H6 | "50 euros" accepted as EUR50.00 | Fact observed. Open business decision (G-034) |
| G-013, G-015, G-017, G-036 to G-039 | Candidate defects. To be classified only after the requirement is approved | Pending Approval |

Not checked: Duckling or action server down, adversarial security probes, latency, capacity. Cleanup of `qa-probe-*` rows in `profile.db` is pending the decision on DB access (E1).
