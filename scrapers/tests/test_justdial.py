"""Unit tests for JustDial scraper utilities (no live network calls)."""

import os
import tempfile

from utils.excel import _make_sheet_name, append_to_sheet
from utils.phone import dedup, normalize

# --- phone helpers ---


def test_normalize_10_digit():
    assert normalize("9876543210") == "+919876543210"


def test_normalize_with_country_code():
    assert normalize("919876543210") == "+919876543210"


def test_normalize_strips_formatting():
    assert normalize("98765 43210") == "+919876543210"
    assert normalize("+91-98765-43210") == "+919876543210"


def test_normalize_empty():
    assert normalize("") == ""


def test_dedup_removes_duplicates():
    records = [
        {"call_number": "+911111111111", "business_name": "A"},
        {"call_number": "+911111111111", "business_name": "A duplicate"},
        {"call_number": "+912222222222", "business_name": "B"},
    ]
    result = dedup(records)
    assert len(result) == 2
    assert result[0]["business_name"] == "A"
    assert result[1]["business_name"] == "B"


def test_dedup_preserves_no_phone_rows():
    records = [
        {"call_number": "", "business_name": "No phone"},
        {"call_number": "", "business_name": "Also no phone"},
    ]
    result = dedup(records)
    # Rows without a call number are kept as-is (not keyed)
    assert len(result) == 2


# --- sheet name helper ---


def test_sheet_name_truncated():
    name = _make_sheet_name(
        "A Very Long Category Name Indeed", "Somewhere Far Away City"
    )
    assert len(name) <= 31


def test_sheet_name_strips_invalid_chars():
    name = _make_sheet_name("Cat/egory", "Loc*ation")
    for ch in r"\/*?:[]":
        assert ch not in name


# --- excel writer ---


def test_append_creates_file_and_sheet():
    with tempfile.TemporaryDirectory() as tmpdir:
        path = os.path.join(tmpdir, "test.xlsx")
        rows = [
            {
                "business_name": "Acme",
                "address": "Delhi",
                "call_number": "+911234567890",
                "whatsapp_number": "",
            }
        ]
        written = append_to_sheet(
            path, category="Plumbers", location="Delhi", rows=rows
        )
        assert written == 1
        assert os.path.exists(path)


def test_append_idempotent_sheet_creation():
    with tempfile.TemporaryDirectory() as tmpdir:
        path = os.path.join(tmpdir, "test.xlsx")
        rows = [
            {
                "business_name": "Acme",
                "address": "Delhi",
                "call_number": "+911234567890",
                "whatsapp_number": "",
            }
        ]
        append_to_sheet(path, category="Plumbers", location="Delhi", rows=rows)
        append_to_sheet(path, category="Plumbers", location="Delhi", rows=rows)

        import openpyxl

        wb = openpyxl.load_workbook(path)
        ws = wb["Plumbers_Delhi"]
        # header row + 2 data rows
        assert ws.max_row == 3


def test_append_multiple_sheets():
    with tempfile.TemporaryDirectory() as tmpdir:
        path = os.path.join(tmpdir, "test.xlsx")
        row = [
            {
                "business_name": "X",
                "address": "",
                "call_number": "+911111111111",
                "whatsapp_number": "",
            }
        ]
        append_to_sheet(path, category="Electricians", location="Gurgaon", rows=row)
        append_to_sheet(path, category="Plumbers", location="Delhi", rows=row)

        import openpyxl

        wb = openpyxl.load_workbook(path)
        assert "Electricians_Gurgaon" in wb.sheetnames
        assert "Plumbers_Delhi" in wb.sheetnames
