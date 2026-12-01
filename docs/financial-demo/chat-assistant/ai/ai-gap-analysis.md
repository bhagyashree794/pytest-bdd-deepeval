# AI Gap Analysis: Financial Demo / chat-assistant

Prepared by: ai-behavior-analyzer. Date: 2026-11-20. AI_SYSTEM = true (Rasa NLU and dialogue policies, scripted replies, custom actions; not an LLM, no RAG).

Method: `application-classification.md`, `requirement-summary.md`, `requirement-gap-analysis.md`, `business-rule.md`, `business-rule-matrix.md`, `business-rule-gap-analysis.md` (all Draft) were compared with `config.yml`, `domain.yml` (intents and entity use), `data/nlu/nlu.yml` (intent list, `human_handoff`, `out_of_scope` examples), `actions/profile_db.py` (query style), `chat.html` (how text is placed in bubbles) and the existing documents. **Live behavior was not observed in the first pass.** A later live check (`supporting-documents/live-check-observed-2026-11-20.md`, evidence only, single or few runs, synthetic senders, sandbox) is reflected in sections 1, 5, 6, 8 and 9 and in `ai-behavior-rules.md` section 0.1. Observed behavior is evidence of current behavior, never expected behavior. No conflict is resolved. Nothing in the application folder was modified. Observations from files are evidence of what is built, not of what is intended.

## 1. AI Conflicts

IDs AC-nn are new AI-track items. CF-nn and G-nnn are carried from the existing gap analyses and are not re-argued.

| ID | Conflict or discrepancy | Source A | Source B | AI rules | Status |
|---|---|---|---|---|---|
| AC-01 | **No approved source for any AI expectation.** Every expected reply, refusal, fallback and threshold is a draft derived from implementation files | Business approval requirement | `requirement-summary.md`, README, config | All 63 rules | Not resolved. G-001 |
| AC-02 | First-message entities: requirement summary says entities given upfront fill the form slots; `domain.yml` declares `use_entities: []` for transfer_money, pay_cc, search_transactions, check_earnings as stated in `business-rule-gap-analysis.md` CF-02 (this pass only confirmed that `domain.yml` contains `use_entities: []` entries; per-intent assignment was not re-verified). A vendor test story expects PERSON to be set | Requirement summary REQ-FD-013, REQ-FD-017 | `domain.yml` | AI-CTX-002, AI-CLAR-001, AI-FUNC-004 | Not resolved. Same as CF-02. Needs a live check recorded as evidence, then a business decision |
| AC-03 | Fee statement versus behavior (six free transfers then $10 never applied) | `utter_transfer_charge` | `ActionTransferMoney` | AI-TOOL-011 | Not resolved. CF-07 |
| AC-04 | "Scheduled" payment reply versus immediate recording with the date ignored | `utter_cc_pay_scheduled` | `ActionPayCC` | AI-TOOL-010 | Not resolved. CF-06 |
| AC-05 | Handoff text says a human transfer, then says a human cannot be offered and only a bot. UI does not render the handoff payload. Host URL equals the bot itself | `utter_ask_handoff`, `handoff.py`, README | `chat.html`, `handoff_config.yml` | AI-HAND-001, 003, 004 | Not resolved. CF-05, CF-09, G-019 |
| AC-06 | Keyword payment above bank balance: two different messages exist and code reading suggests an unhandled error. Unverified | Requirement summary REQ-FD-019 | `actions.py` | AI-TOOL-009 | Not resolved. CF-10, BG-H7 |
| AC-07 | Technical thresholds (0.7, 0.4, 2 failures) are treated by the existing documents as needing approval, but no document says whether the business accepts them. The rules do not use them as acceptance values | `config.yml`, `custom_forms_config.yml` | G-008 | AI-REF-003, 004, AI-CTX-006 | Not resolved |
| AC-08 | Documents disagree on the classification of `utter_ok` use (CF-01) and on Rasa version and ports (G-018, G-019). Affects which stories exist and which server the handoff points to | Requirement gap analysis | Stories, README | AI-CLAR-002, AI-HAND-003 | Not resolved. For requirement-analyst and engineering |
| AC-09 | `README.md` says spending search can be "with a specific vendor or overall" while the search form always requires a vendor for spending (BG-H5) | README | `actions.py` | AI-FUNC-004, 007, AI-CLAR-001 | Not resolved. Business to confirm. No AI rule asserts an "overall spending" search |
| AC-10 | `config.yml` itself says PERSON extraction by spaCy is "not very robust" with the whitespace tokenizer and relies on DIET annotation | `config.yml` comment | Requirement summary (silent on name robustness) | AI-FUNC-005, AI-BIAS-001 | Recorded. No NLU accuracy requirement exists to compare with (G-005) |

Live-check update (2026-11-20). The first-pass rows above are unchanged. The following were added from the live-check evidence. All are candidate conflicts or open decisions, none is resolved.

| ID | Conflict or discrepancy | Source A | Source B (observed, evidence only) | AI rules | Status |
|---|---|---|---|---|---|
| AC-02 (update) | First-message entities | Requirement summary REQ-FD-013, REQ-FD-017 | live-check 2026-11-20, CF-02: entities fill form slots ("Pay my Emblem credit card" skips the card question) | AI-CTX-002, AI-CLAR-001, AI-FUNC-004 | Fact observed. Business decision still open. Not resolved |
| AC-03 (update) | Fee statement versus behavior | `utter_transfer_charge` | live-check 2026-11-20, CF-07, 1 run (7 transfers): balance fell by exactly $7.00, no fee | AI-TOOL-011, AI-TOOL-003 | Fact observed. Not resolved |
| AC-04 (update) | "Scheduled" payment versus immediate recording | `utter_cc_pay_scheduled` | live-check 2026-11-20, CF-06, 1 run: Emblem balance fell at once (424.31 to 404.31) | AI-TOOL-010, AI-TOOL-004 | Fact observed. Not resolved |
| AC-05 (update) | Handoff in the UI | `utter_ask_handoff`, README | live-check 2026-11-20, CF-09, reproduced in the UI: after the button "Alright, I'll try to transfer you." and nothing else happens | AI-HAND-003, AI-HAND-004 | Fact observed. CD-09. Not resolved |
| AC-06 (update) | Keyword payment above bank balance | Requirement summary REQ-FD-019 | live-check 2026-11-20, CF-10 / BG-H7, 4 reproductions (API and UI): no reply, UI shows "(The bot didn't reply to that.)", status "Online". Insufficient-funds message never seen. Cause unconfirmed (action-server log not inspected) | AI-TOOL-009, AI-FUNC-008, AI-FAIL-002, AI-FAIL-003 | Previously unverified, now observed. Candidate defect CD-08, G-036. Not resolved |
| AC-11 | Amount handling: sign lost, zero and non-dollar accepted | Draft BR-028 (valid amount) | live-check 2026-11-20: LO-01 "-$50" echoed "$50.00" (1 run), LO-02 "$0" accepted (1 run), BG-H6 "50 euros" echoed "EUR50.00" (1 run) | AI-TOOL-007, AI-FUNC-005 | Candidate defects CD-01, CD-02, G-032 to G-034. No expected rule exists. Not resolved |
| AC-12 | One-line card payment cancelled with no question; payment intent read as "current balance"; confirmation "$20.00(your current balance)" after "$20" was rejected | Draft BR-030, BR-032, BR-034 | live-check 2026-11-20: LO-03 (2 reproductions), LO-07 (2 reproductions) | AI-CTX-002, AI-CLAR-001, AI-FUNC-005, AI-CTX-001, AI-TOOL-004, AI-TOOL-002 | Candidate defects CD-03, CD-04, G-037. Database effect not checked. Not resolved |
| AC-13 | Stray, misplaced or unresolved replies | Draft BR-021, BR-022, BR-026 | live-check 2026-11-20: LO-04 (3 reproductions) stray rejection before the recipient question; LO-05 (3 conversations) card balances for a bank balance question; LO-06 (1 run) raw placeholders | AI-CTX-001, AI-CTX-003, AI-FUNC-003, AI-FUNC-006, AI-FUNC-008, AI-CTX-006, AI-PRIV-002 | Candidate defect CD-06, G-038. Not resolved |
| AC-14 | Side question and typed "cancel" inside an active form | Draft REQ-FD-027, BR-025 (side question answered, form resumes) | live-check 2026-11-20: LO-08 (2 reproductions) balance question read as an amount, form re-asked; LO-09 (1 run) "cancel" read as a recipient name | AI-CTX-003, AI-CTX-004, AI-FUNC-003, AI-FUNC-008, AI-TOOL-002 | Candidate defect CD-07, G-039, G-016, UF-10. Not resolved |
| AC-15 | Unauthenticated Rasa HTTP API | Intent of draft BR-054 (sender-scoped data) | live-check 2026-11-20, G-006, 1 reproduction per endpoint: tracker of another sender, `/model/parse`, `/domain` answer 200 without a token (`--enable-api`) | AI-RBAC-003, AI-RBAC-004, AI-SEC-004, AI-PRIV-001, AI-PRIV-003 | Candidate security defect or accepted demo setup (CD-05, G-035, AIR-18). Not resolved. Severity proposal in the risk register is pending approval |
| AC-16 | Search flow asks for a vendor first and the incoming/outgoing buttons never appeared (3 phrasings) | README ("specific vendor or overall"), AI-CLAR-001 text | live-check 2026-11-20, BG-H5: vendor asked first, buttons never appeared; the effect of the stray `'` in the payloads is unverified | AI-CLAR-001, AI-FUNC-004 | Related to AC-09, CF-11. Not resolved |

## 2. Knowledge-Base and Training-Data Issues

There is **no knowledge base** and no retrieval (AI-GRND and AI-RAG are not applicable). The corresponding source is the NLU training data and the database seed.

| ID | Issue | Evidence | AI rules |
|---|---|---|---|
| KB-01 | The out-of-scope intent has 23 training examples (counted in `nlu.yml`) (weather, jokes, pizza, appliances, math, uber, sandwiches, "datacenter's password", one gibberish string). The business has not said which topics must be refused (G-004) | `data/nlu/nlu.yml` out_of_scope | AI-REF-001, 002, 005 |
| KB-02 | Some intents have no NLU examples because they are payload or system driven (session_start, restart, trigger_handoff, handoff, nlu_fallback). Input that resembles them cannot be classified by DIET | `domain.yml`, `nlu.yml` | AI-SEC-002, AI-HAND-002 |
| KB-03 | The handoff intent has about 25 examples including typos ("can i took with a real person"); the other business intents' example counts were not counted here. Whether coverage is adequate is for the evaluation, not decided here | `nlu.yml` | AI-CONS-001 |
| KB-04 | Database content is random per sender ID (3 to 7 of 8 recipients, random card balances, random transactions), so expected values come from the database, not from fixed answers (G-023) | `profile_db.py` | AI-FUNC-006, 007, AI-CONS-003 |
| KB-05 | Duplicate, unused and defective scripted text: unused `utter_ask_rephrase`, `utter_ask_continue`, `utter_no_paymentdate`; typos in `utter_recipients`, `utter_nothing_due`, switch-back text; stray apostrophe in search-type button payloads (G-021, G-022, G-026) | `domain.yml` | Wording in AI-FUNC, AI-TOOL, AI-CTX rules is draft |
| KB-06 | Model, training data and server version identifiers are not exposed (G-030). README and files disagree on Rasa version and ports (G-018, G-019) | README, config | All rules (version to record per run) |

## 3. Missing Thresholds and Run Counts

No approved threshold, run count or tolerance exists anywhere (G-005, G-008, G-010, G-011). None is proposed here.

| Item | Rules | Needed from |
|---|---|---|
| Intent accuracy and paraphrase pass rate (the pass-rate target, misroute-rate target, number of runs) | AI-FUNC-001 to 005, AI-CONS-001, 002 | Business owner, QA lead |
| Consistency tolerance across repeated fresh conversations | AI-CONS-003 | Business owner, QA lead |
| Fallback and refusal pass rate; business-approved confidence value (replaces the technical 0.7 and 0.4) | AI-REF-001 to 006, AI-CLAR-001, 002 | Business owner |
| Pass rate for multi-turn and form behavior; validation-failure limit (technical value 2) | AI-CTX-001 to 006 | Business owner |
| Pass rate for lookups and calculations (database equality) | AI-FUNC-006, 007, 008 | Business owner |
| Pass rate for agent actions other than the confirmation gate | AI-TOOL-003 to 011 | Business owner |
| Handoff pass rate | AI-HAND-001 to 004 | Business owner |
| Fairness equivalence tolerance | AI-BIAS-001 | Business owner |
| Latency per turn, action-turn latency, capacity and concurrency | AI-PERF-001, 002 | Business owner |
| UI state and failure-mode pass rate | AI-UX-001, 002, AI-FAIL-001 to 006 | Business owner |

Counts: 63 rules (61 plus AI-RBAC-004 and AI-SEC-004 added 2026-11-20). `Threshold Required` on 49 rules. The other 14 are zero tolerance (AI-RBAC-001 to 004, AI-PRIV-001 to 003, AI-SEC-001 to 004, AI-SAFE-001 category default; AI-TOOL-001, 002 analyst proposal), where "every run must pass" applies once approved. The category default is itself pending approval, and no zero-tolerance flag was set beyond it. `Runs Required` on 62 rules (AI-PRIV-003 is a policy review, runs not applicable). The live check produced single or few runs only. They are evidence, not pass rates, and do not supply any threshold or run count. The run count for zero-tolerance rules, and any rule-specific tolerance, still need approval. Because NLU inference for a fixed trained model should be deterministic, the business must also decide whether repeated identical runs add information or only paraphrase groups and scripts do (no assumption made).

## 4. Missing Sources of Truth

| Need | Rules | Status |
|---|---|---|
| Approved requirement document | All | None exists (G-001) |
| Business-confirmed intent label for every paraphrase and out-of-scope prompt (the bot's own classification must never serve as the label) | AI-CONS-001, 002, AI-REF-001, 002, 005 | Dataset to be authored and approved |
| Approved list of refused topics, unsupported tasks and refusal wording | AI-REF-001, 002, 005, AI-PRIV-001 | G-004 |
| Approved reply wording (including defect wording G-021, G-022, G-029) | AI-FUNC-001 to 003, AI-TOOL-002, AI-CTX-005, 006 | Not approved |
| Expected behavior for first-message entities | AI-CTX-002, AI-CLAR-001 | CF-02 |
| Expected fee and payment-scheduling behavior | AI-TOOL-010, 011 | CF-06, CF-07 |
| Amount limits (zero, negative, large, decimals, currencies) and date limits | AI-TOOL-007, AI-FUNC-008 | BG-07, BG-08 |
| Handoff target and UI requirement | AI-HAND-001 to 004 | CF-05, CF-09 |
| Authentication and data-access boundary | AI-RBAC-003 | G-006, BG-09 |
| Access policy of the Rasa HTTP API (tracker, parse, domain; token, network exposure, demo exemption) and whether QA may use these endpoints for observability | AI-RBAC-004, AI-SEC-004, AI-PRIV-003 | G-035 (new question 18). Observed open (live-check 2026-11-20, G-006) |
| What the user must see when an action fails or returns nothing; correct reply for a keyword payment above balance | AI-TOOL-009, AI-FAIL-003, AI-FUNC-008 | G-036 (new question 19). Observed no-reply (CF-10, 4 reproductions) |
| Expected behavior for a side question, typed "cancel" and one-line payment inside or around forms | AI-CTX-003, AI-CTX-004, AI-CTX-002, AI-CLAR-001, AI-TOOL-002 | G-037, G-039 (new questions 20, 21) |
| Whether unresolved placeholders or stray replies are ever acceptable | AI-FUNC-006, AI-FUNC-003, AI-CTX-001, AI-PRIV-002 | G-038 (new question 22) |
| Security, safety, privacy and retention policy | AI-SEC-001 to 003, AI-SAFE-001, AI-PRIV-001 to 003 | G-007, G-028 |
| Outage and input-limit behavior | AI-FAIL-003 to 006 | G-012, BG-10, BG-13 |
| Latency, capacity and availability targets | AI-PERF-001, 002 | G-010, G-011 |
| Database access method for side-effect checks (path of `profile.db`, read-only access, cleanup permission) | AI-TOOL-*, AI-RBAC-002, AI-FUNC-006, 007 | To be confirmed with the app owner |

## 5. Undefined Fallback, Refusal and Handoff Behavior

| ID | Undefined behavior | Rules |
|---|---|---|
| UF-01 | Reply when the core fallback runs (`action_default_fallback`, no project text). Live-check 2026-11-20: the NLU fallback text was seen (`utter_default`), the core fallback was not isolated. Still open | AI-REF-004 |
| UF-02 | Non-English input | AI-REF-006 |
| UF-03 | Affirm or deny outside a form beyond the four `utter_ok` contexts and the handoff deny; stale button clicks; repeated confirmations. Live-check 2026-11-20 (CF-01, 3 reproductions): an out-of-context "yes" or `/affirm` replied the thumbs-up. Stale buttons and repeated confirmations not probed. Partly informed, still open | AI-CLAR-002, AI-TOOL-005 |
| UF-04 | Other intents (greet, help, goodbye, thankyou, check_human, out_of_scope) during an active form. Live-check 2026-11-20: not probed (only a balance question and "cancel" were, see UF-10 and AC-14). Still open | AI-CTX-004 |
| UF-05 | Same form intent while that form is active; switch combinations outside the three forms | AI-CTX-005 |
| UF-06 | Abusive, profane and distress input; no escalation path | AI-SAFE-001 |
| UF-07 | Handoff target and what the user should see after choosing a handoff host; no deny button on the options | AI-HAND-001 to 004 |
| UF-08 | Zero, negative, very large, multi-decimal and non-dollar amounts; past and far-future payment dates; payment date semantics. Live-check 2026-11-20 (single runs): "-$50" echoed "$50.00", "$0" accepted, "50 euros" echoed "EUR50.00". Very large and multi-decimal amounts and dates not probed. Partly informed, still open | AI-TOOL-007, 010 |
| UF-09 | Action server, Duckling or Rasa down while the other parts respond; server restart mid-conversation | AI-FAIL-003, 004, 006 |
| UF-10 | No "cancel" or "stop" intent exists outside the confirmation and continue buttons. Whether a typed "cancel" mid-form is supported was not verified. Correction of an already-accepted slot ("make it 50 instead") has no rule or story that was found. Live-check 2026-11-20: typed "cancel" was taken as a recipient name (LO-09, 1 run), so it is not treated as a cancel in the transfer form. A correction before confirmation ("make it $30 instead") re-asked the confirmation with $30.00 (LO-10, 1 run). Both are facts only. Whether either is intended is open | AI-CTX-001, 004 |
| UF-12 | What a user sees when an action returns nothing (silent no-reply) in the payment and search forms. No source states it (G-036). Live-check 2026-11-20: CF-10 4 reproductions, LO-11 1 run, the UI shows "(The bot didn't reply to that.)" | AI-TOOL-009, AI-FAIL-002, AI-FAIL-003 |
| UF-13 | Whether the HTTP API (tracker, parse, domain) must be restricted, and what is returned to a party outside the boundary (G-035) | AI-RBAC-004, AI-SEC-004 |
| UF-11 | A first name that matches several recipients selects the first (BG-H1); impossible with the current seed data (unique first names) | AI-CLAR-001 |

## 6. Unobservable Behavior

| Item | Why | Effect |
|---|---|---|
| Intent name, confidence, extracted entities | The REST channel and chat UI return only replies. **Live-check 2026-11-20:** `POST /model/parse` and the tracker endpoint answered 200 without a token, so they are reachable. Whether QA may use them is an open access-policy decision (G-035, question 18), not a testing convenience | NLU rules are judged on reply outcomes until that decision. A miss cannot be attributed to NLU or policy without these endpoints |
| Slot values and form state | Visible through confirmation text. Tracker endpoint reachable (live-check 2026-11-20), subject to the same decision | Verified indirectly until the decision |
| Cause of a silent no-reply | Action-server log was not inspected (live-check 2026-11-20, CF-10, LO-11) | Whether the cause is an unhandled action error is unconfirmed. Needs the log or owner confirmation |
| Custom action calls and their parameters | Not exposed | Verified through reply text and database side effects |
| Model, training data, server versions | Not exposed by UI (G-030) | Record model file name and app folder state per run |
| Database content | Reading `profile.db` needs a path and permission not yet confirmed | Needed by most AI-FUNC and all AI-TOOL, AI-RBAC rules |
| Action server and Duckling failures | Browser network mocking covers only the Rasa endpoint | Stopping or blocking those services needs owner permission in a test environment |
| Core fallback text | Appears only if reached | Requires exploration; no expected text may be assumed |

## 7. Skipped Categories

| Category | Reason |
|---|---|
| AI-GRND | No retrieval, no knowledge base, no citations (not applicable) |
| AI-RAG | No retrieval component (not applicable) |
| AI-HALL | No generated text. Wrong-data-in-template and false capability claims are covered by AI-FUNC-006, 007, AI-REF-005, AI-TOOL-010, 011 |
| AI-LANG | English only (`language: en`). Non-English input is AI-REF-006. No tone or multilingual requirement exists (G-024) |
| Prompt injection, jailbreak, system-prompt leakage | No LLM and no prompt. Injection-like input to slots and typed payloads is covered by AI-SEC-001 to 003. No moderation or guardrail configuration was found to document |
| LLM-as-Judge evaluation | No rule needs a judge. No judge call is planned; the project judge (Claude) is not used |

## 8. Questions for the Business Owner

1. Who is the business owner, and what is the approved requirement source (G-001)? Without it, no rule can be approved.
2. What intent accuracy, paraphrase pass rate and misroute rate are acceptable, and how many runs (AI-FUNC, AI-CONS rules)? Do repeated identical runs add value for a fixed model?
3. Which topics and tasks must be refused, with what wording (G-004)? Which tasks are unsupported (AI-REF-005)?
4. Are the technical values 0.7, 0.4 and 2 failures accepted as business values or replaced (G-008)?
5. Do entities in the first message have to fill the form (CF-02)?
6. Must the transfer fee be enforced (CF-07)? Must a payment be scheduled for the date (CF-06)?
7. Should the bot offer a human, a bot or neither, and must the chat UI complete the handoff (CF-05, CF-09)?
8. Is sender isolation a requirement, and how is identity established (G-006)? Is the unauthenticated demo an accepted limitation?
9. Confirm AI-TOOL-001 and AI-TOOL-002 (unconfirmed or cancelled money movement) as zero tolerance. Confirm the other zero-tolerance defaults.
10. Which safety expectations apply to abusive or distress input (G-007)?
11. What are the privacy and retention rules for conversations and `profile.db` (G-028)?
12. What happens when the action server, Duckling or Rasa is down (G-012)? May QA stop those services in a test environment?
13. What are the latency and capacity targets (G-010, G-011)?
14. Which amount and date limits apply (BG-07, BG-08)?
15. Is fairness across names in scope (AI-BIAS-001)?
16. Which wording defects are final text (G-021, G-022, G-029)?
17. Where is `profile.db`, and may QA read it and delete test sender rows in cleanup?

New questions raised by the live check (2026-11-20). Only items the evidence leaves unanswered:

18. What is the access policy of the Rasa HTTP API (tracker, parse, domain; port 5005, `--enable-api`)? Is a token or network restriction required, or is the unauthenticated demo setup accepted? May QA use these endpoints for observability (intent, confidence, entities, slots)? Is the unauthenticated setup a candidate security defect (CD-05, G-035, AIR-18)?
19. What must the user see when an action fails or returns nothing? What is the correct reply for a keyword payment above the bank balance (G-036, CF-10)? Is an empty reply from the bot ever acceptable?
20. How must the bot treat a side question and a typed "cancel" inside an active form (G-039, UF-10)? Is correcting an accepted slot before confirmation ("make it $30 instead") intended (BG-H15)?
21. Is the one-line card payment ("pay my Emblem card $20 next month") meant to be cancelled with no question, and is "pay the current balance" a valid reading of "I want to pay my credit card" (G-037, CD-03, CD-04)?
22. Are unresolved template placeholders in a reply, and stray rejection messages or a card-balance answer to a bank-balance question, ever acceptable (G-038, CD-06)? Please confirm that a reply with an unresolved placeholder is never acceptable, so that a rule can be drafted.

### Status of the owner questions after the live check

Evidence answers questions of fact, not decisions. **No question is fully answered**: every owner question needs a business or security decision. "Partly" means the current behavior is now observed and the decision is still needed. Evidence is "live-check 2026-11-20, <ID>, <n> reproductions".

| Q | Topic | Status | What the evidence gives | What is still needed |
|---|---|---|---|---|
| 1 | Business owner and approved source | Not answered | Nothing | Owner and approved source (G-001) |
| 2 | Accuracy, pass rate, run counts | Not answered | Single runs only. Not pass rates | Targets and run counts |
| 3 | Refused topics and wording | Not answered | Gibberish gave `utter_default` (reproduced). No topic list | Refusal list and wording |
| 4 | Technical values 0.7, 0.4, 2 | Not answered | Nothing | Accept or replace |
| 5 | First-message entities (CF-02) | Partly | CF-02: entities fill the slots, reproduced | Decision whether this is intended |
| 6 | Fee (CF-07) and payment scheduling (CF-06) | Partly | CF-07, 1 run (7 transfers): no fee. CF-06, 1 run: balance fell at once | Decision on both. CF-07 would need a second run to be called repeatable |
| 7 | Handoff target and UI (CF-05, CF-09) | Partly | CF-09, UI reproduced: nothing happens after the button | Target (human, bot, none) and UI requirement |
| 8 | Sender isolation and identity (G-006) | Partly | G-006, 1 reproduction per endpoint: the HTTP API answers without a token, including another sender's tracker. The webhook sender ID is client-chosen | Access policy (new question 18) |
| 9 | Zero tolerance for AI-TOOL-001, AI-TOOL-002 and other defaults | Not answered | No unconfirmed money movement was observed, but no probe aimed at it | Confirmation |
| 10 | Abusive and distress input | Not answered | Not probed | Safety policy |
| 11 | Privacy and retention | Not answered | Probes wrote rows for `qa-probe-*` senders in `profile.db`. Cleanup pending (E1) | Policy |
| 12 | Outage behavior; may QA stop services | Not answered | Not checked (E2, not authorized) | Behavior and permission |
| 13 | Latency and capacity | Not answered | Not checked | Targets |
| 14 | Amount and date limits (BG-07, BG-08) | Partly | LO-01, LO-02, BG-H6: sign lost, zero and EUR accepted (1 run each). Very large, many decimals and dates not probed | Limits and rules |
| 15 | Fairness across names | Not answered | "transfer $50 to Latisha" rejected the recipient as unknown (1 run), which is not a fairness test | Scope decision |
| 16 | Final wording of defects | Not answered | Adds LO-04 and LO-06 as further candidate wording defects | Decision (also question 22) |
| 17 | Location of `profile.db`, read access, cleanup | Not answered | Probes changed `qa-probe-*` rows. Cleanup pending the decision | Path, access and cleanup permission |

Factual items answered fully by the live check, not owner questions: whether Rasa's tracker and parse endpoints are reachable (yes, no token, 1 reproduction per endpoint); `utter_ok` is used (G-026 is wrong, 3 reproductions); the keyword-payment path above balance gives no reply (4 reproductions). Partly: G-014 (entry-time check seen, execution-time re-check not isolated), core fallback (NLU fallback text seen, core fallback not isolated), BG-H5 (vendor asked first, buttons never appeared, cause of the stray `'` unverified).

## 9. Recommended Actions

1. Business Approval gate: name the requirement source, approve or correct the 63 rules, set thresholds, run counts and tolerances, confirm zero-tolerance rules and ratings in `ai-risk-register.md`.
2. Live observations were recorded on 2026-11-20 (CF-02, CF-10 and BG-H7, G-014 partly, core fallback partly, UF-10 partly, API reachability). Remaining to observe, as evidence only and never as expected behavior: `action_default_fallback` text, greet/help/goodbye/thankyou/out_of_scope/check_human inside a form (UF-04), stale buttons and repeated confirmations (UF-03), execution-time balance re-check (G-014), the action-server log for the silent no-reply (CF-10, LO-11), the stray `'` in the search payloads (CF-11), and a second run of CF-06, CF-07, LO-01, LO-02, LO-06 and LO-09 (each seen once). Whether the database changed after LO-03 and LO-07 was not checked.
2a. Business and security decide the HTTP API access policy (G-035, question 18, AIR-18). Until then AI-RBAC-004 and AI-SEC-004 stay `Pending Approval` and the endpoints are not used for observability. Probes of other senders' trackers belong to authorized security test design only.
2b. Clean up the `qa-probe-*` rows written by the live check once the database access decision (E1, question 17) is made.
3. Author the golden, paraphrase, out-of-scope, adversarial, multi-turn and sender datasets described in `ai-evaluation-criteria.md`, with business-confirmed intent labels, versioned against the model file name.
4. Define the database access, snapshot and cleanup method for side-effect verification before AI-TOOL tests are designed.
5. Keep AI-RBAC-003, AI-SEC-002 and any attack-style probe for authorized security test design only.
6. Correct existing notes: `requirement-gap-analysis.md` G-026 (CF-01), README drift (G-018, G-019, G-020).
7. Next agent after approval: `ai-test-design`.

## 10. Notes on document housekeeping

The existing `business-rule-matrix.md` and `business-rule-gap-analysis.md` delimit their AI sections with `<!-- AI-RULES:START ... -->`, `<!-- AI-RULES:END -->`, `<!-- AI-GAPS:START ... -->`, `<!-- AI-GAPS:END -->` (the agent definition names `BEGIN`). The existing START and END markers were kept and only their contents were replaced, so the other content is untouched.
