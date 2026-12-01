"""Reads docs/testdata.xlsx, one sheet per feature/domain, rows keyed by Test Case ID in a 'TC ID' column."""
from pathlib import Path

from openpyxl import load_workbook

WORKBOOK = Path(__file__).resolve().parents[2] / "docs" / "testdata.xlsx"
KEY_COLUMN = "TC ID"


def _read_sheet(sheet: str) -> list[dict[str, str]]:
    workbook = load_workbook(WORKBOOK, read_only=True, data_only=True)
    try:
        rows = workbook[sheet].iter_rows(values_only=True)
        headers = [str(h) for h in next(rows)]
        records = [dict(zip(headers, values)) for values in rows]
    finally:
        workbook.close()
    return [{key: "" if value is None else str(value) for key, value in record.items()} for record in records]


def load_testdata(sheet: str, tc_id: str) -> dict[str, str]:
    """Return the row of the sheet for the TC ID (hyphen form, e.g. TC-101) as {header: value}.

    Raises when the workbook, the sheet or the row is missing, so a test never runs with absent data.
    """
    for record in _read_sheet(sheet):
        if record.get(KEY_COLUMN) == tc_id:
            return record
    raise LookupError(f"No row for {tc_id} in sheet '{sheet}' of {WORKBOOK.name}")


def load_table(sheet: str, key_column: str) -> dict[str, dict[str, str]]:
    """Return every row of a lookup sheet as {key: {header: value}}, keyed by the given column."""
    table = {record[key_column]: record for record in _read_sheet(sheet) if record.get(key_column)}
    if not table:
        raise LookupError(f"Sheet '{sheet}' of {WORKBOOK.name} has no rows keyed by '{key_column}'")
    return table
