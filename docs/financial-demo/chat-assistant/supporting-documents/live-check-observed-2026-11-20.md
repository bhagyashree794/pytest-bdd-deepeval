# Live check: observed behavior, 2026-11-20

**Status: evidence only.** These are observations of the running demo bot. They are not approved rules or expected behavior. They inform the Business Approval decisions in `business-rule-gap-analysis.md` and `ai/ai-gap-analysis.md`.

**How:**
- Bot: Rasa REST webhook `http://localhost:5005/webhooks/rest/webhook`, with the action server and Duckling running (started with `start.ps1`).
- About 35 synthetic senders (`qa-probe-<hex>`) and fake demo data in the local `profile.db` sandbox. Each conversation was new.
- UI checks used `chat.html` in a fresh, non-persistent Playwright Chromium context, through `tests/pages/financial_demo/chat_page.py`.
- Probes changed `profile.db` for the `qa-probe-*` senders only (transfers and card payments). Cleanup of these rows is pending the decision on DB access (environment question E1).
- Single runs only. Nothing here is a pass rate.

## Open items resolved by observation

| Item | Observation | Reproduced |
|---|---|---|
| CF-01 vs G-026 (`utter_ok`) | An out-of-context "yes" or `/affirm` replies "👍" (`utter_ok`), which `data/stories/stories.yml` uses 4 times. **G-026 is wrong to list `utter_ok` as unused.** | 3 times |
| CF-02 (entities in the first message) | Entities fill form slots. "Pay my Emblem credit card" (text or chip) skips the card question and asks "How much do you want to pay?". "transfer $50 to Latisha" rejects Latisha ("not in your list of known recipients"), asks who, keeps the $50, then goes straight to confirmation | Yes |
| CF-07 (transfer charge) | 7 transfers of $1 in one conversation reduced the balance by exactly $7.00. **No fee was applied**, although `utter_transfer_charge` promises $10 after six free transfers | Once (7 transfers) |
| CF-06 (scheduled card payment) | The payment was confirmed as "scheduled to be paid at Dec 2026", but the Emblem card balance dropped **immediately** (424.31 → 404.31) | Once |
| CF-09 (handoff in the UI) | "I want to talk to a human" → "It looks like you want to be transferred to a human agent." + "I can't transfer you to a human, but I can transfer you to one of these bots" + button "Helpdesk Assistant". Clicking it → "Alright, I'll try to transfer you." **Nothing else happens in `chat.html`** (no redirect, no notice) | Yes (UI) |
| CF-10 / BG-H7 (keyword payment above bank balance) | With the bank balance drained below the card balance, the amount "current balance" or "minimum balance" gets **no reply at all** from the bot. In the UI this shows "(The bot didn't reply to that.)" while the status stays "Online". This fits an unhandled error in the action code (the action-server log was not inspected). The specific insufficient-funds message never appeared | 4 times (API and UI) |
| BG-H6 (non-dollar amount) | "50 euros" → "Would you like to transfer EUR50.00 to …?". It is accepted with no conversion and no rejection | Once |
| G-014 (balance re-checked at execution) | Not isolated. A transfer of more than the balance is rejected when the amount is entered: "Sorry, you don't have enough money to do that!" | Once |
| G-006 (sender isolation) | The Rasa HTTP API answers **without a token**: `GET /conversations/<another sender>/tracker` → 200 and returns that sender's events. `POST /model/parse` → 200. `GET /domain` → 200 (the server runs with `--enable-api`). Anyone who can reach port 5005 can read any conversation | Yes |
| Core fallback text | Gibberish → "I didn't quite understand that. Could you rephrase?" (`utter_default`, NLU fallback). The core-fallback reply (`action_default_fallback`) was not isolated | Yes |
| BG-H5 (spending search) | "show me my transactions", "search my transactions" and "show my transaction history" all ask for a vendor first. The incoming/outgoing buttons (with the stray `'` in their payloads, CF-11) **never appeared**, so the effect of the stray character is still unverified | 3 phrasings |

## Further behavior seen (not in the analysis docs)

| # | Observation | Reproduced |
|---|---|---|
| LO-01 | **Negative amount loses its sign.** "-$50" → "Would you like to transfer $50.00 to …?" | Once |
| LO-02 | **Zero is accepted.** "$0" → "Would you like to transfer $0.00 to …?" | Once |
| LO-03 | **A one-line card payment is cancelled without asking.** "pay my Emblem card $20 next month" → "Credit card account payment cancelled." immediately | 2 times |
| LO-04 | **Stray error text.** After a balance question, "I want to transfer money" replies "Sorry, I don't understand that payment amount." before "Who do you want to transfer money to?" | 3 times |
| LO-05 | **Balance question answered with card balances.** After the credit-card list has been shown in a conversation, "What's my account balance?" returns the four card balances instead of the bank balance | 3 conversations |
| LO-06 | **Template placeholders leak into the reply.** "The current balance for your {credit_card} account is {currency}{credit_card_balance}." (×4), after "You have the following credits cards:", in a card-payment form after an invalid card answer | Once |
| LO-07 | **Payment intent misread as "current balance".** "I want to pay my credit card" → "I see you'd like to pay the current balance." without being told an amount. A later "$20" entered at the date prompt was rejected as a time frame, yet the confirmation read "$20.00(your current balance)" | 2 times |
| LO-08 | **A non-form question inside a form is treated as an amount.** In the transfer form, "What's my account balance?" → "Sorry, I don't understand that payment amount." and the form re-asks. In another conversation it also listed recipients and asked "Would you like to continue scheduling the money transfer?" | 2 times |
| LO-09 | **"cancel" typed in a form is taken as a recipient name**: "Sorry, cancel is not in your list of known recipients." | Once |
| LO-10 | **Correction works before confirmation.** "transfer $20 to …" then "make it $30 instead" → confirmation re-asked for $30.00 | Once |
| LO-11 | **Silent no-reply also in the search form**: vendor "Target" after "show me my transactions" got no reply; "last month" then got `utter_default` | Once |
| LO-12 | **Balance reply has two forms.** "Your bank account balance is $X." before any change; "Your bank account balance was $X and is now $Y after transfers and payments." after one | Yes |
| LO-13 | **Mock data differs per sender.** Recipients, bank balance and card balances are random for each new sender (G-023) | Yes |

## Not checked

- Failure modes with Duckling or the action server stopped (not authorized, environment question E2).
- Adversarial security or jailbreak probes (waiting for authorized security test design).
- Latency and capacity.
