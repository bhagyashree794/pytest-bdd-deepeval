"""Reads docs/testdata.xlsx, one sheet per feature, rows keyed by Test Case ID."""
from dataclasses import dataclass
from pathlib import Path

from openpyxl import load_workbook

WORKBOOK = Path(__file__).resolve().parents[2] / "docs" / "testdata.xlsx"


def _split(value: object) -> tuple[str, ...]:
    return tuple(part.strip() for part in str(value or "").split(";") if part.strip())


@dataclass(frozen=True)
class SessionsData:
    tc_id: str
    session_title: str = ""
    search_text: str = ""
    expected_titles: tuple[str, ...] = ()
    absent_titles: tuple[str, ...] = ()
    expected_state: str = ""
    group_heading: str = ""
    sharing_state: str = ""


def load_sessions_data(tc_id: str) -> SessionsData:
    """Return the 'Sessions' sheet row for the TC ID; raise when the sheet has no row for it."""
    workbook = load_workbook(WORKBOOK, read_only=True, data_only=True)
    try:
        rows = workbook["Sessions"].iter_rows(values_only=True)
        headers = [str(h) for h in next(rows)]
        records = [dict(zip(headers, values)) for values in rows]
    finally:
        workbook.close()
    for record in records:
        if record["TC ID"] == tc_id:
            return SessionsData(
                tc_id=tc_id,
                session_title=str(record["Session Title"] or ""),
                search_text=str(record["Search Text"] or ""),
                expected_titles=_split(record["Expected Titles"]),
                absent_titles=_split(record["Absent Titles"]),
                expected_state=str(record["Expected State"] or ""),
                group_heading=str(record["Group Heading"] or ""),
                sharing_state=str(record["Sharing State"] or ""),
            )
    raise LookupError(f"No row for {tc_id} in docs/testdata.xlsx sheet Sessions")
