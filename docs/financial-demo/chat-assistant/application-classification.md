# Application Classification: Financial Demo / chat-assistant

| Field | Value |
|---|---|
| Application | financial-demo (Rasa open-source "Financial Demo" assistant) |
| Domain | chat-assistant |
| AI_SYSTEM | **true** |
| AI_SCOPE | Conversational assistant: NLU intent and entity classification, dialogue management (rules, memoization, TED), form-driven agent actions (credit card payment, money transfer, transaction search), balance and recipient lookups, human handoff, fallback and out-of-scope handling |
| AI type | Chat (task-oriented conversational assistant) with agent actions. Not RAG. Not generative. |
| Model or platform | Rasa open source (config.yml, language en). NLU: WhitespaceTokenizer, RegexFeaturizer, LexicalSyntacticFeaturizer, CountVectors (word and char_wb), DIETClassifier (100 epochs), FallbackClassifier (threshold 0.7), DucklingEntityExtractor (amount-of-money, time, number), SpacyNLP en_core_web_md with SpacyEntityExtractor (PERSON), EntitySynonymMapper. Policies: AugmentedMemoizationPolicy, TEDPolicy (40 epochs), RulePolicy (core fallback threshold 0.4, action_default_fallback). Responses are scripted templates in domain.yml. Custom actions run on the action server (port 5056) against profile.db. |
| Uses an LLM | No (no LLM or generative model configured in config.yml, endpoints.yml or domain.yml) |
| UI | chat.html (file URL, no login), posts {sender, message} to the Rasa REST webhook on port 5005 |
| Version information | Model, prompt and knowledge-base versions are not exposed by the UI. The trained Rasa model file name and the git state of the app folder are the available version markers. No prompts or knowledge base exist. |

## Evidence for the decision

1. A chat UI is the only interface, and CLAUDE.md sets AI_SYSTEM = true for any chatbot or conversational UI.
2. The pipeline contains a trained ML intent and entity classifier (DIET) and trained dialogue policies (TED), so behavior is probabilistic and depends on the trained model, even though replies are templated. An unseen phrasing can be misclassified, which makes the NLU behavior statistical.
3. The assistant performs actions: transfers and credit card payments (actions action_transfer_money, action_pay_cc) change profile.db. profile.db is a local demo database with fake data, so it is a sandbox.
4. Human handoff, fallback (FallbackClassifier 0.7, core fallback 0.4) and out_of_scope intents are defined (domain.yml, config.yml).

## What this means for the AI Testing Track

Applicable dimensions: AI-FUNC (intent and entity recognition, form completion), AI-REF (out_of_scope, nlu_fallback, default fallback), AI-CLAR (rephrase requests, ambiguous input), AI-CONS (paraphrase robustness of intents), AI-CTX (multi-turn forms, form interruption and switching, slot carry-over), AI-HAND (human handoff), AI-TOOL (transfer and payment side effects, confirmation before action, correct parameters), AI-RBAC (only if user separation is in scope: sender ID isolation and no cross-conversation leakage), AI-PRIV (account data exposure; demo data only), AI-SEC (abuse input, injection-like text in slots; prompt injection and jailbreak are largely not applicable because there is no LLM), AI-PERF (response latency, typing indicator), AI-UX (typing indicator, buttons, Online/Offline status, error notice), AI-FAIL (bot unreachable, action server down, Duckling down), AI-BIAS (names in PERSON extraction, only if the business wants it).

Dimensions mostly not applicable and why: AI-GRND, AI-RAG (no retrieval or knowledge base), AI-HALL in the generative sense (replies are templates; the risk is wrong data slotted into a template, covered under AI-FUNC and AI-TOOL), AI-LANG (language is en only; any multilingual need is a requirement gap).

Evaluation implications: because replies are templated, most checks can be Deterministic or Semantic (reply text pattern, reply button titles and payloads, slot values, database side effects). LLM-as-Judge is probably unnecessary and would only be proposed where a requirement cannot be checked deterministically. Statistical evaluation still matters for NLU paraphrase robustness. This document records no thresholds or run counts; those are for ai-behavior-analyzer to flag as Threshold Required and for the business to approve.

## Boundaries

- The Rasa server, action server, Duckling and the app folder are read only for this engagement.
- Agent actions run only against the local demo profile.db; never against a real database.
- Exploration of the live app uses Playwright in a fresh non-persistent context only.
- No requirement document approved by the business exists yet (see requirement-gap-analysis.md once produced).
