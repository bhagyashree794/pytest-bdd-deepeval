# Generate BDD Tests (pytest-bdd + Playwright Python)

## Purpose

Generate production-ready BDD automation from business requirements.

This command orchestrates the complete AI workflow and generates:

- Requirement Summary
- Business Rules
- Test Scenarios
- Test Data
- Gherkin Feature Files
- Step Definitions
- Page Objects
- Fixtures / conftest
- Automation Flow
- Review Report

---

## Stack

- Python 3.10+, managed with `uv`
- `pytest` + `pytest-bdd` (Gherkin)
- `pytest-playwright` (sync API, built-in `page` fixture)
- `allure-pytest` for reporting
- `openpyxl` for reading `docs/testdata.xlsx`

## Project Layout (follow strictly)

```
features/                  # *.feature files (Gherkin)
tests/
  step_defs/               # test_<feature>.py  (scenarios() + steps)
  conftest.py              # shared fixtures, hooks
pages/                     # Page Objects (one class per page/component)
utils/                     # data loader, helpers
docs/                      # generated analysis documents
allure-results/            # generated at run time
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

Step 1

Invoke

```
requirement-analyst
```

Outputs

- docs/requirement-summary.md
- docs/traceability.md

---

Step 2

Invoke

```
business-rule-analyzer
```

Outputs

- docs/business-rule.md
- docs/business-rule-gap-analysis.md
- docs/business-rule-matrix.md

---

Step 3

Invoke

```
test-case-design
```

Outputs

- docs/test-scenarios.md

Each scenario must map to a business rule ID and carry a priority tag.

---

Step 4

Generate

```
docs/testdata.xlsx
```

One sheet per feature; columns for scenario ID, inputs, expected result.
Add a loader in `utils/data_loader.py` (openpyxl) and expose it as a
session-scoped fixture in `tests/conftest.py`. Never hardcode credentials;
read them from environment variables.

---

Step 5

Invoke

```
write-test
```

Generate

- `features/<feature>.feature` (declarative Gherkin: Feature, Background,
  Scenario / Scenario Outline with Examples)
- `tests/step_defs/test_<feature>.py` (bind with `scenarios("../../features/<feature>.feature")`)
- `pages/<page>_page.py` (Page Objects)
- Fixtures in `tests/conftest.py`
- `docs/automation-flow.md`

Rules

- Steps use `@given`, `@when`, `@then` with `parsers.parse` for parameters
- Steps stay thin: all locators and browser actions live in Page Objects
- Locators: `get_by_role`, `get_by_label`, `get_by_text`, `get_by_test_id`
  (no brittle CSS/XPath unless unavoidable)
- Assertions: `playwright.sync_api.expect` (auto-waiting); no `time.sleep`
- Tag every scenario: `@smoke`, `@regression`, `@<feature>`, `@BR-<id>`
- Register all tags under `markers` in `pyproject.toml`
- Scenarios must be independent; share state through fixtures, not globals

---

Step 6

Run (headless, to validate generated tests)

```
uv run pytest tests/step_defs -m "<feature tag>" --alluredir=allure-results --tracing retain-on-failure --screenshot only-on-failure --video retain-on-failure
```

Then invoke

```
review-tests
```

Generate

- docs/review-report.md

---

## Completion

Display

- Features analyzed
- Business Rules generated
- Feature files and scenarios generated
- Step definitions and Page Objects created
- Files created
- Coverage summary (rules covered vs. gaps)
