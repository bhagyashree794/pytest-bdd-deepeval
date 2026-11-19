# Analyze Test Failures (pytest-bdd + Playwright Python)

## Purpose

Analyze test execution failures and classify defects using business rules and execution artifacts.

Do not automatically assume failures are application defects.

---

## Usage

```
/analyze-defects
```

or

```
/analyze-defects allure-results
```

---

## Inputs

Analyze

- Allure Results (`allure-results/`)
- pytest output / JUnit XML (`--junitxml=reports/junit.xml`) or HTML report (`--html=reports/report.html`, if `pytest-html` is installed)
- Playwright Traces (`test-results/**/trace.zip`, open with `playwright show-trace`)
- Videos
- Screenshots
- Console Logs
- Network Logs
- Feature files (`tests/features/`) and the failing scenario's tags
- Business Rules (`docs/<application>/<domain>/business-rule.md`, `docs/<application>/<domain>/business-rule-matrix.md`)
- Requirement Summary (`docs/<application>/<domain>/requirement-summary.md`)

If no recent results exist, run:

```
pytest --alluredir=allure-results --tracing retain-on-failure --screenshot only-on-failure --video retain-on-failure
```

Map each failure back to its Gherkin scenario and `@BR_<ID>` and `@TC_<ID>` tags (normalize underscores to hyphens to match the documented IDs) to find the business rule it validates.

---

## Classification

Every failure must be categorized as

- Application Defect
- Automation Defect (locator, step definition, Page Object, fixture, Gherkin)
- Business Rule Defect
- Configuration Defect
- Test Data Defect
- Environment Defect
- Application Configuration / Metadata Issue (Salesforce metadata when applicable)
- API Failure
- Security Issue

---

## Investigation

Determine

- Root Cause
- Failed Business Rule
- Affected Feature
- Severity
- Priority
- Reproducibility (re-run the single scenario to confirm: `pytest <file> -k "<scenario name>"`)
- Suggested Owner

---

## Generate

Create

```
docs/defect-analysis.md
```

Include

- Defect ID
- Test Case (feature file, scenario name, step that failed)
- Business Rule
- Failure Summary
- Root Cause
- Recommendation
- Owner
- Risk
- Evidence (trace path, screenshot, log excerpt)

---

Invoke

```
test-reporter
```

Generate

- Defect Summary
- Trend Analysis
- Failure Distribution
- Automation Stability Report (flaky scenarios, slowest scenarios)

Optional: build the Allure HTML report with `allure generate allure-results -o allure-report --clean`.

---

Completion Summary

Display

- Total Failures
- Defect Categories
- Critical Issues
- Automation Issues
- Application Bugs
- Recommended Actions
