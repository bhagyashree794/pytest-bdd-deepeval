"""Create or refresh the 'Sessions' sheet of docs/testdata.xlsx (Kyxo / development-sessions).

Other sheets in the workbook are left untouched. Rows are keyed by Test Case ID.
Multi-valued cells use ';' as separator because session titles can contain commas.
"""
from pathlib import Path

from openpyxl import Workbook, load_workbook

WORKBOOK = Path(__file__).resolve().parents[1] / "docs" / "testdata.xlsx"
SHEET = "Sessions"
HEADERS = [
    "TC ID", "Session Title", "Search Text", "Expected Titles", "Absent Titles",
    "Expected State", "Group Heading", "Sharing State",
]

HOTEL = "Build Hotel Booking Website with React"
README = "Add Comment Line to README"
TODO = "Build To Do List Application"
ARCHIVE_TARGET = "Define Task Scope and Objectives"
SHOPPING = ["Initialize a Shopping Website Project", "Initialize Shopping Website Project With Tests",
            "Review Shopping Website Code"]


def row(tc: int, title: str = "", search: str = "", expected: list[str] | None = None,
        absent: list[str] | None = None, state: str = "", group: str = "", sharing: str = "") -> list[str]:
    return [f"TC-KYXO-SESS-{tc:03d}", title, search, ";".join(expected or []), ";".join(absent or []),
            state, group, sharing]


ROWS = [
    row(2, expected=[HOTEL, README]),
    row(3, title=ARCHIVE_TARGET, expected=[TODO, README]),
    row(6, expected=[HOTEL, README], state="Ready"),
    row(7, expected=["Initialize Shopping Website Project With Tests", "Plan Change to Main Branch"], state="Failed"),
    row(8, title=ARCHIVE_TARGET, state="Failed"),
    row(9, title=ARCHIVE_TARGET),
    row(10, title=ARCHIVE_TARGET, state="Failed"),
    row(11, expected=[HOTEL]),
    row(12, expected=[HOTEL]),
    row(13, expected=[HOTEL]),
    row(14, title=HOTEL, sharing="Private"),
    row(17, title=README),
    row(18, search=TODO, expected=[TODO], absent=[README]),
    row(19, search="Shopping", expected=SHOPPING, absent=[HOTEL]),
    row(20, search="Shopping", expected=[HOTEL, README]),
    row(21, search="zzqxj-no-match", expected=[HOTEL, README], absent=[TODO]),
    row(22, expected=[HOTEL]),
    row(23, expected=[HOTEL, README], group="Older"),
]


def main() -> None:
    workbook = load_workbook(WORKBOOK) if WORKBOOK.exists() else Workbook()
    if SHEET in workbook.sheetnames:
        del workbook[SHEET]
    elif workbook.sheetnames == ["Sheet"]:
        del workbook["Sheet"]
    sheet = workbook.create_sheet(SHEET)
    sheet.append(HEADERS)
    for data_row in ROWS:
        sheet.append(data_row)
    workbook.save(WORKBOOK)


if __name__ == "__main__":
    main()
