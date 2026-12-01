"""Generate or refresh docs/rtm.xlsx, the single Requirement - Test Case - Automation mapping of the repository.

Sources, per Application / Domain registered in SOURCES:
- docs/test-scenarios.md, section "## <Application> / <Domain>": standard case table, case index (BR, type,
  dependency, status), the "### AI Test Cases" table and its AI Evaluation Specification
- docs/<app>/<domain>/requirement-summary.md, business-rule.md, business-rule-gap-analysis.md, ai/ai-behavior-rules.md
- feature files and their tags, step definition modules and the page objects they import
- `pytest --collect-only` (run in-process; a collection failure blocks the RTM and leaves the workbook unchanged)
- optional JUnit XML (--junit) for execution status and date, and optional defect JSON (--defects) with
  {"TC-ID": {"defect_id": ..., "classification": ..., "remarks": ...}} for failure classification

Only docs/rtm.xlsx is written. On refresh, RTM rows matching (Application, Domain, Test Case ID) of a regenerated
case are replaced; Summary, Gaps and AI Evaluation rows of a regenerated Application / Domain are replaced; every
other row is kept.

Usage: python scripts/generate_rtm.py [--junit test-results/junit.xml [rerun.xml ...]] [--defects test-results/defects.json]
"""
import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

import pytest
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
RTM_FILE = DOCS / "rtm.xlsx"
TESTDATA_FILE = DOCS / "testdata.xlsx"
SCENARIOS_FILE = DOCS / "test-scenarios.md"
STEPS_DIR = ROOT / "tests" / "steps"


@dataclass(frozen=True)
class Source:
    application: str
    domain: str
    docs_dir: Path
    feature_dir: Path
    testdata_sheet: str

    @property
    def section(self) -> str:
        return f"{self.application} / {self.domain}"


SOURCES = [
    Source("Financial Demo", "chat-assistant", DOCS / "financial-demo" / "chat-assistant",
           ROOT / "tests" / "features" / "financial_demo", "FinancialDemo"),
]

RTM_HEADERS = [
    "Application", "Domain", "Requirement ID", "Requirement Description", "Requirement Source", "Business Rule ID",
    "Business Rule Description", "Priority", "Test Case ID", "Test Case Title", "Test Type", "Automation Layer",
    "Automation Status", "Feature File", "Scenario Name", "Step Definition Files", "Page Objects Used",
    "Test Data Reference", "Tags", "Last Execution Status", "Last Execution Date", "Defect ID",
    "Defect Classification", "Remarks",
]
SUMMARY_HEADERS = ["Application", "Domain", "Metric", "Value"]
GAP_HEADERS = ["Application", "Domain", "Gap Type", "Item", "Detail"]
AI_HEADERS = [
    "Application", "Domain", "Test Case ID", "AI Rule ID", "AI Category", "Risk ID", "Evaluation Method",
    "Approved Threshold", "Runs (N)", "Zero Tolerance", "Dataset Ref", "Last Pass Rate", "Threshold Status",
    "Judge Model", "App Model / Prompt / KB Version", "Remarks",
]
SHEETS = {"RTM": RTM_HEADERS, "Summary": SUMMARY_HEADERS, "Gaps": GAP_HEADERS, "AI Evaluation": AI_HEADERS}

REQ_ID = r"REQ(?:-[A-Z0-9]+)*-\d+"
AI_RULE_ID = r"AI-[A-Z]+-\d+"
TYPE_TAG = re.compile(r"^\[(Positive|Negative|Boundary|Edge)\]\s*")
AI_NOT_AUTOMATED = "AI thresholds/runs not approved (Threshold Required / Runs Required, business-approval.md)"


# ---------- Markdown helpers ----------

def table_rows(text: str) -> list[list[str]]:
    rows = []
    for line in text.splitlines():
        if line.startswith("|") and not re.match(r"^\|[\s\-|:]+$", line):
            rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    return rows


def section(text: str, heading: str, level: int = 2) -> str:
    hashes = "#" * level
    match = re.search(rf"^{hashes} {re.escape(heading)}[^\n]*$(.*?)(?=^#{{1,{level}}} |\Z)", text, re.S | re.M)
    return match.group(1) if match else ""


def heading_split(text: str, heading: str) -> tuple[str, str, str]:
    """Like str.partition, on a heading line (a mention of the heading inside a paragraph does not count)."""
    parts = re.split(rf"^{re.escape(heading)}[^\n]*$", text, maxsplit=1, flags=re.M)
    return (parts[0], heading, parts[1]) if len(parts) == 2 else (text, "", "")


def expand_ids(text: str, pattern: str) -> list[str]:
    """IDs in the text, with "X-001 to X-004" ranges expanded."""
    ids: list[str] = []
    for start, end in re.findall(rf"({pattern})\s+to\s+({pattern})", text):
        prefix = start.rsplit("-", 1)[0]
        width = len(start.rsplit("-", 1)[1])
        ids += [f"{prefix}-{n:0{width}d}" for n in range(int(start.rsplit("-", 1)[1]), int(end.rsplit("-", 1)[1]) + 1)]
    for found in re.findall(pattern, text):
        if found not in ids:
            ids.append(found)
    return ids


def plain(text: str) -> str:
    return re.sub(r"<br>", " ", text).replace("**", "").strip()


# ---------- Documents ----------

@dataclass
class TestCase:
    tc_id: str
    reqs: list[str]
    description: str
    test_type: str
    automatable: str
    brs: list[str] = field(default_factory=list)
    dependency: str = ""
    status: str = ""
    ai: bool = False
    ai_rule: str = ""


def parse_test_cases(source: Source) -> list[TestCase]:
    body = section(SCENARIOS_FILE.read_text(encoding="utf-8"), source.section)
    standard_part, _, ai_part = heading_split(body, "### AI Test Cases")
    standard_tables = list(heading_split(standard_part, "### Case index")[::2])
    cases: dict[str, TestCase] = {}
    for row in table_rows(standard_tables[0]):
        if row[0].startswith("TC-") and len(row) >= 9:
            found = TYPE_TAG.match(row[2])
            cases[row[0]] = TestCase(row[0], expand_ids(row[1], REQ_ID), TYPE_TAG.sub("", row[2]),
                                     found.group(1) if found else "", row[8])
    if len(standard_tables) > 1:
        for row in table_rows(standard_tables[1]):
            if row[0] in cases:
                case = cases[row[0]]
                case.brs, case.dependency, case.status = re.findall(r"BR-\d+", row[1]), row[3], row[4]
                case.test_type = case.test_type or row[2]
    ai_cases_part = heading_split(ai_part, "#### AI Evaluation Specification")[0]
    for row in table_rows(ai_cases_part):
        if row[0].startswith("TC-") and len(row) >= 9:
            rule = re.match(rf"({AI_RULE_ID})", row[2])
            cases[row[0]] = TestCase(row[0], expand_ids(row[1], REQ_ID), plain(row[2]),
                                     {"+ve": "Positive", "-ve": "Negative"}.get(row[7], row[7]), row[8],
                                     ai=True, ai_rule=rule.group(1) if rule else "")
    return list(cases.values())


def parse_ai_spec(source: Source) -> dict[str, list[str]]:
    body = section(SCENARIOS_FILE.read_text(encoding="utf-8"), source.section)
    spec = heading_split(body, "#### AI Evaluation Specification")[2]
    return {row[0]: row for row in table_rows(spec) if row[0].startswith("TC-")}


def parse_requirements(source: Source) -> dict[str, dict[str, str]]:
    text = (source.docs_dir / "requirement-summary.md").read_text(encoding="utf-8")
    result = {}
    for row in table_rows(text):
        if re.fullmatch(REQ_ID, row[0]) and len(row) >= 10:
            result[row[0]] = {"description": f"{row[2]}: {row[3]}", "source": row[9]}
    return result


def rule_blocks(text: str, pattern: str) -> dict[str, str]:
    return {m.group(1): m.group(2) for m in re.finditer(rf"^## Rule ({pattern})\s*$(.*?)(?=^#{{1,2}} |\Z)", text, re.S | re.M)}


def parse_rules(source: Source) -> dict[str, dict[str, str]]:
    text = (source.docs_dir / "business-rule.md").read_text(encoding="utf-8")
    rules = {}
    for rule_id, block in rule_blocks(text, r"BR-\d+").items():
        def value(label: str) -> str:
            found = re.search(rf"^- {label}[^:]*: (.*)$", block, re.M)
            return found.group(1).strip() if found else ""
        rules[rule_id] = {
            "description": value("Business Rule"),
            "priority": re.sub(r"\W+$", "", value("Priority")),
            "layer": value("Automation Layer").rstrip("."),
            "reqs": expand_ids(value("Source"), REQ_ID),
        }
    return rules


def parse_ai_rules(source: Source) -> dict[str, dict[str, str]]:
    path = source.docs_dir / "ai" / "ai-behavior-rules.md"
    if not path.exists():
        return {}
    rules = {}
    for rule_id, block in rule_blocks(path.read_text(encoding="utf-8"), AI_RULE_ID).items():
        def value(label: str) -> str:
            found = re.search(rf"\*\*{re.escape(label)}\*\*:\s*(.*?)(?=\s*\*\*[^*]+\*\*:|$)", block, re.M)
            return found.group(1).strip().rstrip(".") if found else ""
        rules[rule_id] = {
            "description": value("Rule"), "category": value("Category"), "priority": value("Priority"),
            "risk": value("Risk ID"), "method": value("Evaluation Method"), "threshold": value("Acceptance Threshold"),
            "runs": value("Runs (N)"), "zero": value("Zero Tolerance"), "layer": value("Automation Layer"),
        }
    return rules


def parse_conflicts(source: Source) -> list[tuple[str, str]]:
    path = source.docs_dir / "business-rule-gap-analysis.md"
    if not path.exists():
        return []
    return [(row[0], plain(row[1])) for row in table_rows(path.read_text(encoding="utf-8"))
            if re.fullmatch(r"(CF|CD)-\d+", row[0])]


# ---------- Automation artifacts ----------

@dataclass
class Scenario:
    name: str
    feature_file: str
    tags: list[str]
    steps: list[str]


def parse_features(source: Source) -> list[Scenario]:
    scenarios: list[Scenario] = []
    for path in sorted(source.feature_dir.glob("*.feature")):
        pending_tags: list[str] = []
        feature_tags: list[str] = []
        background: list[str] = []
        current: Scenario | None = None
        in_background = False
        for raw in path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if line.startswith("@"):
                pending_tags += re.findall(r"@([A-Za-z0-9_]+)", line)
            elif line.startswith("Feature:"):
                feature_tags, pending_tags = pending_tags, []
            elif line.startswith("Background:"):
                in_background = True
            elif re.match(r"Scenario( Outline)?:", line):
                in_background = False
                current = Scenario(line.split(":", 1)[1].strip(), path.relative_to(ROOT).as_posix(),
                                   feature_tags + pending_tags, list(background))
                scenarios.append(current)
                pending_tags = []
            elif re.match(r"(Given|When|Then|And|But) ", line):
                text = line.split(" ", 1)[1]
                (background if in_background else current.steps).append(text)
    return scenarios


@dataclass
class StepModule:
    path: str
    patterns: list[re.Pattern[str]]
    page_objects: list[str]


def parse_step_modules() -> list[StepModule]:
    modules = []
    for path in sorted(STEPS_DIR.glob("*.py")):
        source = path.read_text(encoding="utf-8")
        patterns = []
        for template in re.findall(r"@(?:given|when|then)\((?:text_step|parsers\.parse)?\(?\s*(['\"])(.*?)\1", source):
            text = template[1].replace("\\'", "'")
            parts = re.split(r"\{[a-z_]+(?::[A-Za-z]+)?\}", text)
            patterns.append(re.compile("(?:.+?)".join(re.escape(p) for p in parts)))
        page_objects = re.findall(r"from tests\.pages\.[\w.]+ import ([\w, ]+)", source)
        names = sorted({name.strip() for group in page_objects for name in group.split(",") if name.strip()})
        modules.append(StepModule(path.relative_to(ROOT).as_posix(), patterns,
                                  [n for n in names if n[0].isupper() and n not in {"HeldRequests"}]))
    return modules


class CollectedItems:
    """pytest plugin: records the marker names of every collected test."""

    def __init__(self) -> None:
        self.markers: dict[str, set[str]] = {}

    def pytest_collection_modifyitems(self, items: list[pytest.Item]) -> None:
        for item in items:
            self.markers[item.nodeid] = {m.name for m in item.iter_markers()}


def collect() -> CollectedItems:
    collected = CollectedItems()
    code = pytest.main(["--collect-only", "-q", "-p", "no:cacheprovider", str(ROOT / "tests")], plugins=[collected])
    if code != 0:
        sys.exit(f"RTM gate Blocked: pytest --collect-only failed with exit code {code}; docs/rtm.xlsx was not changed")
    return collected


def parse_junits(paths: list[Path]) -> tuple[dict[str, str], str]:
    """Outcomes of several JUnit files in order: a later file (a rerun after a fix) overrides earlier outcomes."""
    outcomes: dict[str, str] = {}
    run_date = ""
    for path in paths:
        file_outcomes, file_date = parse_junit(path)
        outcomes.update(file_outcomes)
        run_date = max(run_date, file_date)
    return outcomes, run_date


def parse_junit(path: Path) -> tuple[dict[str, str], str]:
    """Outcome per node ID (passed / failed / skipped) and the run date."""
    root = ET.parse(path).getroot()
    suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
    run_date = (suites[0].get("timestamp") or "")[:10] if suites else ""
    outcomes = {}
    for case in root.iter("testcase"):
        nodeid = f"{case.get('classname').replace('.', '/')}.py::{case.get('name')}"
        if case.find("failure") is not None or case.find("error") is not None:
            outcomes[nodeid] = "Failed"
        elif case.find("skipped") is not None:
            outcomes[nodeid] = "Skipped"
        else:
            outcomes[nodeid] = "Passed"
    return outcomes, run_date


def testdata_keys(sheet: str) -> set[str]:
    if not TESTDATA_FILE.exists():
        return set()
    workbook = load_workbook(TESTDATA_FILE, read_only=True)
    try:
        if sheet not in workbook.sheetnames:
            return set()
        rows = workbook[sheet].iter_rows(values_only=True)
        headers = list(next(rows))
        index = headers.index("TC ID")
        return {row[index] for row in rows if row[index]}
    finally:
        workbook.close()


# ---------- Rows ----------

def marker_of(tc_id: str) -> str:
    return tc_id.replace("-", "_")


def execution_status(tc_id: str, collected: CollectedItems, outcomes: dict[str, str]) -> str:
    results = [outcomes[n] for n, markers in collected.markers.items() if marker_of(tc_id) in markers and n in outcomes]
    if not results:
        return "Not Run"
    if "Failed" in results:
        return "Failed"
    return "Passed" if all(r == "Passed" for r in results) else "Skipped"


def not_automated_reason(case: TestCase) -> str:
    if case.ai:
        return AI_NOT_AUTOMATED
    if case.status.startswith("Ready"):
        return "No bound scenario found for this Ready case"
    return f"Excluded from automation: status {case.status}; dependency {case.dependency}"


def build(source: Source, collected: CollectedItems, outcomes: dict[str, str], run_date: str,
          defects: dict[str, dict[str, str]]) -> tuple[list[list], list[list], list[list], list[list]]:
    app, domain = source.application, source.domain
    cases = parse_test_cases(source)
    requirements = parse_requirements(source)
    rules = parse_rules(source)
    ai_rules = parse_ai_rules(source)
    ai_spec = parse_ai_spec(source)
    scenarios = parse_features(source)
    step_modules = parse_step_modules()
    data_keys = testdata_keys(source.testdata_sheet)
    collected_tags = set().union(*collected.markers.values()) if collected.markers else set()

    by_tc: dict[str, list[Scenario]] = defaultdict(list)
    for scenario in scenarios:
        for tag in scenario.tags:
            if tag.startswith("TC_"):
                by_tc[tag].append(scenario)

    rtm, gaps = [], []
    status_by_tc: dict[str, tuple[str, str]] = {}
    for case in cases:
        tc_scenarios = by_tc.get(marker_of(case.tc_id), [])
        automated = bool(tc_scenarios) and marker_of(case.tc_id) in collected_tags
        used_modules = sorted({m.path for s in tc_scenarios for step in s.steps for m in step_modules
                               if any(p.fullmatch(step) for p in m.patterns)})
        page_objects = sorted({po for m in step_modules if m.path in used_modules for po in m.page_objects})
        layer = ("API" if any("api_steps" in m for m in used_modules) else "UI") if automated else ""
        run_status = execution_status(case.tc_id, collected, outcomes) if automated else "Not Run"
        defect = defects.get(case.tc_id, {})
        cd = re.findall(r"CD-\d+", case.status)
        defect_id = defect.get("defect_id") or (", ".join(cd) if run_status == "Failed" and cd else "")
        classification = defect.get("classification") or ("Application" if run_status == "Failed" and cd else "")
        remarks = []
        if not automated:
            remarks.append(not_automated_reason(case))
        if run_status == "Failed" and not classification:
            remarks.append("Failure not yet classified")
        if defect.get("remarks"):
            remarks.append(defect["remarks"])
        if cd and automated:
            remarks.append(f"Candidate-defect case ({', '.join(cd)}): asserts the approved rule, expected to fail until fixed")
        status_by_tc[case.tc_id] = ("Automated" if automated else "Not Automated", run_status)

        rule_ids = [case.ai_rule] if case.ai else (case.brs or [""])
        for req in case.reqs or [""]:
            for rule_id in rule_ids:
                rule = (ai_rules if case.ai else rules).get(rule_id, {})
                requirement = requirements.get(req, {})
                row_remarks = list(remarks)
                if not req:
                    row_remarks.append("No REQ ID in the source docs for this rule (mapping flagged, not invented)")
                rtm.append([
                    app, domain, req, requirement.get("description", ""), requirement.get("source", ""), rule_id,
                    rule.get("description", ""), rule.get("priority", ""), case.tc_id, case.description,
                    case.test_type, layer or ("Evaluation Harness" if case.ai else rule.get("layer", "").split(",")[0]),
                    status_by_tc[case.tc_id][0],
                    "; ".join(sorted({s.feature_file for s in tc_scenarios})) if automated else "",
                    "; ".join(s.name for s in tc_scenarios) if automated else "",
                    "; ".join(used_modules), ", ".join(page_objects),
                    f"{source.testdata_sheet} / {case.tc_id}" if case.tc_id in data_keys else "",
                    " ".join(f"@{t}" for t in sorted({t for s in tc_scenarios for t in s.tags})),
                    run_status, run_date if run_status != "Not Run" else "", defect_id, classification,
                    "; ".join(row_remarks),
                ])

    # Gaps
    rules_with_reqs = {req for r in rules.values() for req in r["reqs"]}
    for req in requirements:
        if req not in rules_with_reqs:
            gaps.append([app, domain, "Requirement with no business rule", req, requirements[req]["description"]])
    tested_rules = {br for c in cases if not c.ai for br in c.brs}
    for rule_id in rules:
        if rule_id not in tested_rules:
            gaps.append([app, domain, "Business rule with no test case", rule_id, rules[rule_id]["description"]])
    for case in cases:
        if status_by_tc[case.tc_id][0] != "Automated":
            gaps.append([app, domain, "AI test case with no automation" if case.ai else "Test case with no automation",
                         case.tc_id, not_automated_reason(case)])
    for scenario in scenarios:
        if not any(t.startswith("TC_") for t in scenario.tags) or not any(t.startswith("BR_") for t in scenario.tags):
            gaps.append([app, domain, "Orphan scenario (no TC or BR tag)", scenario.name, scenario.feature_file])
    for conflict_id, text in parse_conflicts(source):
        gaps.append([app, domain, "Conflict / candidate defect (business-rule-gap-analysis.md)", conflict_id, text])
    ai_tested = {c.ai_rule for c in cases if c.ai and status_by_tc[c.tc_id][0] == "Automated"}
    for rule_id, rule in ai_rules.items():
        if rule_id not in {c.ai_rule for c in cases if c.ai}:
            gaps.append([app, domain, "AI rule with no test case", rule_id, rule["description"]])
        if rule_id not in ai_tested:
            gaps.append([app, domain, "AI rule with no automated test", rule_id, AI_NOT_AUTOMATED])
        if "Required" in rule["threshold"] or "Required" in rule["runs"]:
            gaps.append([app, domain, "AI rule Threshold Required / Runs Required", rule_id,
                         f"Threshold: {rule['threshold']}; Runs: {rule['runs']}"])
        if "Human Review" in rule["method"]:
            gaps.append([app, domain, "AI rule needing human review", rule_id, rule["method"]])
    for case in cases:
        if case.ai and not case.ai_rule:
            gaps.append([app, domain, "AI test case with no AI Rule ID", case.tc_id, case.description])

    # Summary
    standard = [c for c in cases if not c.ai]
    ai_cases = [c for c in cases if c.ai]

    def automated_count(group: list[TestCase]) -> int:
        return sum(status_by_tc[c.tc_id][0] == "Automated" for c in group)

    def percent(part: int, whole: int) -> str:
        return f"{100 * part / whole:.1f}%" if whole else "n/a"

    covered_reqs = {r for c in standard if status_by_tc[c.tc_id][0] == "Automated" for r in c.reqs}
    covered_rules = {b for c in standard if status_by_tc[c.tc_id][0] == "Automated" for b in c.brs}
    runs = defaultdict(int)
    for c in standard:
        runs[status_by_tc[c.tc_id][1]] += 1
    zero_rules = [r for r, v in ai_rules.items() if v["zero"].lower().startswith("yes")]
    metrics = [
        ("Generated date", date.today().isoformat()),
        ("Source artifacts", "docs/test-scenarios.md; requirement-summary.md; business-rule.md; business-rule-gap-analysis.md; "
                             "ai/ai-behavior-rules.md; feature files; tests/steps; pytest --collect-only; JUnit XML"),
        ("Last execution date", run_date or "Not run"),
        ("Total requirements", len(requirements)),
        ("Total business rules", len(rules)),
        ("Total standard test cases", len(standard)),
        ("Automated standard test cases", automated_count(standard)),
        ("Automation % (standard)", percent(automated_count(standard), len(standard))),
        ("Requirement coverage % (>= 1 automated TC)", percent(len(covered_reqs & set(requirements)), len(requirements))),
        ("Business rule coverage % (>= 1 automated TC)", percent(len(covered_rules & set(rules)), len(rules))),
        ("Execution: Passed", runs["Passed"]),
        ("Execution: Failed", runs["Failed"]),
        ("Execution: Skipped", runs["Skipped"]),
        ("Execution: Not Run", runs["Not Run"]),
        ("Total AI rules", len(ai_rules)),
        ("Total AI test cases", len(ai_cases)),
        ("Automated AI test cases", automated_count(ai_cases)),
        ("AI rule coverage % (>= 1 automated TC)", percent(len(ai_tested), len(ai_rules))),
        ("Zero-tolerance AI rules", f"{len(zero_rules)} (none executed)" if not ai_tested else len(zero_rules)),
        ("AI thresholds met / not met", "0 / 0 (no AI case executed)"),
        ("AI rules with Threshold Required", sum("Required" in v["threshold"] for v in ai_rules.values())),
    ]
    summary = [[app, domain, name, value] for name, value in metrics]

    # AI Evaluation
    ai_rows = []
    for case in ai_cases:
        spec = ai_spec.get(case.tc_id, [""] * 11)
        rule = ai_rules.get(case.ai_rule, {})
        ai_rows.append([app, domain, case.tc_id, case.ai_rule, rule.get("category", ""), rule.get("risk", ""),
                        spec[3], spec[5], spec[4], rule.get("zero", ""), spec[7], "", "Not run", "",
                        spec[10] if len(spec) > 10 else "", f"No AI cases automated: {AI_NOT_AUTOMATED}"])
    return rtm, summary, gaps, ai_rows


# ---------- Workbook ----------

def kept_rows(workbook: Workbook, sheet: str, drop) -> list[list]:
    if sheet not in workbook.sheetnames:
        return []
    rows = list(workbook[sheet].iter_rows(values_only=True))[1:]
    return [list(r) for r in rows if any(v is not None for v in r) and not drop(r)]


def write_sheet(workbook: Workbook, name: str, headers: list[str], rows: list[list]) -> None:
    if name in workbook.sheetnames:
        del workbook[name]
    sheet = workbook.create_sheet(name)
    sheet.append(headers)
    for cell in sheet[1]:
        cell.font = Font(bold=True)
    for row in rows:
        sheet.append(["" if v is None else v for v in row])
    sheet.freeze_panes = "A2"
    for index, header in enumerate(headers, start=1):
        sheet.column_dimensions[get_column_letter(index)].width = min(60, max(12, len(header) + 2))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--junit", type=Path, nargs="+", default=[],
                        help="JUnit XML of the latest run; extra files (reruns after a fix) override earlier outcomes")
    parser.add_argument("--defects", type=Path, help="JSON with defect ID, classification and remarks per TC ID")
    args = parser.parse_args()

    collected = collect()
    outcomes, run_date = parse_junits(args.junit)
    defects = json.loads(args.defects.read_text(encoding="utf-8")) if args.defects else {}

    new = {name: [] for name in SHEETS}
    refreshed_cases, refreshed_domains = set(), set()
    for source in SOURCES:
        rtm, summary, gaps, ai_rows = build(source, collected, outcomes, run_date, defects)
        new["RTM"] += rtm
        new["Summary"] += summary
        new["Gaps"] += gaps
        new["AI Evaluation"] += ai_rows or [[source.application, source.domain] + [""] * 13 + ["No AI cases automated"]]
        refreshed_cases |= {(r[0], r[1], r[8]) for r in rtm}
        refreshed_domains.add((source.application, source.domain))

    workbook = load_workbook(RTM_FILE) if RTM_FILE.exists() else Workbook()
    for name, headers in SHEETS.items():
        if name == "RTM":
            keep = kept_rows(workbook, name, lambda r: (r[0], r[1], r[8]) in refreshed_cases)
        else:
            keep = kept_rows(workbook, name, lambda r: (r[0], r[1]) in refreshed_domains)
        write_sheet(workbook, name, headers, keep + new[name])
    if "Sheet" in workbook.sheetnames and workbook["Sheet"].max_row == 1 and workbook["Sheet"]["A1"].value is None:
        del workbook["Sheet"]  # the empty default sheet of a new workbook
    workbook.save(RTM_FILE)
    print(f"Wrote {RTM_FILE.relative_to(ROOT)}: {len(new['RTM'])} RTM rows refreshed for "
          f"{', '.join(f'{a} / {d}' for a, d in sorted(refreshed_domains))}")


if __name__ == "__main__":
    main()
