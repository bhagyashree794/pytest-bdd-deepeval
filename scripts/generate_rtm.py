"""Generate or refresh docs/rtm.xlsx (the single Requirement - Test Case - Automation mapping).

Reads the documents, feature files and tags, step definitions, the test collection and the latest JUnit results.
Writes only docs/rtm.xlsx and replaces only the rows of the Application/Domain being refreshed.

Usage: python scripts/generate_rtm.py [--junit test-results/junit.xml]
Exit code 1 (and no workbook change) when pytest collection fails: the RTM gate is then Blocked.
"""
import argparse
import ast
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
RTM_FILE = DOCS / "rtm.xlsx"

APPLICATION = "Kyxo"
DOMAIN = "development-sessions"
SECTION = "Kyxo / development-sessions"
DOMAIN_DOCS = DOCS / "kyxo" / DOMAIN
FEATURE_GLOB = "tests/features/development/*.feature"
STEP_FILES = [ROOT / "tests" / "steps" / "common_steps.py", ROOT / "tests" / "steps" / "development_sessions_steps.py"]
TESTDATA_SHEET = "Sessions"

RTM_HEADERS = [
    "Application", "Domain", "Requirement ID", "Requirement Description", "Requirement Source", "Business Rule ID",
    "Business Rule Description", "Priority", "Test Case ID", "Test Case Title", "Test Type", "Automation Layer",
    "Automation Status", "Feature File", "Scenario Name", "Step Definition Files", "Page Objects Used",
    "Test Data Reference", "Tags", "Last Execution Status", "Last Execution Date", "Defect ID",
    "Defect Classification", "Remarks",
]
GAP_HEADERS = ["Application", "Domain", "Gap Type", "Item", "Detail"]


@dataclass
class TestCase:
    tc_id: str
    reqs: list[str]
    description: str
    test_type: str
    automatable: str


@dataclass
class Scenario:
    name: str
    feature_file: str
    tags: list[str]
    steps: list[str]
    tc_id: str = ""
    brs: list[str] = field(default_factory=list)


def norm_id(marker: str) -> str:
    return marker.replace("_", "-")


def table_rows(text: str) -> list[list[str]]:
    rows = []
    for line in text.splitlines():
        if line.startswith("|") and not re.match(r"^\|[\s\-|]+$", line):
            rows.append([cell.strip() for cell in line.strip().strip("|").split("|")])
    return rows


def section(text: str, heading: str) -> str:
    match = re.search(rf"^## {re.escape(heading)}\s*$(.*?)(?=^## |\Z)", text, re.S | re.M)
    return match.group(1) if match else ""


def parse_test_cases() -> list[TestCase]:
    body = section((DOCS / "test-scenarios.md").read_text(encoding="utf-8"), SECTION)
    cases = []
    for row in table_rows(body):
        if row[0].startswith("TC-"):
            cases.append(TestCase(
                tc_id=row[0], reqs=re.findall(r"REQ-[A-Z]+-[A-Z]+-\d+", row[1]), description=row[2],
                test_type={"+ve": "Positive", "-ve": "Negative"}.get(row[7], row[7]), automatable=row[8]))
    return cases


def parse_requirements() -> dict[str, dict[str, str]]:
    text = (DOMAIN_DOCS / "requirement-summary.md").read_text(encoding="utf-8")
    result = {}
    for row in table_rows(text):
        if row[0].startswith("REQ-KYXO-SESS-") and len(row) >= 11:
            result[row[0]] = {"description": f"{row[1]}: {row[2]}", "source": row[9]}
    return result


def parse_rules() -> dict[str, dict[str, object]]:
    text = (DOMAIN_DOCS / "business-rule.md").read_text(encoding="utf-8")
    rules = {}
    for block in re.split(r"^## Rule ", text, flags=re.M)[1:]:
        rule_id = block.split("\n", 1)[0].strip()

        def field_value(label: str) -> str:
            found = re.search(rf"^- {label}: (.*)$", block, re.M)
            return found.group(1).strip() if found else ""

        layer = field_value("Automation Layer")
        rules[rule_id] = {
            "reqs": re.findall(r"REQ-[A-Z]+-[A-Z]+-\d+", field_value("Requirement")),
            "description": field_value("Business Rule"),
            "priority": field_value("Priority"),
            "layer": (re.match(r"(UI|API|Integration|Manual|Evaluation Harness)", layer) or [None, "UI"])[1],
        }
    return rules


def parse_conflicts() -> list[tuple[str, str]]:
    text = (DOMAIN_DOCS / "business-rule-gap-analysis.md").read_text(encoding="utf-8")
    return [(row[0], row[1]) for row in table_rows(section(text, "Conflicting Rules (carried forward, unresolved)"))
            if row[0].startswith("GAP-")]


def parse_features() -> list[Scenario]:
    scenarios = []
    for path in sorted(ROOT.glob(FEATURE_GLOB)):
        background: list[str] = []
        tags: list[str] = []
        feature_tags: list[str] = []
        current: Scenario | None = None
        in_background = False
        for raw in path.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if line.startswith("@"):
                tags += re.findall(r"@([A-Za-z0-9_]+)", line)
            elif line.startswith("Feature:"):
                feature_tags, tags = tags, []
            elif line.startswith("Background:"):
                in_background, current = True, None
            elif line.startswith(("Scenario:", "Scenario Outline:")):
                in_background = False
                name = line.split(":", 1)[1].strip()
                current = Scenario(name, path.relative_to(ROOT).as_posix(), feature_tags + tags, list(background))
                current.tc_id = next((norm_id(t) for t in tags if t.startswith("TC_")), "")
                current.brs = [norm_id(t) for t in tags if t.startswith("BR_")]
                scenarios.append(current)
                tags = []
            elif re.match(r"^(Given|When|Then|And|But) ", line):
                step = re.sub(r"^(Given|When|Then|And|But) ", "", line)
                (background if in_background else current.steps if current else background).append(step)
    return scenarios


def python_test_name(scenario_name: str) -> str:
    return "test_" + re.sub(r"\W", "", re.sub(r"\s+", "_", scenario_name.strip())).lower()


def collected_tests() -> set[str]:
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q", "-p", "no:cacheprovider"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8")
    if result.returncode != 0:
        raise SystemExit("pytest --collect-only failed: the RTM gate is Blocked (no workbook change).")
    return set(re.findall(r"::(test_\w+)", result.stdout))


def step_definitions() -> list[tuple[re.Pattern[str], str, set[str]]]:
    definitions = []
    for path in STEP_FILES:
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            if not isinstance(node, ast.FunctionDef):
                continue
            pages = {ast.unparse(a.annotation) for a in node.args.args if a.annotation} & {
                "WorkspacePage", "DevelopmentSessionsPage"}
            for decorator in node.decorator_list:
                if isinstance(decorator, ast.Call) and decorator.args:
                    first = decorator.args[0]
                    if isinstance(first, ast.Call) and first.args:
                        text = ast.literal_eval(first.args[0])
                        pattern = re.escape(text)
                        pattern = re.sub(r"\\\{\w+\\\}", ".+", pattern)
                    else:
                        pattern = re.escape(ast.literal_eval(first))
                    definitions.append((re.compile(f"^{pattern}$"), path.relative_to(ROOT).as_posix(), pages))
    return definitions


def fixture_page_objects() -> list[str]:
    """Page objects and helpers imported by the fixtures every automated scenario depends on (sign-in, page)."""
    names: list[str] = []
    for path in sorted((ROOT / "tests" / "fixtures").glob("*.py")):
        for module, imported in re.findall(r"^from (tests\.pages\.[\w.]+) import (.+)$", path.read_text(encoding="utf-8"), re.M):
            if module.endswith("cookie_banner"):
                names.append("cookie_banner.accept_cookies_whenever_shown")
            elif module.endswith("kyxo_login_page"):
                names.extend(n.strip() for n in imported.split(","))
    return names


def parse_results(junit: Path) -> dict[str, tuple[str, str, str]]:
    """Map python test name -> (status, date, short remark) from a JUnit file."""
    if not junit.exists():
        return {}
    results = {}
    for suite in ET.parse(junit).getroot().iter("testsuite"):
        stamp = suite.get("timestamp", "")[:10]
        for case in suite.iter("testcase"):
            failure = case.find("failure")
            error = case.find("error")
            if failure is not None or error is not None:
                node = failure if failure is not None else error
                message = " ".join((node.get("message") or "").split())[:240]
                results[case.get("name", "")] = ("Failed", stamp, message)
            elif case.find("skipped") is not None:
                results[case.get("name", "")] = ("Skipped", stamp, "")
            else:
                results[case.get("name", "")] = ("Passed", stamp, "")
    return results


def previous_execution() -> dict[str, tuple[str, str]]:
    if not RTM_FILE.exists():
        return {}
    workbook = load_workbook(RTM_FILE)
    try:
        if "RTM" not in workbook.sheetnames:
            return {}
        sheet = workbook["RTM"]
        headers = [c.value for c in sheet[1]]
        kept = {}
        for values in sheet.iter_rows(min_row=2, values_only=True):
            row = dict(zip(headers, values))
            if row["Application"] == APPLICATION and row["Domain"] == DOMAIN and row["Last Execution Status"] != "Not Run":
                kept[str(row["Test Case ID"])] = (str(row["Last Execution Status"]), str(row["Last Execution Date"] or ""))
        return kept
    finally:
        workbook.close()


def testdata_keys() -> set[str]:
    path = DOCS / "testdata.xlsx"
    if not path.exists():
        return set()
    workbook = load_workbook(path, read_only=True)
    try:
        if TESTDATA_SHEET not in workbook.sheetnames:
            return set()
        return {str(r[0]) for r in workbook[TESTDATA_SHEET].iter_rows(min_row=2, values_only=True) if r and r[0]}
    finally:
        workbook.close()


def build_rows(junit: Path) -> tuple[list[list[object]], list[list[object]]]:
    cases = parse_test_cases()
    requirements = parse_requirements()
    rules = parse_rules()
    scenarios = {s.tc_id: s for s in parse_features() if s.tc_id}
    collected = collected_tests()
    definitions = step_definitions()
    results = parse_results(junit)
    earlier = previous_execution()
    data_keys = testdata_keys()
    rows: list[list[object]] = []
    gaps: list[list[object]] = []

    for case in cases:
        scenario = scenarios.get(case.tc_id)
        automated = bool(scenario) and python_test_name(scenario.name) in collected
        remark = ""
        if automated:
            status = "Automated"
        elif case.description.startswith("MANUAL"):
            status, remark = "Manual Only", "Manual case; cannot be produced by automation in this scope"
        elif case.description.startswith("WITHDRAWN"):
            status, remark = "Not Automated", "Withdrawn 2026-11-19; ID retired, not reused"
        else:
            status, remark = "Not Automated", "No bound scenario collected"
        brs = scenario.brs if scenario else list(dict.fromkeys(
            re.findall(r"BR-KYXO-SESS-\d{3}", case.description)))[:1]
        modules: list[str] = []
        pages: list[str] = []
        exec_status, exec_date = "Not Run", ""
        if scenario:
            pages.extend(fixture_page_objects())
            for step in scenario.steps:
                for pattern, module, step_pages in definitions:
                    if pattern.match(step):
                        modules.append(module)
                        pages.extend(sorted(step_pages))
                        break
            name = python_test_name(scenario.name)
            if name in results:
                exec_status, exec_date, message = results[name]
                if exec_status == "Failed":
                    remark = f"Assertion: {message}"
            elif case.tc_id in earlier:
                exec_status, exec_date = earlier[case.tc_id]
                remark = f"Status carried over from the previous RTM ({exec_date or 'date unknown'}); not in the current JUnit results"
        if not automated and exec_status != "Not Run":
            exec_status, exec_date = "Not Run", ""
        for br in brs:
            rule = rules.get(br, {})
            rule_reqs = rule.get("reqs", [])
            matched = [r for r in case.reqs if r in rule_reqs] or case.reqs
            for req in matched:
                info = requirements.get(req, {})
                rows.append([
                    APPLICATION, DOMAIN, req, info.get("description", ""), info.get("source", ""), br,
                    rule.get("description", ""), rule.get("priority", ""), case.tc_id, case.description,
                    case.test_type, "Manual" if status == "Manual Only" else rule.get("layer", ""), status,
                    scenario.feature_file if scenario else "", scenario.name if scenario else "",
                    ", ".join(dict.fromkeys(modules)), ", ".join(dict.fromkeys(pages)),
                    f"testdata.xlsx / {TESTDATA_SHEET} / {case.tc_id}" if case.tc_id in data_keys else "",
                    ", ".join(f"@{t}" for t in scenario.tags) if scenario else "",
                    exec_status, exec_date, "", "", remark])

    covered_brs = {r[5] for r in rows}
    covered_reqs = {r[2] for r in rows}
    for rule_id in rules:
        if rule_id not in covered_brs:
            gaps.append([APPLICATION, DOMAIN, "Business rule with no test case", rule_id, rules[rule_id]["description"]])
    for req in requirements:
        if req not in covered_reqs:
            gaps.append([APPLICATION, DOMAIN, "Requirement with no test case", req, requirements[req]["description"]])
    for rule_id, rule in rules.items():
        if not rule["reqs"]:
            gaps.append([APPLICATION, DOMAIN, "Business rule with no requirement", rule_id, rule["description"]])
    automated_brs = {r[5] for r in rows if r[12] == "Automated"}
    for rule_id in rules:
        if rule_id in covered_brs and rule_id not in automated_brs:
            gaps.append([APPLICATION, DOMAIN, "Business rule with no automated test case", rule_id,
                         "All mapped test cases are manual, withdrawn or not automated"])
    for case in cases:
        if not any(r[8] == case.tc_id and r[12] == "Automated" for r in rows):
            reason = next((r[23] for r in rows if r[8] == case.tc_id), "")
            gaps.append([APPLICATION, DOMAIN, "Test case with no automation", case.tc_id, reason])
    for scenario in parse_features():
        if not scenario.tc_id or not scenario.brs:
            gaps.append([APPLICATION, DOMAIN, "Orphan scenario (no TC or BR tag)", scenario.name, scenario.feature_file])
    for gap_id, detail in parse_conflicts():
        gaps.append([APPLICATION, DOMAIN, "Conflict from business-rule-gap-analysis.md", gap_id, detail])
    return rows, gaps


def artifact_lines(junit: Path) -> list[list[object]]:
    artifacts = [DOCS / "test-scenarios.md", DOCS / "traceability.md", DOCS / "testdata.xlsx",
                 DOMAIN_DOCS / "business-rule.md", DOMAIN_DOCS / "requirement-summary.md", junit,
                 *sorted(ROOT.glob(FEATURE_GLOB))]
    return [["Source artifact", path.relative_to(ROOT).as_posix(),
             date.fromtimestamp(path.stat().st_mtime).isoformat() if path.exists() else "missing", APPLICATION + "/" + DOMAIN]
            for path in artifacts]


def summary_rows(rtm_rows: list[list[object]], junit: Path) -> list[list[object]]:
    groups: dict[tuple[str, str], list[list[object]]] = defaultdict(list)
    for row in rtm_rows:
        groups[(str(row[0]), str(row[1]))].append(row)
    lines: list[list[object]] = [["Generated", date.today().isoformat(), "",
                                  "Sources: docs, tests/features, tests/steps, pytest collection, JUnit results"]]
    lines.extend(artifact_lines(junit))
    lines.append(["Note", "Withdrawn test cases (retired IDs, e.g. TC-KYXO-SESS-015) are excluded from every test case "
                  "total and percentage; Manual Only cases are included in the denominators.", "", ""])
    lines.append([])
    lines.append(["Application", "Domain", "Metric", "Value"])
    for (application, domain), rows in sorted(groups.items()):
        reqs = {r[2] for r in rows}
        rules = {r[5] for r in rows}
        withdrawn = {r[8] for r in rows if "Withdrawn" in str(r[23])}
        tcs = {r[8] for r in rows} - withdrawn
        automated = [r for r in rows if r[12] == "Automated"]
        auto_tcs = {r[8] for r in automated}

        def pct(part: int, whole: int) -> str:
            return f"{100 * part / whole:.0f}%" if whole else "n/a"

        status_by_tc = {r[8]: r[19] for r in rows if r[8] in tcs}
        counts = {s: sum(1 for v in status_by_tc.values() if v == s) for s in ("Passed", "Failed", "Skipped", "Not Run")}
        metrics = [
            ("Total requirements", len(reqs)), ("Total business rules", len(rules)), ("Total test cases (excluding withdrawn)", len(tcs)), ("Withdrawn test cases (excluded)", len(withdrawn)),
            ("Requirement coverage (>= 1 automated TC)", pct(len({r[2] for r in automated}), len(reqs))),
            ("Business rule coverage (>= 1 automated TC)", pct(len({r[5] for r in automated}), len(rules))),
            ("Automation (automated TCs / total TCs)", pct(len(auto_tcs), len(tcs))),
            ("Execution: Passed", counts["Passed"]), ("Execution: Failed", counts["Failed"]),
            ("Execution: Skipped", counts["Skipped"]), ("Execution: Not Run", counts["Not Run"]),
        ]
        lines.extend([application, domain, name, value] for name, value in metrics)
    return lines


def write_workbook(rows: list[list[object]], gaps: list[list[object]], junit: Path) -> None:
    if RTM_FILE.exists():
        workbook = load_workbook(RTM_FILE)
    else:
        workbook = Workbook()
        del workbook[workbook.sheetnames[0]]
    other_rtm: list[list[object]] = []
    other_gaps: list[list[object]] = []
    for name, store in (("RTM", other_rtm), ("Gaps", other_gaps)):
        if name in workbook.sheetnames:
            for values in workbook[name].iter_rows(min_row=2, values_only=True):
                if values and not (values[0] == APPLICATION and values[1] == DOMAIN):
                    store.append(list(values))
            del workbook[name]
    if "Summary" in workbook.sheetnames:
        del workbook["Summary"]

    rtm = workbook.create_sheet("RTM", 0)
    rtm.append(RTM_HEADERS)
    for values in other_rtm + rows:
        rtm.append(values)
    summary = workbook.create_sheet("Summary", 1)
    for values in summary_rows(other_rtm + rows, junit):
        summary.append(values)
    gap_sheet = workbook.create_sheet("Gaps", 2)
    gap_sheet.append(GAP_HEADERS)
    for values in other_gaps + gaps:
        gap_sheet.append(values)

    summary_header = next(i for i, r in enumerate(summary.iter_rows(values_only=True), 1) if r and r[0] == "Application")
    for sheet, header_row in ((rtm, 1), (gap_sheet, 1), (summary, summary_header)):
        for cell in sheet[header_row]:
            cell.font = Font(bold=True)
        for index, column in enumerate(sheet.columns, start=1):
            longest = max((len(str(c.value)) for c in column if c.value is not None), default=10)
            sheet.column_dimensions[get_column_letter(index)].width = min(max(longest + 2, 12), 60)
    workbook.save(RTM_FILE)
    workbook.close()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--junit", default=str(ROOT / "test-results" / "junit.xml"))
    args = parser.parse_args()
    junit = Path(args.junit).resolve()
    rows, gaps = build_rows(junit)
    write_workbook(rows, gaps, junit)
    sys.stdout.write(f"docs/rtm.xlsx updated: {len(rows)} RTM rows, {len(gaps)} gap rows for {APPLICATION}/{DOMAIN}\n")


if __name__ == "__main__":
    main()
