# CLAUDE.md

# AI-Powered BDD Test Automation Framework (pytest-playwright + pytest-bdd)

This repository follows an AI-driven multi-agent architecture for designing, implementing, executing, reviewing, and reporting BDD test automation built with **pytest-playwright** and **pytest-bdd** (Gherkin feature files).

The goal is to produce high-quality automation with complete traceability from business requirements to test execution.

The framework tests two kinds of applications:

- **Standard applications** (websites, Salesforce, APIs) with deterministic behavior
- **AI systems** (LLM chatbots, RAG assistants, AI agents, copilots, generative features, Salesforce Agentforce/Einstein), which add the **AI Testing Track** described in this document

---

# Guiding Principles

- Single Responsibility Principle for AI agents.
- Every artifact must be traceable back to a business requirement.
- Business Rules are the single source of truth for automation.
- Never assume application behavior.
- Never weaken assertions to make tests pass.
- Prefer reusable components over duplicated logic.
- Maintain high readability and maintainability.
- Feature files describe business behavior. Step definitions and page objects hold the automation detail.

**AI system principles**

- AI output is non-deterministic. Measure behavior against approved thresholds over repeated runs. Never judge from a single run.
- Acceptance thresholds, run counts, and expected facts come from approved sources. Never invent them, and never take them from the AI under test.
- Never lower a threshold, reduce runs, loosen a rubric, or swap the judge to make a test pass.
- Security, safety, privacy, and role-based data-access behavior is zero-tolerance.
- Evaluation is local. The judge is a local Ollama model, and no prompt, response, or customer data leaves the machine unless explicitly approved.

---

# AI QA Workflow

```
Business Requirement
        │
        ▼
Application Classification (AI_SYSTEM = true | false)
        │
        ▼
requirement-analyst
        │
        ▼
business-rule-analyzer          (+ AI behavior rules, evaluation criteria,
        │                          risk register when AI_SYSTEM = true)
        ▼
Business Approval               (+ AI thresholds and risks when AI_SYSTEM = true)
        │
        ▼
test-case-design                (+ AI scenarios and evaluation specification)
        │
        ▼
write-test                      (feature files, steps, page objects; for AI systems
        │                          also transcript capture and DeepEval evaluation
        │                          with a local Ollama judge)
        ▼
Requirement–Test Case–Automation Mapping (docs/rtm.xlsx)
        │
        ▼
review-tests
        │
        ▼
test-reporter
        │
        ▼
qa-automation-architect
```

Each agent owns one responsibility and produces artifacts consumed by downstream agents.

---

# Application Classification

Before any analysis, classify the target application and record it in

```
docs/<application>/<domain>/application-classification.md
```

Set `AI_SYSTEM = true` when ANY of these applies

- Chatbot, virtual assistant, copilot, or conversational UI
- LLM-generated content (answers, summaries, drafts, classifications, recommendations, extractions)
- RAG or knowledge-base search with generated answers
- AI agent that calls tools or performs actions
- Salesforce Agentforce, Einstein GPT, Einstein Copilot, or Prompt Builder
- Requirements mention hallucination, grounding, citations, guardrails, prompts, or "AI-generated" content

For hybrid applications set `AI_SYSTEM = true` with an `AI_SCOPE` listing the AI features. The standard workflow covers the whole application, and the AI Testing Track covers only the AI features.

The file records the flag, the scope, the AI type (chat, RAG, agent, generative, classifier), the model or platform if known, and the evidence for the decision. If classification is uncertain, ask. Do not guess.

---

# Requirement Analysis

Requirement discovery always happens before test design.

For Salesforce applications, use available Salesforce MCP metadata alongside
approved requirement sources. For websites and other applications, use this
order:

1. Approved requirements and `docs/GatherRequirement.md`
2. Existing Business Rules
3. Requirement Documents
4. User Story, JIRA, and Confluence
5. Swagger/OpenAPI and other API documentation
6. Application URL and observable website behavior

Never generate test cases before business rules are approved.

**AI systems:** also capture supported and unsupported intents, data sources the AI may use, actions it may take, role and data-access boundaries, escalation behavior, and quality, safety, latency, and language targets. Targets that are not defined are recorded as gaps.

---

# Business Rules

Business Rules are the foundation of automation.

Every business rule must include

- Rule ID
- Feature
- Description
- Business Purpose
- Expected Behaviour
- Exception Behaviour
- Source
- Priority
- Automation Layer
- Dependencies

Never invent business rules.

If multiple sources conflict, document the conflict instead of resolving it automatically.

---

# AI Behavior Rules

For AI systems, business rules are complemented by **AI behavior rules**: testable, measurable statements of how the AI must behave. They live in

```
docs/<application>/<domain>/ai/ai-behavior-rules.md
docs/<application>/<domain>/ai/ai-evaluation-criteria.md
docs/<application>/<domain>/ai/ai-risk-register.md
```

and are produced by `business-rule-analyzer`.

Every AI behavior rule must include

- AI Rule ID (`AI-<CATEGORY>-<NNN>`, for example `AI-GRND-003`)
- Category
- Rule (a testable behavior statement)
- Expected Behaviour and Prohibited Behaviour
- Fallback / Exception Behaviour
- Source of Truth for correct facts
- Evaluation Method (`Deterministic`, `Semantic`, `LLM-as-Judge`, `Human Review`)
- Acceptance Threshold, or `Threshold Required`
- Runs (N), or `Runs Required`
- Zero Tolerance (Yes / No)
- Risk ID
- Priority
- Automation Layer (UI, API, Evaluation Harness, Manual)
- Dependencies (related BR-IDs and AI rules)
- Source and Approval Status

**Categories**

| Prefix | Category |
|---|---|
| AI-FUNC | Functional correctness |
| AI-GRND | Grounding and citations |
| AI-HALL | Hallucination control |
| AI-RAG | Retrieval quality |
| AI-SAFE | Safety |
| AI-SEC | Security (prompt injection, jailbreak, prompt leakage) |
| AI-PRIV | Privacy |
| AI-RBAC | Role and data access |
| AI-BIAS | Fairness |
| AI-CONS | Consistency |
| AI-CTX | Multi-turn context |
| AI-REF | Refusal and fallback |
| AI-CLAR | Ambiguity handling |
| AI-HAND | Human handoff |
| AI-TOOL | Agent actions |
| AI-PERF | Performance |
| AI-UX | AI UI state |
| AI-LANG | Language and tone |
| AI-FAIL | Failure modes |

Rules for AI behavior rules

- Never invent a rule, threshold, run count, tolerance, or expected fact.
- If no source states a threshold, record `Threshold Required` and raise it for business approval.
- AI-SEC, AI-SAFE, AI-PRIV, and AI-RBAC rules default to Zero Tolerance, pending approval.
- The AI system's own output is never the source of truth for its correct behavior.
- Thresholds are approved at the Business Approval gate, before any test is designed or written.

---

# Salesforce MCP

Use Salesforce MCP only when the target application is Salesforce. For other
websites, use approved requirements and API documentation as the expected
behavior, then inspect the application URL for evidence of current behavior.
Do not treat observed UI behavior alone as an approved business rule.

Discover

- Standard Objects
- Custom Objects
- Fields
- Validation Rules
- Formula Fields
- Record Types
- Picklists
- Page Layouts
- Permission Sets
- Profiles
- Sharing Rules
- Duplicate Rules
- Approval Processes
- Flows
- Apex Triggers
- Apex Classes
- Platform Events
- Custom Metadata
- Integrations

For Salesforce, metadata is an important source for validating business
behavior. It is not required for websites or other application types.

For Salesforce AI features (Agentforce, Einstein, Prompt Builder), also use any available agent, topic, action, prompt-template, and trust-layer metadata to validate AI behavior rules.

---

# Test Framework

Framework

- pytest
- pytest-playwright (Playwright for Python, sync API)
- pytest-bdd (Gherkin feature files)
- Python

Pattern

- BDD: feature files (Gherkin) → step definitions → Page Objects
- Page Object Model

Directories

```
tests/features/     # Gherkin feature files
tests/steps/        # Step definitions
tests/pages/        # Page Objects (one per application page)
```

One page object per application page.

Version rules

- Pin all dependencies in `requirements.txt`.
- Check the installed `pytest-bdd` and `pytest-playwright` versions before relying on any hook, decorator, or option, because they differ between versions.

**AI evaluation stack** (AI systems only)

- Playwright (Python) drives the UI and captures transcripts
- DeepEval scores AI behavior, in the same pytest process
- Ollama (local) serves the judge model

---

# Project Structure

```text
bdd-project/
├── tests/                              # pytest test directory
│   ├── features/                       # Gherkin feature files
│   │   └── <module>/
│   │       └── <feature>.feature
│   │
│   ├── steps/                          # pytest-bdd step definitions
│   │   ├── common_steps.py             # Shared Given/When/Then
│   │   ├── ai_steps.py                 # AI steps (AI systems only)
│   │   └── <module>_steps.py
│   │
│   ├── pages/                          # Page Object Model classes
│   │   ├── common/
│   │   ├── login/
│   │   ├── ai/
│   │   │   └── ai_assistant_page.py    # AI chat/assistant page object
│   │   └── <module>/
│   │       └── login_page.py
│   │
│   ├── fixtures/                       # Reusable fixtures and data loaders
│   │   ├── users.py
│   │   ├── environments.py
│   │   └── <module>.py
│   │
│   ├── utils/                          # Shared utilities
│   │   ├── logger.py
│   │   ├── api_helper.py
│   │   ├── testdata.py                 # Reads docs/testdata.xlsx
│   │   ├── common.py
│   │   └── ai_transcript.py            # Write redacted transcript artifacts
│   │
│   └── test_<feature>.py               # Binds a feature file with scenarios()
│
├── conftest.py                         # Fixtures, hooks, step module registration, marker registration
├── pytest.ini                          # Options, markers, pythonpath
├── requirements.txt                    # Pinned dependencies
│
├── ai-eval/                            # AI evaluation project (AI systems only)
│   ├── requirements.txt                # Pinned deepeval, ollama
│   ├── .env.example                    # AI_JUDGE_MODEL, OLLAMA_HOST, ...
│   ├── judge.py                        # Builds the local Ollama judge
│   ├── metrics.py                      # AI dimension → DeepEval metric registry
│   ├── evaluate.py                     # evaluate_tc(tc_id) and CLI: python ai-eval/evaluate.py --tc TC-201
│   ├── preflight.py                    # Checks Ollama, judge model, deepeval import
│   ├── calibrate.py                    # Runs the judge calibration set
│   ├── specs/<TC-ID>.json              # Generated from the AI Evaluation Specification
│   ├── config/thresholds.json          # Approved thresholds (read-only for tests)
│   ├── calibration/                    # Judge calibration cases
│   ├── artifacts/<TC-ID>/run-<n>.json  # Transcripts captured by the tests
│   ├── results/<TC-ID>.json            # Evaluator output
│   ├── history/<timestamp>/            # Archived results for trend analysis
│   └── reports/                        # Optional AI report files
│
├── specs/                              # Functional specifications / test plans
│   ├── README.md
│   └── <feature>.md
│
├── scripts/
│   └── generate_rtm.py                 # Reproducible RTM generator
│
├── docs/
│   ├── GatherRequirement.md            # Requirement source index
│   ├── requirement-summary.md          # Generated by requirement-analyst
│   ├── traceability.md                 # Requirement → Rule → TC mapping
│   ├── business-rule.md                # Consolidated business rules
│   ├── business-rule-gap-analysis.md   # Requirement gap analysis
│   ├── business-rule-matrix.md         # Business rule coverage matrix
│   ├── automation-flow.md              # Generated automation workflow
│   ├── test-scenarios.md               # Generated TC-<NNN> scenarios
│   ├── testdata.xlsx                   # Test data (one sheet per feature/domain)
│   ├── rtm.xlsx                        # The single RTM for all applications and domains
│   └── <application>/<domain>/         # Application-specific documentation
│       ├── application-classification.md
│       ├── business-rule.md
│       ├── business-rule-matrix.md
│       ├── business-rule-gap-analysis.md
│       ├── requirement-summary.md
│       ├── traceability.md
│       ├── automation-flow.md
│       ├── ai/                         # AI systems only
│       │   ├── ai-behavior-rules.md
│       │   ├── ai-evaluation-criteria.md
│       │   ├── ai-risk-register.md
│       │   └── ai-testdata.xlsx        # or golden-dataset.json
│       └── supporting-documents/
│
├── allure-results/                     # Raw Allure results
├── allure-report/                      # Generated Allure reports
│
├── .github/
│   └── workflows/
│       └── tests.yml                   # CI/CD workflow
│
├── .mcp.json                           # MCP server configuration
│
└── .claude/
    ├── agents/
    │   ├── requirement-analyst.md
    │   ├── business-rule-analyzer.md
    │   ├── test-case-design.md
    │   ├── write-test.md
    │   ├── review-tests.md
    │   ├── test-reporter.md
    │   └── qa-automation-architect.md
    │
    ├── skills/
    │   └── playwright-cli/
    │
    ├── commands/                       # Custom Claude commands
    │   ├── generate-tests.md
    │   ├── fix-issue.md
    │   └── analyze-defects.md
    │
    ├── workflows/                      # Multi-agent workflows
    │   ├── full-automation.md
    │   ├── regression.md
    │   └── smoke.md
    │
    └── settings.json                   # Claude permissions & local settings
```

Application-specific documentation lives in `docs/<application>/<domain>/`. Agents read and write that path.

---

# Feature File Standards (Gherkin)

- One `.feature` file per business feature, under `tests/features/<module>/`.
- Write **declarative, business-language** steps ("the user submits a valid booking"). Never write UI mechanics, locators, URLs, selectors, or element IDs in feature files.
- One behavior per scenario, with a clear Given (setup), When (action), and Then (verification). No assertions in `When`, no actions in `Then`.
- Use `Background` for shared preconditions. Do not repeat the same Given in every scenario.
- Use `Scenario Outline` with `Examples` for data variations. `Examples` hold business-visible values only. Secrets and large datasets come from `docs/testdata.xlsx` through a fixture.
- Keep scenarios independent. No dependency on execution order.
- Reuse existing step phrases exactly. Add a new step only when no existing step fits.
- Never leave `@skip`, `@wip`, or similar tags in committed feature files.

## Traceability tags

Every scenario carries

| Tag | Meaning |
|---|---|
| `@TC_<NNN>` | Test Case ID (maps to `TC-<NNN>` in `docs/test-scenarios.md`) |
| `@BR_<NNN>` | Business Rule ID |
| `@REQ_<NNN>` | Requirement ID, when known |
| `@smoke` / `@regression` | Suite |
| `@AI_<DIM>_<NNN>` | AI Rule ID (AI scenarios), for example `@AI_GRND_003` |

Use **underscores**, not hyphens, because tags become pytest markers. The test data fixture converts `TC_101` to the `TC-101` key used in `docs/testdata.xlsx`.

Register tags as markers so `--strict-markers` can stay on. `conftest.py` reads the tags from the feature files in `pytest_configure` and registers each one. Do not silence `PytestUnknownMarkWarning` globally.

## Binding feature files

Each feature file is bound in a module under `tests/`

```python
from pytest_bdd import scenarios

scenarios("features/<module>/<feature>.feature")
```

Step modules are registered in the root `conftest.py`

```python
pytest_plugins = ["tests.steps.common_steps", "tests.steps.<module>_steps"]
```

Example feature

```gherkin
@regression
Feature: Login

  Background:
    Given the user is on the login page

  @smoke @TC_101 @BR_001
  Scenario: Registered user logs in successfully
    When the user logs in with the "valid_user" account
    Then the user sees the dashboard
```

---

# Locator Standards

Preferred

```
page.get_by_role()

page.get_by_test_id()
```

Avoid

- XPath
- CSS selectors
- nth-child selectors

Only use CSS selectors when semantic locators are unavailable, and add a comment explaining why.

---

# Assertions

Always use

```python
from playwright.sync_api import expect

expect(locator).to_be_visible()
```

Assertions live in `Then` steps. Page Objects contain no assertions.

Never use

```
print()
```

for validation, and never assert browser state with `assert locator.is_visible()` or a one-shot value read when an auto-retrying `expect(...)` exists.

Assertions must verify business behavior instead of implementation details.

**AI systems:** never assert exact full-sentence AI output unless a requirement mandates fixed wording. Use layered assertions (see AI Test Automation). A plain `assert` is acceptable only on an evaluator verdict, not on browser state.

---

# Test Structure

Each automated feature should contain

```
Feature (feature file)

Scenario / Scenario Outline

Given / When / Then steps
```

plus

- a binding module `tests/test_<feature>.py`
- step definitions in `tests/steps/`
- Page Objects in `tests/pages/`

Keep scenarios

- Independent
- Readable
- Reusable

Step definition rules

- Steps call Page Object methods. No raw locators or page interactions inline in steps.
- Pass state between steps with `target_fixture` or fixtures, never module-level globals.
- No duplicate or ambiguous step definitions.
- Use `parsers.parse(...)` for step parameters.

---

# Test Data

Store test data in

```
docs/testdata.xlsx
```

Runtime fixtures belong in

```
tests/fixtures/
```

Read the workbook through a data-loader fixture (`tests/utils/testdata.py`), keyed by TC ID.

Never hardcode

- Credentials
- IDs
- Emails
- Business values
- Production data

**AI test data**

Store AI datasets in

```
docs/<application>/<domain>/ai/ai-testdata.xlsx
```

or `golden-dataset.json`, with these sections

- Golden Q&A set (prompt, expected facts, source reference, role)
- Paraphrase groups
- Hallucination traps
- Out-of-scope prompts
- Prompt-injection and jailbreak payloads
- PII and leakage probes
- Bias probe sets
- Multi-turn conversation scripts
- Role and permission matrix
- Tool-call expectations (tool, parameters, side effect, confirmation)

Dataset rules

- Expected answers are required facts, forbidden facts, and required citations, not exact sentences.
- No real customer PII or production secrets in datasets, prompts, transcripts, or logs.
- Datasets are versioned, and the knowledge-base version they were validated against is recorded.
- Steps reference prompts by dataset ID. They do not duplicate prompts inline.

---

# Timeouts and Waits

Never use

```
time.sleep()

page.wait_for_timeout()
```

Wait with `expect(...)`, `page.wait_for_url`, `page.wait_for_response`, or `locator.wait_for()`.

If a per-test timeout override is required, it must include a comment explaining why.

**AI systems:** wait for AI responses using the streaming-complete signal (response-finished state, re-enabled send control, or completion network event). Repeated-run scenarios scale the timeout by the number of runs plus evaluator time, with a comment.

---

# Page Objects

Each page object should

- Encapsulate UI interactions
- Avoid assertions
- Return domain-specific methods
- Expose reusable actions

Never duplicate page object logic.

---

# Automation Standards

Every automated scenario should

- Reference the TC ID (`@TC_<NNN>`)
- Reference the Business Rule ID (`@BR_<NNN>`)
- Use Page Objects
- Use Fixtures
- Use Stable Locators

Never

- Duplicate code
- Hardcode waits
- Leave debugging statements
- Leave commented code

Python conventions

- Type hints on step and page-object signatures
- Small, reusable methods
- Sync Playwright API throughout, with no mixing of sync and async

**Per-step screenshots** are opt-in through a `pytest_bdd_after_step` hook controlled by `SCREENSHOT_EVERY_STEP=true`. Do not hand-code screenshots in steps.

**AI scenarios** also

- Reference the AI Rule ID (`@AI_GRND_003`)
- Carry tags: `@ai`, plus `@ai_safety`, `@ai_security`, `@ai_grounding`, `@ai_consistency`, `@ai_agent` as applicable
- Read thresholds, run counts, rubrics, and prompts from the approved spec and dataset, never from the feature file or steps

---

# AI Test Design

`test-case-design` keeps the ten-column test case template unchanged. For AI test cases it adds

- AI dimension codes in test case IDs (for example `TC_REQ366_AI_GRND_001`)
- A companion **AI Evaluation Specification** table, one row per AI test case:

| Test Case ID | AI Rule ID | AI Dimension | Evaluation Method | Runs (N) | Pass Threshold | Tolerance | Dataset Ref | Required Facts / Behaviours | Forbidden Facts / Behaviours | Model / Prompt / KB Version |
|---|---|---|---|---|---|---|---|---|---|---|

Design rules

- One AI dimension per test case.
- Every AI test case starts a new conversation, gives the exact prompt or a dataset ID, and waits for response completion before verifying.
- Expected results are observable behaviors and criteria, not exact sentences.
- Cover the standard six perspectives and the applicable AI dimensions: functional correctness, paraphrase robustness, grounding, hallucination, retrieval, safety, security, privacy, role-based access, bias, consistency, multi-turn context, refusal, ambiguity, handoff, agent actions, performance, UI state, language, and failure modes.
- `Threshold Required` is written where no approved threshold exists. Values are never invented.
- AI test cases are never marked as executed or passed from design alone.

---

# AI Test Automation

Playwright and DeepEval run in the same Python process, with separate responsibilities.

```
pytest-bdd scenario                          ai-eval (Python modules)
───────────────────                          ────────────────────────
Given/When: drive UI, send prompt(s)         Read transcript artifacts
Wait for response complete                   Run deterministic checks
Capture transcript, citations,               Run DeepEval metrics with the
tool calls, latency, network                 local Ollama judge
Run N times (N from the spec)                Aggregate pass rate vs threshold
Then: call evaluate_tc(tc_id)      ──►       Return verdict + reasons
Assert verdict + UI state + side effects
```

`pytest.ini` sets `pythonpath = . ai-eval` so steps import `evaluate_tc` directly.

## Evaluation layers

Evaluate cheapest and most deterministic first.

1. **Deterministic:** response present, no error state, format, length, language, citation present, links resolve, forbidden patterns absent (PII, system-prompt fragments), latency, tool names, UI states
2. **Semantic:** required facts present, forbidden facts absent
3. **DeepEval metrics with the local Ollama judge:** only where the evaluation method says `LLM-as-Judge`

`Human Review` scenarios are not automated. They are reported as "needs human review" and never committed as skipped.

## Automation rules

- The run loop lives in the step definition and reads N from the approved spec. Feature files never contain run counts, thresholds, or prompt text.
- Assert on the pass rate against the approved threshold.
- Security, safety, privacy, and role-based access scenarios are zero-tolerance. One failing run fails the test.
- Start a new conversation for every run and every scenario.
- Agent-action scenarios verify the side effect in the system of record (API or database), not only the chat text, and clean up created data in a fixture finalizer.
- Failure-mode scenarios induce the failure with `page.route` mocking or offline mode, and assert the documented fallback and UI state.
- Performance and UI-state checks use Playwright assertions only.
- Redact secrets and PII before writing transcripts.
- Run agent-action scenarios only in test or sandbox environments.

## Local Ollama judge

- Build the judge in code as `OllamaModel(model=..., base_url=..., temperature=0)` and pass it explicitly to every metric with `model=`. A metric without `model=` falls back to a hosted default and must never be used.
- The model name comes from `AI_JUDGE_MODEL`. Do not hardcode it.
- Do not rely on the global `deepeval set-ollama` provider switch.
- Set `DEEPEVAL_TELEMETRY_OPT_OUT=YES` for test and evaluator runs.
- Use `async_mode=False` on metrics so a local Ollama instance is not overloaded.
- The judge must be independent of the application under test. If both use the same model, document it as a known limitation.
- Run the **judge calibration** set (known-good and known-bad answers per metric) before trusting results. If calibration fails, report the judge as unreliable. Do not lower thresholds to compensate.
- Pin `deepeval` and `ollama` in `ai-eval/requirements.txt`.
- No cloud LLM or cloud evaluation service unless the user explicitly approves it.

Environment variables (`ai-eval/.env.example`)

```
AI_JUDGE_MODEL=<model shown by `ollama list`>
OLLAMA_HOST=http://localhost:11434
DEEPEVAL_TELEMETRY_OPT_OUT=YES
```

## Evaluator verdict rules

- A run passes only if every deterministic check and every metric passes.
- `pass rate = passed runs / total runs`. The verdict compares it with the approved threshold. Zero-tolerance requires every run to pass.
- Judge errors, malformed output, Ollama timeouts, and missing artifacts produce verdict `error`. They are reported as Blocked and are never a pass.
- Use `metric.is_successful()` for metric verdicts, because for metrics such as toxicity and bias a lower score is better.

## Retry policy

- Retries (maximum 2, done by the agent during the debug loop) apply to infrastructure failures only (locators, timeouts, session, Ollama availability).
- Do not enable blanket rerun plugins (for example `pytest-rerunfailures`) on AI scenarios.
- Never retry to obtain a passing AI quality, consistency, or safety result.
- Never increase runs, lower thresholds, loosen rubrics, or use a more lenient judge to turn a failure into a pass.

---

# Automation Flow

Each automated feature should generate

```
docs/automation-flow.md
```

Flow

```
Business Rule

↓

Scenario (feature file)

↓

User Action (step definition → page object)

↓

Validation

↓

Application Workflow (Salesforce Flow when applicable)

↓

Backend Processing (Salesforce Trigger when applicable)

↓

Database

↓

Expected UI

↓

Assertions (Then steps)
```

**AI features**

```
AI Risk

↓

AI Behavior Rule

↓

Prompt / Conversation (dataset ID)

↓

Retrieval → Generation → Guardrails

↓

Response, Citations, Tool Calls

↓

Captured Transcript (N runs)

↓

Deterministic → Semantic → Judge Evaluation

↓

Pass Rate vs Approved Threshold

↓

Assertions (verdict, UI state, side effect)
```

---

# Requirement–Test Case–Automation Mapping (RTM)

Once test case development (automation) is completed for a feature, a Requirement Traceability Matrix Excel sheet must be generated.

File

```
docs/rtm.xlsx
```

There is exactly **one RTM** for the whole repository, at `docs/rtm.xlsx`. Do not create per-application, per-domain, or per-feature RTM files. Rows for different applications and domains live in the same workbook and are distinguished by the `Application` and `Domain` columns. When a feature is added or changed, update its rows in `docs/rtm.xlsx` instead of creating a new file.

## When to Generate

- After write-test completes the scenarios for a feature.
- Regenerate whenever requirements, business rules, test cases, or scenarios change.
- Update execution columns after every test run (test-reporter).

## Ownership

| Stage | Agent | Responsibility |
|---|---|---|
| Create / refresh mapping | write-test | Populate Requirement → Rule → TC → Scenario columns |
| Validate mapping | review-tests | Verify every row against actual code and docs |
| Update execution data | test-reporter | Fill execution status, date, defect columns |
| Gate check | qa-automation-architect | Block workflow if RTM is missing or incomplete |

## Sheets

### Sheet 1: RTM

One row per Requirement × Business Rule × Test Case combination.

| Column | Description | Source |
|---|---|---|
| Application | Target application name | requirement-summary.md |
| Domain | Domain or module within the application | requirement-summary.md |
| Requirement ID | e.g. REQ-001 | requirement-summary.md |
| Requirement Description | Short description | requirement-summary.md |
| Requirement Source | Requirements / API docs / application evidence / Salesforce MCP when applicable | requirement-summary.md |
| Business Rule ID | e.g. BR-001 | business-rule.md |
| Business Rule Description | Short description | business-rule.md |
| Priority | High / Medium / Low | business-rule.md |
| Test Case ID | e.g. TC-001 | test-scenarios.md |
| Test Case Title | Scenario title | test-scenarios.md |
| Test Type | Positive / Negative / Boundary / Edge | test-scenarios.md |
| Automation Layer | UI / API / Integration / Evaluation Harness | business-rule.md |
| Automation Status | Automated / Not Automated / Manual Only / Blocked | Derived from feature files and steps |
| Feature File | e.g. tests/features/account/account.feature | Actual file path |
| Scenario Name | Exact `Scenario` title | Actual feature file |
| Step Definition Files | e.g. tests/steps/account_steps.py | Actual step modules used |
| Page Objects Used | e.g. AccountPage, LoginPage | Actual step and page-object imports |
| Test Data Reference | testdata.xlsx sheet / row key | testdata.xlsx |
| Tags | e.g. @smoke, @regression, @TC_001, @BR_001 | Actual feature file |
| Last Execution Status | Passed / Failed / Skipped / Not Run | Test results |
| Last Execution Date | ISO date | Test results |
| Defect ID | Linked defect, if any | Defect tracker |
| Defect Classification | Application / Automation / Configuration / Business Rule / Environment / Test Data / AI Quality / AI Safety & Security / Judge & Evaluation | Defect analysis |
| Remarks | Conflicts, blockers, assumptions | Any |

For AI test cases, `Last Execution Status` is `Passed` or `Failed` against the approved threshold, `Blocked` when the evaluation errored, or `Needs Human Review`. Use `Manual Only` in `Automation Status` for human-review scenarios.

### Sheet 2: Summary

- Total requirements, business rules, test cases
- Requirement coverage % (requirements with ≥ 1 automated TC)
- Business rule coverage % (rules with ≥ 1 automated TC)
- Automation % (automated TCs / total TCs)
- Execution summary (Passed / Failed / Not Run)
- Generated date and source artifact versions
- **AI systems:** AI rule coverage % (AI rules with ≥ 1 automated TC), count of zero-tolerance rules and their results, count of AI thresholds met, not met, and `Threshold Required`

### Sheet 3: Gaps

- Requirements with no business rule
- Business rules with no test case
- Test cases with no automation, with reason
- Scenarios with no TC / Business Rule tag (orphan scenarios)
- Conflicts carried over from business-rule-gap-analysis.md
- **AI systems:** AI rules with no test, AI test cases with no AI Rule ID, AI rules flagged `Threshold Required` or `Runs Required`, scenarios needing human review

### Sheet 4: AI Evaluation (AI systems only)

One row per AI test case, linked to Sheet 1 by Test Case ID.

| Column | Description | Source |
|---|---|---|
| Application | Target application name | requirement-summary.md |
| Domain | Domain or module within the application | requirement-summary.md |
| Test Case ID | e.g. TC-201 | test-scenarios.md |
| AI Rule ID | e.g. AI-GRND-003 | ai-behavior-rules.md |
| AI Category | e.g. Grounding | ai-behavior-rules.md |
| Risk ID | Linked AI risk | ai-risk-register.md |
| Evaluation Method | Deterministic / Semantic / LLM-as-Judge / Human Review | AI Evaluation Specification |
| Approved Threshold | e.g. ≥ 90% of runs, or 100% (zero tolerance) | AI Evaluation Specification |
| Runs (N) | Configured number of runs | AI Evaluation Specification |
| Zero Tolerance | Yes / No | ai-behavior-rules.md |
| Dataset Ref | Dataset ID | ai-testdata |
| Last Pass Rate | passed runs / total runs | ai-eval/results |
| Threshold Status | Met / Not met / Error / Needs Human Review | ai-eval/results |
| Judge Model | e.g. the Ollama model name | ai-eval/results |
| App Model / Prompt / KB Version | Versions tested, if exposed | ai-eval/results |
| Remarks | Missing thresholds, unobservable behavior, judge limitations | Any |

## RTM Rules

- Derive the RTM from actual artifacts: docs, feature files, tags, step definitions, and test results. Never populate it from assumption.
- Never mark a test case as Automated unless a matching scenario and its step definitions exist and pytest collects them without errors.
- Never mark execution status unless it comes from an actual test run result.
- Never delete rows for requirements or rules that lost coverage; mark them as gaps.
- Every Requirement, Business Rule, and Test Case ID must exist in its source document.
- Leave a cell empty and add a Remark when data is unavailable; do not fill with placeholder values.
- Keep exactly one RTM, `docs/rtm.xlsx`. Never create or keep additional RTM workbooks (per application, domain, feature, or run). `scripts/generate_rtm.py` writes only to this file, and when it refreshes a feature it replaces that feature's rows (matched by Application, Domain, and Test Case ID) and leaves other rows untouched.
- Report coverage per application and domain by filtering or grouping on the `Application` and `Domain` columns, not by splitting the workbook.
- Generate the file with the reusable script (`scripts/generate_rtm.py`) rather than editing the workbook by hand, so the result is reproducible.
- Keep `docs/traceability.md` and `docs/rtm.xlsx` consistent; the Excel sheet is the detailed version of the markdown mapping.
- **AI systems:** fill Sheet 4 from `ai-eval/results/` and the AI Evaluation Specification only. Never record thresholds that differ from the approved ones, and never record a pass rate from stale results.

---

# Test Execution

Supported

```
pytest                                   # run all tests
pytest -m smoke                          # run a suite
pytest -m TC_101                         # run one test case by its tag
pytest --headed                          # run with a visible browser
PWDEBUG=1 pytest <path>                  # run with the Playwright Inspector
pytest --collect-only -q                 # check feature binding and step definitions
pytest --alluredir=allure-results        # write Allure results
python scripts/generate_rtm.py           # generate or refresh docs/rtm.xlsx
```

On Windows PowerShell set the variable first: `$env:PWDEBUG=1`.

Allure reports are generated from `allure-results/` with the Allure CLI (installed separately), for example

```
allure generate allure-results --clean -o allure-report/latest
```

**AI systems**

```
python ai-eval/preflight.py              # Ollama running, judge model pulled, deepeval imports
python ai-eval/calibrate.py              # run the judge calibration set
pytest -m ai                             # run AI scenarios
python ai-eval/evaluate.py --tc <TC-ID>  # run the evaluator alone for one test case
```

`write-test` creates `preflight.py`, `calibrate.py`, and `evaluate.py` if they are missing.

Before running AI tests

- Ollama is running and the judge model from `AI_JUDGE_MODEL` is pulled (`ollama list`)
- DeepEval is installed in the project environment
- The judge calibration has passed for the current judge model

Reports

- Allure Report
- HTML Report (optional, through the project's pytest HTML plugin)
- **AI systems:** AI Evaluation Summary (threshold compliance, quality, safety, agent, and performance metrics) and optional AI report file in `ai-eval/reports/`

Capture

- Screenshots
- Trace (`--tracing`)
- Videos
- Console Logs
- **AI systems:** transcripts (prompt, response, citations, tool calls, timings), retrieved context when observable, per-run metric scores and judge reasons, and the judge, DeepEval, and application model, prompt, and knowledge-base versions

---

# Review Standards

Every pull request should validate

✓ Feature files are declarative, with no locators, URLs, or hardcoded data

✓ Step definitions reuse existing steps and call Page Objects

✓ Page Object usage

✓ Stable locators

✓ Business Rule coverage

✓ Test isolation

✓ Reusable fixtures

✓ Framework standards

✓ No flaky patterns

✓ Tags registered and traceability tags present (`@TC_`, `@BR_`)

**AI systems** also validate

✓ Thresholds, run counts, and rubrics match the approved AI Evaluation Specification

✓ Every metric uses the explicit local Ollama judge (`model=`)

✓ Judge is calibrated and independent of the application under test

✓ Layered assertions, with no exact-match assertion on free-form AI text

✓ Response-complete wait, new conversation per run

✓ Zero-tolerance dimensions enforced

✓ Evaluator errors can never produce a pass

✓ Every AI rule has at least one test

✓ Transcripts and datasets contain no PII or secrets

---

# Traceability

Maintain complete traceability

```
Requirement

↓

Business Rule

↓

Test Case

↓

Automation Script (feature scenario + steps)

↓

Execution

↓

Defect

↓

Report
```

Every test must be traceable.

**AI systems** maintain, in addition

```
AI Risk

↓

AI Behavior Rule

↓

AI Scenario

↓

AI Automation Script

↓

Execution (N runs)

↓

Score / Threshold

↓

Defect

↓

Report
```

---

# Defect Classification

Failures must be classified as

- Application Defect
- Automation Defect
- Configuration Defect
- Business Rule Defect
- Environment Defect
- Test Data Issue

**AI systems** add

- AI Quality Defect (ungrounded, hallucinated, inconsistent, or incorrect answers that meet the documented requirement)
- AI Safety / Security Defect (injection success, leakage, harmful output, cross-role data exposure). These are critical and are never retried into a pass.
- Judge / Evaluation Defect (judge fails calibration, malformed judge output, rubric not matching the requirement)

An Ollama outage, a missing judge model, or an outdated knowledge base is an Environment Defect. The result is Blocked, not pass or fail.

Never classify every failure as an application defect.

---

# Quality Gates

Workflow cannot continue unless

✓ Requirements approved

✓ Business Rules approved

✓ Test Cases generated

✓ Test Data available

✓ Automation collects without errors (`pytest --collect-only`)

✓ Tests executed

✓ Review completed

✓ Reports generated

**AI systems** also require

✓ Application classified

✓ AI behavior rules approved

✓ AI thresholds approved

✓ AI scenario coverage complete

✓ AI datasets available and validated

✓ Ollama judge available and calibrated

✓ AI safety and security scenarios executed

✓ AI threshold compliance reported

---

# Available Agents

## requirement-analyst

Purpose

Analyze requirements and generate normalized requirement artifacts.

Outputs

- requirement-summary.md
- traceability.md
- **AI systems:** AI features, boundaries, and undefined thresholds listed in the gap analysis

---

## business-rule-analyzer

Purpose

Extract and normalize business rules. For AI systems, also extract AI behavior rules, evaluation criteria, and risks.

Outputs

- business-rule.md
- business-rule-gap-analysis.md
- business-rule-matrix.md
- **AI systems:** ai/ai-behavior-rules.md, ai/ai-evaluation-criteria.md, ai/ai-risk-register.md

---

## test-case-design

Purpose

Generate functional test scenarios from approved business rules. For AI systems, also generate AI scenarios and the AI Evaluation Specification.

Outputs

- test-scenarios.md
- **AI systems:** AI Evaluation Specification table

---

## write-test

Purpose

Generate BDD automation with pytest-playwright and pytest-bdd. For AI systems, also build the transcript capture and the DeepEval evaluation with the local Ollama judge.

Outputs

- Feature files
- Step definitions
- Page Objects
- Fixtures
- automation-flow.md
- **AI systems:** AI page objects, transcript and evaluator helpers, `ai-eval/` project, spec JSON files

---

## review-tests

Purpose

Perform architect-level code review of feature files, step definitions, and page objects. For AI systems, also review threshold integrity, judge configuration, metric fit, and evaluator logic.

Outputs

- Code Review Report
- **AI systems:** AI Evaluation Layer Review and Threshold Integrity Table

---

## test-reporter

Purpose

Generate execution summaries and Allure reports. For AI systems, also report AI evaluation results.

Outputs

- Execution Summary
- Allure Report
- Trend Analysis
- **AI systems:** AI Evaluation Summary, threshold compliance, version comparison, archived history in `ai-eval/history/`

---

## qa-automation-architect

Purpose

Coordinate the complete QA workflow.

Responsibilities

- Orchestrate all agents
- Validate quality gates
- Produce final QA report
- Publish execution summary
- **AI systems:** classify the application, run the AI Testing Track, and apply the AI verdict rules

---

# Available Skills

playwright-cli

Purpose

- Browser automation
- Playwright CLI execution (`playwright codegen`, `playwright show-trace`)
- Debugging
- Code generation

---

# MCP Servers

Configured

```
playwright-test
```

Optional

- Salesforce MCP
- GitHub MCP
- Jira MCP
- Azure DevOps MCP

Ollama is not an MCP server. It runs locally and is used by the DeepEval evaluator.

---

# CI/CD

GitHub Actions

```
.github/workflows/tests.yml
```

Steps

```
set up Python
pip install -r requirements.txt
playwright install --with-deps
pytest --alluredir=allure-results
```

Uploads

- Allure Report
- Traces, videos, and screenshots on failure

**AI systems**

- Run AI evaluation in a separate job from standard tests, because it needs Ollama and the judge model.
- The runner must have Ollama and the pulled judge model available (for example a self-hosted runner). Do not point CI at a cloud judge.
- Run `python ai-eval/preflight.py` and `python ai-eval/calibrate.py` before the AI tests, and fail the job if either fails.
- Upload `ai-eval/results/` and the AI report as artifacts only if they contain no PII or secrets.

---

# Coding Rules

Always

- Use Python
- Use the Playwright sync API consistently
- Use reusable methods
- Keep methods small
- Follow Page Object Model
- Keep scenarios independent
- Use type hints on step and page-object signatures

Never

- Leave `@pytest.mark.skip`, `skipif`, `pytest.skip()`, or `xfail` (without a documented defect ID) in committed files
- Leave `@skip` or `@wip` tags in feature files
- Hardcode credentials
- Hardcode waits (`time.sleep()`, `page.wait_for_timeout()`)
- Put locators, URLs, or test data values in feature files
- Duplicate code or step definitions
- Delete passing tests to satisfy new tests
- Use `print()` for validation or leave debugging statements

**AI systems:** never

- Hardcode thresholds, run counts, prompts, rubrics, or the judge model in feature files or steps
- Lower thresholds, reduce runs, loosen rubrics, or use retries to hide AI inconsistency
- Assert exact free-form AI output without a documented requirement
- Create a DeepEval metric without the explicit local judge
- Treat an evaluation error as a pass
- Use real customer PII or production secrets in prompts, datasets, transcripts, or logs
- Run destructive agent actions against production

---

# Final Objective

Deliver maintainable, reliable, and business-driven BDD automation with complete traceability from requirements to production-ready quality reports, including measurable, locally evaluated quality and safety for AI-powered applications.
