"""One bounded action grid. Read values only, never evaluate or re-save an upload."""

import csv
import io
import re
import warnings
import zipfile
from unicodedata import east_asian_width

from core import day, integer, keys, label, need

_HEADER = ("日期", "行动", "状态", "动作码", "版本", "计划码")
_STATUS = {
    "": "",
    "done": "完成",
    "minimum": "保底",
    "partial": "部分",
    "missed": "未做",
    "excused": "免做",
}
_DECODE = {v: k for k, v in _STATUS.items()}
_MENU = '"' + ",".join(filter(None, _STATUS.values())) + '"'
_LIMIT = 279
_MAX_BYTES = 2 * 1024 * 1024


def _validate(row):
    keys(row, ("uid", "version", "date", "lever", "task", "status"))
    day(row["date"])
    integer(row["version"], 1, 2147483647)
    need(re.fullmatch("[a-z][a-z0-9_]{0,15}", label(row["lever"])), "grid_invalid")
    need(re.fullmatch("[0-9a-f]{32}", label(row["uid"])), "grid_invalid")
    label(row["task"])
    need(type(row["status"]) is str and row["status"] in _STATUS, "grid_invalid")
    return row


def _date_label(value):
    weekday = "一二三四五六日"[day(value).weekday()]
    return f"{value} 周{weekday}"


def _encode(row):
    _validate(row)
    # Keep task text inert even if a spreadsheet application strips CSV quotes.
    return (
        _date_label(row["date"]),
        "· " + row["task"],
        _STATUS[row["status"]],
        "L_" + row["lever"],
        str(row["version"]),
        "P_" + row["uid"],
    )


def _decode(values):
    need(len(values) == len(_HEADER), "grid_invalid")
    date, task, status, lever, version, uid = values
    if status is None:  # openpyxl reads empty cells as None
        status = ""
    need(all(type(x) is str for x in (date, task, status, lever, uid)), "grid_invalid")
    need(
        date == _date_label(date[:10])
        and task.startswith("· ")
        and lever.startswith("L_")
        and uid.startswith("P_"),
        "grid_invalid",
    )
    if type(version) is str:
        need(re.fullmatch("[1-9][0-9]{0,9}", version), "grid_invalid")
        version = int(version)
    return _validate(
        {
            "uid": uid[2:],
            "version": version,
            "date": date[:10],
            "lever": lever[2:],
            "task": task[2:],
            "status": _DECODE.get(status, status),
        }
    )


def _dependencies():
    try:
        import openpyxl
        from defusedxml import ElementTree
    except ImportError:
        raise ValueError("xlsx_unavailable") from None
    return openpyxl, ElementTree


def _xlsx(data):
    xl, _ = _dependencies()
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.worksheet.datavalidation import DataValidation

    book = xl.Workbook()
    book.properties.creator = "Reset"
    sheet = book.active
    sheet.title = "行动"
    sheet.sheet_view.showGridLines = False
    sheet.freeze_panes = "B2"
    sheet.auto_filter.ref = f"A1:F{len(data)}"
    for col, width in zip("ABCDEF", (23, 48, 16, 23, 11, 42)):
        sheet.column_dimensions[col].width = width
        sheet.column_dimensions[col].hidden = col in "DEF"
    for index, row in enumerate(data, 1):
        sheet.append(row)
        heading = index == 1
        width = sum(2 if east_asian_width(c) in "FW" else 1 for c in row[1])
        sheet.row_dimensions[index].height = (
            32 if heading else max(29, 20 * (width // 40 + 1))
        )
        for cell in sheet[index]:
            entry = cell.column == 3
            fill = (
                "153C43"
                if heading
                else ("D7F3E9" if entry else ("F0F5F6" if index % 2 else "FAFCFC"))
            )
            ink = "FFFFFF" if heading else ("085749" if entry else "18383E")
            cell.fill = PatternFill("solid", fgColor=fill)
            cell.font = Font(size=11, color=ink, bold=heading or entry)
            cell.alignment = Alignment(
                horizontal="left" if cell.column == 2 else "center",
                vertical="center",
                wrap_text=True,
                indent=1 if cell.column == 2 else 0,
            )
            cell.number_format = "@"
    menu = DataValidation(
        type="list",
        formula1=_MENU,
        allow_blank=True,
        showInputMessage=True,
        showErrorMessage=True,
        promptTitle="只填这一格",
        prompt="空白表示还不知道。保底指做到了约好的小版本。",
        errorTitle="状态不在列表",
        error="请从下拉列表选择，或留空。",
    )
    sheet.add_data_validation(menu)
    menu.add(f"C2:C{len(data)}")
    out = io.BytesIO()
    book.save(out)
    return out.getvalue()


def _screen(blob, xml):
    """Accept a small XML-only workbook before openpyxl allocates its objects."""
    with zipfile.ZipFile(io.BytesIO(blob)) as archive:
        parts = archive.infolist()
        names = {part.filename for part in parts}
        need(
            len(names) == len(parts) <= 48
            and sum(p.file_size for p in parts) <= 4 * _MAX_BYTES,
            "grid_limit",
        )
        need(
            len([n for n in names if re.fullmatch(r"xl/worksheets/[^/]+\.xml", n)])
            == 1,
            "xlsx_unsafe",
        )
        for name in names:
            need(
                name.endswith((".xml", ".rels"))
                and not name.startswith("/")
                and ".." not in name
                and "\\" not in name,
                "xlsx_unsafe",
            )
            tree = xml.fromstring(archive.read(name), forbid_dtd=True)
            row_number = 0
            for node in tree.iter():
                tag = node.tag.rsplit("}", 1)[-1]
                need(
                    tag
                    not in (
                        "f",
                        "formula",
                        "formula2",
                        "hyperlink",
                        "externalReference",
                        "oleObject",
                        "comments",
                        "mergeCell",
                    ),
                    "xlsx_unsafe",
                )
                if tag == "Relationship":
                    need(
                        node.get("TargetMode", "Internal") == "Internal", "xlsx_unsafe"
                    )
                if tag == "formula1":
                    need(node.text == _MENU, "xlsx_unsafe")
                if tag == "definedName":
                    need(
                        node.get("name") == "_xlnm._FilterDatabase"
                        and re.fullmatch(
                            r"(?:'行动'|行动)!\$A\$1:\$F\$[1-9][0-9]{0,2}",
                            node.text or "",
                        ),
                        "xlsx_unsafe",
                    )
                if tag == "row":
                    # Streaming readers may silently collapse duplicate cells or
                    # trust the enclosing row when a cell claims a different day.
                    row_number += 1
                    need(row_number <= _LIMIT + 1, "grid_limit")
                    need(node.get("r") == str(row_number), "xlsx_unsafe")
                    columns = []
                    for cell in node:
                        if cell.tag.rsplit("}", 1)[-1] == "c":
                            coord = cell.get("r", "")
                            need(
                                re.fullmatch("[A-F]" + str(row_number), coord),
                                "xlsx_unsafe",
                            )
                            columns.append(coord[0])
                    need("".join(columns) in ("ABCDEF", "ABDEF"), "xlsx_unsafe")


def _read_xlsx(blob):
    xl, xml = _dependencies()
    _screen(blob, xml)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        book = xl.load_workbook(
            io.BytesIO(blob), read_only=True, data_only=False, keep_links=False
        )
        try:
            need(
                book.sheetnames == ["行动"] and len(book.worksheets) == 1, "xlsx_unsafe"
            )
            sheet = book.worksheets[0]
            sheet.reset_dimensions()  # Ignore the file's claimed bounds.
            return list(sheet.iter_rows(values_only=True))
        finally:
            book.close()


def build_grid(rows, fmt):
    need(fmt in ("csv", "xlsx"), "grid_invalid")
    need(type(rows) is list and 1 <= len(rows) <= _LIMIT, "grid_limit")
    data = [_HEADER] + [_encode(row) for row in rows]
    if fmt == "xlsx":
        return _xlsx(data)
    out = io.StringIO(newline="")
    csv.writer(out, quoting=csv.QUOTE_ALL).writerows(data)
    return out.getvalue().encode("utf-8-sig")


def parse_grid(blob, fmt):
    need(fmt in ("csv", "xlsx"), "grid_invalid")
    need(type(blob) is bytes and 0 < len(blob) <= _MAX_BYTES, "grid_limit")
    try:
        if fmt == "xlsx":
            data = iter(_read_xlsx(blob))
        else:
            data = csv.reader(
                io.StringIO(blob.decode("utf-8-sig"), newline=""), strict=True
            )
        need(tuple(next(data)) == _HEADER, "grid_invalid")
        rows = []
        for values in data:
            need(len(rows) < _LIMIT, "grid_limit")
            rows.append(_decode(values))
        need(rows, "grid_invalid")
        return rows
    except Exception as error:
        # Never relay cell values, file names or arbitrary parser diagnostics.
        if isinstance(error, ValueError) and str(error) in (
            "grid_limit",
            "xlsx_unsafe",
            "xlsx_unavailable",
        ):
            raise
        raise ValueError("grid_invalid") from None
