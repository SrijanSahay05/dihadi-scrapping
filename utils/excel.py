from pathlib import Path

import openpyxl
from openpyxl import Workbook

COLUMNS = ["Business Name", "Address", "Call Number", "WhatsApp Number"]
_SHEET_NAME_MAX = 31


def _make_sheet_name(category: str, location: str) -> str:
    raw = f"{category}_{location}"
    # Excel sheet names cannot exceed 31 chars or contain these chars
    for ch in r"\/*?:[]":
        raw = raw.replace(ch, "")
    return raw[:_SHEET_NAME_MAX]


def append_to_sheet(
    filepath: str, category: str, location: str, rows: list[dict]
) -> int:
    """Append rows to the appropriate sheet, creating the file/sheet if needed.

    Returns the number of rows written.
    """
    if not rows:
        return 0

    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet_name = _make_sheet_name(category, location)

    if path.exists():
        wb = openpyxl.load_workbook(filepath)
    else:
        wb = Workbook()
        # Remove default empty sheet created by openpyxl
        if "Sheet" in wb.sheetnames:
            del wb["Sheet"]

    if sheet_name not in wb.sheetnames:
        ws = wb.create_sheet(sheet_name)
        ws.append(COLUMNS)
    else:
        ws = wb[sheet_name]

    for record in rows:
        ws.append(
            [
                record.get("business_name", ""),
                record.get("address", ""),
                record.get("call_number", ""),
                record.get("whatsapp_number", ""),
            ]
        )

    wb.save(filepath)
    return len(rows)
