import csv
import io
from datetime import datetime
from typing import Iterable

from openpyxl import load_workbook


EXPECTED_HEADERS = ["full_name", "address", "date_of_birth", "mobile_phone", "email"]


def parse_csv(content: bytes) -> Iterable[dict]:
    text_stream = io.StringIO(content.decode("utf-8"))
    reader = csv.DictReader(text_stream)
    for row in reader:
        yield normalize_row(row)


def parse_excel(content: bytes) -> Iterable[dict]:
    wb = load_workbook(io.BytesIO(content), read_only=True)
    sheet = wb.active
    rows = sheet.iter_rows(values_only=True)
    headers = [str(h).strip() for h in next(rows)]
    for row in rows:
        row_dict = {headers[i]: row[i] for i in range(len(headers))}
        yield normalize_row(row_dict)


def normalize_row(row: dict) -> dict:
    normalized = {k: (v.strip() if isinstance(v, str) else v) for k, v in row.items()}
    dob = normalized.get("date_of_birth")
    if isinstance(dob, str) and dob:
        normalized["date_of_birth"] = datetime.strptime(dob, "%Y-%m-%d").date()
    return normalized
