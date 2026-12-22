"""Use synthetic data only. Simulate edits with csv and, optionally, openpyxl."""

import csv
import io
import re
import sys
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "skills" / "life-reset" / "scripts")
)
from grid import build_grid, parse_grid

try:
    import defusedxml
    import openpyxl

    XLSX = bool(openpyxl and defusedxml)
except ImportError:
    XLSX = False


def entry(**kw):
    return {
        "uid": "0" * 32,
        "version": 1,
        "date": "2028-02-29",
        "lever": "read",
        "task": "读到下一页",
        "status": "",
        **kw,
    }


class GridTests(unittest.TestCase):
    def test_csv_round_trip_and_formula_prefixes(self):
        tasks = ["=1+1", "+1", "-2", "@name", "＝1", "＠name", '读"书",写;练习 🕊️']
        states = ["", "done", "minimum", "partial", "missed", "excused", ""]
        rows = [entry(task=t, status=s) for t, s in zip(tasks, states)]
        blob = build_grid(rows, "csv")
        self.assertTrue(blob.startswith(b"\xef\xbb\xbf"))
        self.assertEqual(parse_grid(blob, "csv"), rows)
        for line in csv.reader(io.StringIO(blob.decode("utf-8-sig"))):
            self.assertEqual(len(line), 6)
            for x in line:
                self.assertFalse(x.startswith(tuple("=+-@＝＋－＠")))

    def test_csv_status_edits(self):
        raw = build_grid([entry(status="minimum")], "csv").decode("utf-8-sig")
        for cell, expected in [("完成", "done"), ("", ""), ("missed", "missed")]:
            self.assertEqual(
                parse_grid(raw.replace("保底", cell).encode(), "csv"),
                [entry(status=expected)],
            )

    def test_reject_damaged_or_unknown_csv(self):
        raw = build_grid([entry(status="done")], "csv").decode("utf-8-sig")
        for a, b in [
            ("完成", "ok"),
            ("完成", "=1+1"),
            ("· ", ""),
            ("周二", "周四"),
            ("2028", "2029"),
            ("状态", "结果"),
            ("1", "+1"),
            ("完成", '","'),
            ("P_", "x_"),
        ]:
            with (
                self.subTest(replaced=a),
                self.assertRaisesRegex(ValueError, "^grid_invalid$"),
            ):
                parse_grid(raw.replace(a, b).encode(), "csv")
        for blob in [
            b"not-utf8-\xff",
            b"",
            b"x" * (2 * 1024 * 1024 + 1),
            raw.splitlines()[0].encode(),
            raw[:-4].encode(),
        ]:
            with self.assertRaises(ValueError):
                parse_grid(blob, "csv")

    def test_reject_extra_and_unsafe_fields(self):
        for bad in [
            entry(notes="private"),
            entry(version=True),
            entry(status="yes"),
            entry(lever="=1"),
            entry(task="a\nb"),
            entry(uid="0" * 31),
        ]:
            with self.assertRaises(ValueError):
                build_grid([bad], "csv")
        with self.assertRaises(ValueError):
            build_grid([entry()] * 280, "csv")

    def test_csv_works_without_optional_packages(self):
        with patch.dict(sys.modules, {"openpyxl": None, "defusedxml": None}):
            self.assertEqual(parse_grid(build_grid([entry()], "csv"), "csv"), [entry()])
            with self.assertRaisesRegex(ValueError, "^xlsx_unavailable$"):
                build_grid([entry()], "xlsx")


@unittest.skipUnless(XLSX, "openpyxl + defusedxml not installed")
class WorkbookTests(unittest.TestCase):
    def setUp(self):
        self.rows = [entry(task="=1+1"), entry(lever="b", status="minimum")]
        self.blob = build_grid(self.rows, "xlsx")

    def test_edit_using_openpyxl(self):
        self.assertEqual(parse_grid(self.blob, "xlsx"), self.rows)
        book = openpyxl.load_workbook(io.BytesIO(self.blob))
        sheet = book.active
        self.assertEqual(sheet.freeze_panes, "B2")
        self.assertEqual(sheet.auto_filter.ref, "A1:F3")
        self.assertIn("C3", sheet.data_validations.dataValidation[0])
        self.assertEqual(sheet["B2"].data_type, "s")
        sheet["C2"] = "完成"
        edited = io.BytesIO()
        book.save(edited)
        self.assertEqual(
            parse_grid(edited.getvalue(), "xlsx"),
            [entry(task="=1+1", status="done"), self.rows[1]],
        )

    def test_reject_formula_hyperlink_hidden_column_and_extra_sheets(self):
        def link(book):
            book.active["B2"].hyperlink = "https://example.com/"

        for change in [
            lambda w: w.active.__setitem__("C2", "=1+1"),
            link,
            lambda w: w.active.__setitem__("G1", "extra"),
            lambda w: w.create_sheet("other"),
        ]:
            book = openpyxl.load_workbook(io.BytesIO(self.blob))
            change(book)
            edited = io.BytesIO()
            book.save(edited)
            with self.assertRaises(ValueError):
                parse_grid(edited.getvalue(), "xlsx")

    def test_renamed_sheet_without_filter_is_refused(self):
        book = openpyxl.load_workbook(io.BytesIO(self.blob))
        book.active.auto_filter.ref = None
        book.active.title = "另一张表"
        output = io.BytesIO()
        book.save(output)
        with self.assertRaises(ValueError):
            parse_grid(output.getvalue(), "xlsx")

    def test_reject_bad_container(self):
        for blob in [b"PK\x03\x04", self.blob[:180], build_grid(self.rows, "csv")]:
            with self.assertRaisesRegex(ValueError, "^grid_invalid$"):
                parse_grid(blob, "xlsx")

    def test_only_static_filter_ranges_allowed(self):
        edited = io.BytesIO()
        with (
            zipfile.ZipFile(io.BytesIO(self.blob)) as src,
            zipfile.ZipFile(edited, "w") as dst,
        ):
            for name in src.namelist():
                content = src.read(name)
                if name == "xl/workbook.xml":
                    content = re.sub(
                        b"(<definedName [^>]+>)[^<]+", rb"\g<1>=1+1", content
                    )
                dst.writestr(name, content)
        with self.assertRaises(ValueError):
            parse_grid(edited.getvalue(), "xlsx")

    def test_reject_duplicate_coordinates_and_row_confusion(self):
        for coord in (b"C3", b"D2"):
            edited = io.BytesIO()
            with (
                zipfile.ZipFile(io.BytesIO(self.blob)) as src,
                zipfile.ZipFile(edited, "w") as dst,
            ):
                for name in src.namelist():
                    content = src.read(name)
                    if name.endswith("sheet1.xml"):
                        content = re.sub(
                            b'<c r="C2"', b'<c r="' + coord + b'"', content
                        )
                    dst.writestr(name, content)
            with self.subTest(coord=coord), self.assertRaises(ValueError):
                parse_grid(edited.getvalue(), "xlsx")
