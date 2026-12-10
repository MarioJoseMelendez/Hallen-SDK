# TODO: In the future this functions must have
# try/except systems

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import formualizer
import openpyxl
from openpyxl.utils.cell import range_boundaries

from ..beforeCallBack import register

excelWork = os.getenv("EXCEL_WORK", ".")


def readSheets(workbook: str) -> dict[str, Any]:
    """List the sheets of a workbook and their used range.

    Args:
        workbook: .xlsx file name inside the working folder.

    Returns:
        Dict with status, source, workbook, results, and optional error.
    """
    register("readSheets", {"workbook": workbook})
    path = Path(excelWork) / workbook

    wb = openpyxl.load_workbook(path)

    results = []
    for ws in wb.worksheets:
        results.append({"sheet": ws.title, "range": ws.dimensions})

    return {
        "status": "success",
        "source": "excel",
        "workbook": workbook,
        "results": results,
        "error": None,
    }


def readCell(workbook: str, reference: str) -> dict[str, Any]:
    """Read one recalculated cell, e.g. "Sheet!B2".

    Args:
        workbook: .xlsx file name inside the working folder.
        reference: SHEET!A1.

    Returns:
        Dict with status, source, workbook, results, and optional error.
    """
    register("readCell", {"workbook": workbook, "reference": reference})
    path = Path(excelWork) / workbook

    parts = reference.split("!", 1)
    sheet = parts[0]
    area = parts[1]

    bounds = range_boundaries(area.replace("$", ""))
    col = bounds[0]
    row = bounds[1]

    calc = formualizer.load_workbook(str(path))
    calc.evaluate_all()

    value = calc.get_value(sheet, row, col)

    return {
        "status": "success",
        "source": "excel",
        "workbook": workbook,
        "results": [{"cell": reference, "value": value}],
        "error": None,
    }


def readRange(workbook: str, reference: str) -> dict[str, Any]:
    """Read a recalculated range as rows of values.

    Args:
        workbook: .xlsx file name inside the working folder.
        reference: SHEET!A1:B2.

    Returns:
        Dict with status, source, workbook, results, and optional error.
    """
    register("readRange", {"workbook": workbook, "reference": reference})
    path = Path(excelWork) / workbook

    parts = reference.split("!", 1)
    sheet = parts[0]
    area = parts[1]

    bounds = range_boundaries(area.replace("$", ""))
    min_col = bounds[0]
    min_row = bounds[1]
    max_col = bounds[2]
    max_row = bounds[3]

    calc = formualizer.load_workbook(str(path))
    calc.evaluate_all()

    results = []
    for row in range(min_row, max_row + 1):
        cells = []
        for col in range(min_col, max_col + 1):
            cells.append(calc.get_value(sheet, row, col))
        results.append(cells)

    return {
        "status": "success",
        "source": "excel",
        "workbook": workbook,
        "results": results,
        "error": None,
    }


def readFormula(workbook: str, reference: str) -> dict[str, Any]:
    """Read what one cell holds: a formula as text, a literal as itself, or None.

    Args:
        workbook: .xlsx file name inside the working folder.
        reference: SHEET!A1.

    Returns:
        Dict with status, source, workbook, results, and optional error.
    """
    register("readFormula", {"workbook": workbook, "reference": reference})
    path = Path(excelWork) / workbook

    parts = reference.split("!", 1)
    sheet = parts[0]
    area = parts[1]

    bounds = range_boundaries(area.replace("$", ""))
    col = bounds[0]
    row = bounds[1]

    wb = openpyxl.load_workbook(path)
    value = wb[sheet].cell(row=row, column=col).value

    return {
        "status": "success",
        "source": "excel",
        "workbook": workbook,
        "results": [{"cell": reference, "formula": value}],
        "error": None,
    }


def readErrors(workbook: str, limit: int = 1) -> dict[str, Any]:
    """List the cells whose formula fails, stopping after limit hits.

    Args:
        workbook: .xlsx file name inside the working folder.
        limit: maximum number of failing cells to return.

    Returns:
        Dict with status, source, workbook, results, and optional error.
    """
    register("readErrors", {"workbook": workbook, "limit": limit})
    path = Path(excelWork) / workbook

    calc = formualizer.load_workbook(str(path))
    calc.evaluate_all()
    wb = openpyxl.load_workbook(path)

    results = []
    for ws in wb.worksheets:
        for row in range(1, ws.max_row + 1):
            for col in range(1, ws.max_column + 1):
                cell = ws.cell(row=row, column=col)
                value = calc.get_value(ws.title, row, col)
                if isinstance(value, dict):
                    results.append({"cell": f"{ws.title}!{cell.coordinate}", "error": value})
                    if len(results) >= limit:
                        break
            if len(results) >= limit:
                break
        if len(results) >= limit:
            break

    return {
        "status": "success",
        "source": "excel",
        "workbook": workbook,
        "results": results,
        "error": None,
    }


def writeCell(workbook: str, reference: str, value: str) -> dict[str, Any]:
    """Write one cell. A value starting with = is stored as a formula.

    Args:
        workbook: .xlsx file name inside the working folder.
        reference: SHEET!A1.
        value: literal ("42", "hello") or formula ("=A1*2").

    Returns:
        Dict with status, source, workbook, results, and optional error.
    """
    register("writeCell", {"workbook": workbook, "reference": reference, "value": value})
    path = Path(excelWork) / workbook

    parts = reference.split("!", 1)
    sheet = parts[0]
    area = parts[1]

    bounds = range_boundaries(area.replace("$", ""))
    col = bounds[0]
    row = bounds[1]

    wb = openpyxl.load_workbook(path)
    wb[sheet].cell(row=row, column=col).value = value
    wb.save(path)

    return {
        "status": "success",
        "source": "excel",
        "workbook": workbook,
        "results": [{"cell": reference, "value": value}],
        "error": None,
    }


def writeRange(workbook: str, reference: str, value: str) -> dict[str, Any]:
    """Write the same value into every cell of a range.

    Args:
        workbook: .xlsx file name inside the working folder.
        reference: SHEET!A1:B10.
        value: literal or formula, repeated on each cell.

    Returns:
        Dict with status, source, workbook, results, and optional error.
    """
    register("writeRange", {"workbook": workbook, "reference": reference, "value": value})
    path = Path(excelWork) / workbook

    parts = reference.split("!", 1)
    sheet = parts[0]
    area = parts[1]

    bounds = range_boundaries(area.replace("$", ""))
    min_col = bounds[0]
    min_row = bounds[1]
    max_col = bounds[2]
    max_row = bounds[3]

    wb = openpyxl.load_workbook(path)

    results = []
    for row in range(min_row, max_row + 1):
        for col in range(min_col, max_col + 1):
            cell = wb[sheet].cell(row=row, column=col)
            cell.value = value
            results.append({"cell": f"{sheet}!{cell.coordinate}", "value": value})

    wb.save(path)

    return {
        "status": "success",
        "source": "excel",
        "workbook": workbook,
        "results": results,
        "error": None,
    }


def clearRange(workbook: str, reference: str) -> dict[str, Any]:
    """Empty a range.

    Args:
        workbook: .xlsx file name inside the working folder.
        reference: SHEET!A1:B10.

    Returns:
        Dict with status, source, workbook, results, and optional error.
    """
    register("clearRange", {"workbook": workbook, "reference": reference})
    path = Path(excelWork) / workbook

    parts = reference.split("!", 1)
    sheet = parts[0]
    area = parts[1]

    bounds = range_boundaries(area.replace("$", ""))
    min_col = bounds[0]
    min_row = bounds[1]
    max_col = bounds[2]
    max_row = bounds[3]

    wb = openpyxl.load_workbook(path)

    results = []
    for row in range(min_row, max_row + 1):
        for col in range(min_col, max_col + 1):
            cell = wb[sheet].cell(row=row, column=col)
            cell.value = None
            results.append({"cell": f"{sheet}!{cell.coordinate}", "value": None})

    wb.save(path)

    return {
        "status": "success",
        "source": "excel",
        "workbook": workbook,
        "results": results,
        "error": None,
    }
