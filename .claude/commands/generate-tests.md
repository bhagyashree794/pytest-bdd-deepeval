# Generate BDD Tests (pytest-bdd + Playwright Python)

## Purpose

Generate production-ready BDD automation from business requirements.

This command orchestrates the complete AI workflow and generates:

- Requirement Summary
- Business Rules
- AI Behavior Rules, Evaluation Criteria, and Risk Register (AI systems only)
- Test Scenarios (and the AI Evaluation Specification for AI systems)
- Test Data
- Gherkin Feature Files
- Step Definitions
- Page Objects
- Fixtures / conftest
- Automation Flow
- Requirement Traceability Matrix (`docs/rtm.xlsx`)
- Review Report

CLAUDE.md is the standard for every step. If anything here appears to conflict with CLAUDE.md, follow CLAUDE.md.

---

## Stack

- Python 3.10+
- `pytest` + `pytest-bdd` (Gherkin)
- `pytest-playwright` (sync API, built-in `page` fixture)
- `allure-pytest` for reporting
- `openpyxl` for reading `docs/testdata.xlsx`
- AI systems only: `deepeval` with a Claude judge (`anthropic` SDK, `ANTHROPIC_API_KEY`), in `ai-eval/`

## Project Layout (follow strictly; see CLAUDE.md "Project Structure")

```
tests/
  features/<module>/<feature>.feature   # Gherkin feature files
  steps/                                # step definitions (common_steps.py, <module>_steps.py, ai_steps.py)
  pages/                                # Page Objects (one per application page)
  fixtures/                             # reusable fixtures and data loaders
  utils/                                # testdata.py, logger.py, ai_transcript.py
  test_<feature>.py                     # binds a feature file with scenarios()
conftest.py                             # fixtures, hooks, step module registration, marker registration
pytest.ini                              # options, markers, pythonpath
docs/                                   # generated analysis documents
ai-eval/                                # AI evaluation project (AI systems only)
allure-results/                         # generated at run time
```

---

## Usage

```
/generate-tests
```

or

```
/generate-tests <feature>
```

Examples

```
/generate-tests Login

/generate-tests Checkout

/generate-tests docs/requirements/*.pdf
```

---

## Workflow

Run the steps in order in the main session. Each agent is invoked with the Agent tool. Do not do an agent's work yourself if the agent fails; stop and report it.

Step 0

Classify the application

Read or create `docs/<application>/<domain>/application-classification.md` (see CLAUDE.md "Application Classification"). If `AI_SYSTEM` cannot be determined, ask the user. Do not guess.

---

Step 1

Invoke

```
requirement-analyst
```

Outputs

- docs/<application>/<domain>/requirement-summary.md
- docs/traceability.md (current Application/Domain section)
- docs/<application>/<domain>/requirement-gap-analysis.md

---

Step 2

Invoke

```
business-rule-analyzer
```

Outputs

- docs/<application>/<domain>/business-rule.md
- docs/<application>/<domain>/business-rule-gap-analysis.md
- docs/<application>/<domain>/business-rule-matrix.md

---

Step 2B (AI_SYSTEM = true only)

Invoke

```
ai-behavior-analyzer
```

Outputs

- docs/<application>/<domain>/ai/ai-behavior-rules.md
- docs/<application>/<domain>/ai/ai-evaluation-criteria.md
- docs/<application>/<domain>/ai/ai-risk-register.md
- docs/<application>/<domain>/ai/ai-gap-analysis.md
- AI sections in business-rule-matrix.md and business-rule-gap-analysis.md

---

Step 2C

Business Approval

Stop and ask the user to approve the requirement summary and business rules, and for AI systems the AI behavior rules, acceptance thresholds, run counts, and risk register. Do not continue until the user explicitly approves. Never assume approval, and never fill in a missing threshold.

---

Step 3

Invoke

```
test-case-design
```

Outputs

- docs/test-scenarios.md

Each test case must trace to a requirement and business rule ID.

---

Step 3B (AI_SYSTEM = true only)

Invoke

```
ai-test-design
```

Outputs

- docs/<application>/<domain>/ai/ai-test-scenarios.md
- docs/<application>/<domain>/ai/ai-dataset-spec.md
- AI section (with the AI Evaluation Specification) in docs/test-scenarios.md

---

Step 4

Generate

```
docs/testdata.xlsx
```

One sheet per feature; rows keyed by `TC ID`; columns for inputs and expected result.
The loader lives in `tests/utils/testdata.py` (openpyxl) and is exposed as a
fixture through `tests/fixtures/` and the root `conftest.py`. Never hardcode
credentials; read them from environment variables.

AI systems: the AI dataset (`ai-testdata.xlsx` or `golden-dataset.json`) is created from `ai-dataset-spec.md`, with synthetic data only.

---

Step 5

Invoke

```
write-test
```

Generate

- `tests/features/<module>/<feature>.feature` (declarative Gherkin: Feature, Background,
  Scenario / Scenario Outline with Examples)
- `tests/test_<feature>.py` (bind with `scenarios("features/<module>/<feature>.feature")`)
- `tests/steps/<module>_steps.py` (registered in root `conftest.py` via `pytest_plugins`)
- `tests/pages/<module>/<page>_page.py` (Page Objects)
- Fixtures in `tests/fixtures/` and the root `conftest.py`
- `docs/automation-flow.md`
- AI systems: `ai-eval/` project, spec JSON files, transcript capture, AI page objects and steps
- `docs/rtm.xlsx`, refreshed with `python scripts/generate_rtm.py` after `pytest --collect-only -q` succeeds

Rules

- Steps use `@given`, `@when`, `@then` with `parsers.parse` for parameters
- Steps stay thin: all locators and browser actions live in Page Objects
- Locators: `get_by_role`, `get_by_label`, `get_by_text`, `get_by_test_id`
  (no brittle CSS/XPath unless unavoidable, with a comment)
- Assertions: `playwright.sync_api.expect` (auto-waiting); no `time.sleep`
- Tag every scenario with `@TC_<ID>`, `@BR_<ID>`, `@REQ_<ID>` when known, and `@smoke` or `@regression`. AI scenarios also carry `@AI_<CATEGORY>_<NNN>`, `@ai`, and `@ai_safety` / `@ai_security` / `@ai_grounding` / `@ai_consistency` / `@ai_agent` as applicable. Use underscores, never hyphens, in tags.
- Register tags as markers from the root `conftest.py` (`pytest_configure`) so `--strict-markers` stays on
- Scenarios must be independent; share state through fixtures, not globals

---

Step 6

Run (headless, to validate generated tests)

```
pytest --collect-only -q
pytest tests/test_<feature>.py --alluredir=allure-results --tracing retain-on-failure --screenshot only-on-failure --video retain-on-failure
```

AI systems: run `python ai-eval/preflight.py` and `python ai-eval/calibrate.py` first, then `pytest -m ai`. If either fails, report the AI run as Blocked.

Then invoke

```
review-tests
```

Generate

- docs/review-report.md

Then invoke

```
test-reporter
```

to summarize the run and refresh the RTM execution columns.

---

## Completion

Display

- Features analyzed
- Business Rules generated
- AI Behavior Rules generated, and rules flagged `Threshold Required` (AI systems)
- Feature files and scenarios generated
- Step definitions and Page Objects created
- Files created
- RTM status (current, or blocked with reason)
- Coverage summary (rules covered vs. gaps)
