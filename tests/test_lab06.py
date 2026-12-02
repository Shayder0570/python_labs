"""Проверка CLI ЛР6: python3 -m unittest discover -s tests -v."""

import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
SPREADSHEET_NS = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


class Lab06Tests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.tmp = Path(self.directory.name)

    def run_cli(self, module, *args):
        return subprocess.run(
            [sys.executable, "-m", f"src.lab06.{module}", *map(str, args)],
            cwd=ROOT,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )

    def write_file(self, name, content):
        path = self.tmp / name
        path.write_bytes(content.encode("utf-8"))
        return path

    def assert_success(self, result):
        self.assertEqual(result.returncode, 0, result.stderr.decode("utf-8"))
        self.assertEqual(result.stderr, b"")

    def assert_cli_error(self, result):
        self.assertEqual(result.returncode, 2, result.stderr.decode("utf-8"))
        self.assertIn(b"error:", result.stderr)
        self.assertNotIn(b"Traceback", result.stderr)

    def test_help_for_modules_and_all_subcommands(self):
        for module, commands in (
            ("cli_text", (None, "cat", "stats")),
            ("cli_convert", (None, "json2csv", "csv2json", "csv2xlsx")),
        ):
            for command in commands:
                with self.subTest(module=module, command=command):
                    args = ["--help"] if command is None else [command, "--help"]
                    result = self.run_cli(module, *args)
                    self.assert_success(result)
                    self.assertIn(b"usage:", result.stdout)

    def test_missing_and_unknown_arguments(self):
        cases = (
            ("cli_text", ()),
            ("cli_text", ("cat",)),
            ("cli_text", ("unknown",)),
            ("cli_convert", ()),
            ("cli_convert", ("json2csv", "--in", "people.json")),
        )
        for module, args in cases:
            with self.subTest(module=module, args=args):
                self.assert_cli_error(self.run_cli(module, *args))

    def test_invalid_top(self):
        source = self.write_file("text.txt", "Привет, мир!")
        for top in ("0", "-1", "one", "2.5"):
            with self.subTest(top=top):
                result = self.run_cli("cli_text", "stats", "--input", source, "--top", top)
                self.assert_cli_error(result)

    def test_missing_files(self):
        for command in ("cat", "stats"):
            with self.subTest(command=command):
                result = self.run_cli("cli_text", command, "--input", self.tmp / "missing.txt")
                self.assert_cli_error(result)
                self.assertIn("не найден", result.stderr.decode("utf-8"))
        for command, suffix in (("json2csv", "json"), ("csv2json", "csv"), ("csv2xlsx", "csv")):
            with self.subTest(command=command):
                output_suffix = {"json2csv": "csv", "csv2json": "json", "csv2xlsx": "xlsx"}[command]
                result = self.run_cli(
                    "cli_convert", command, "--in", self.tmp / f"missing.{suffix}",
                    "--out", self.tmp / f"out.{output_suffix}",
                )
                self.assert_cli_error(result)
                self.assertIn("не найден", result.stderr.decode("utf-8"))

    def test_cat_preserves_newlines_and_numbers_empty_lines(self):
        text = "Первая\r\n\r\nПоследняя"
        source = self.write_file("text.txt", text)
        result = self.run_cli("cli_text", "cat", "--input", source)
        self.assert_success(result)
        self.assertEqual(result.stdout, text.encode("utf-8"))
        numbered = self.run_cli("cli_text", "cat", "--input", source, "-n")
        self.assert_success(numbered)
        self.assertEqual(numbered.stdout.decode("utf-8"), "1\tПервая\r\n2\t\r\n3\tПоследняя")

    def test_stats_normalization_and_alphabetical_ties(self):
        source = self.write_file(
            "text.txt", "ЁЖИК ежик! Бета альфа бета АЛЬФА\nпо-настоящему 2025 😀"
        )
        result = self.run_cli("cli_text", "stats", "--input", source)
        self.assert_success(result)
        self.assertEqual(
            result.stdout.decode("utf-8"),
            "Всего слов: 8\nУникальных слов: 5\nТоп-5:\n"
            "альфа:2\nбета:2\nежик:2\n2025:1\nпо-настоящему:1\n",
        )
        limited = self.run_cli("cli_text", "stats", "--input", source, "--top", "2")
        self.assert_success(limited)
        self.assertEqual(
            limited.stdout.decode("utf-8"),
            "Всего слов: 8\nУникальных слов: 5\nТоп-2:\nальфа:2\nбета:2\n",
        )

    def test_empty_text(self):
        source = self.write_file("empty.txt", "")
        result = self.run_cli("cli_text", "cat", "--input", source, "-n")
        self.assert_success(result)
        self.assertEqual(result.stdout, b"")
        result = self.run_cli("cli_text", "stats", "--input", source)
        self.assert_success(result)
        self.assertEqual(result.stdout.decode("utf-8"), "Всего слов: 0\nУникальных слов: 0\nТоп-5:\n")

    def test_invalid_text_encoding(self):
        source = self.tmp / "invalid.txt"
        source.write_bytes(b"\xff\xfe")
        for command in ("cat", "stats"):
            with self.subTest(command=command):
                self.assert_cli_error(self.run_cli("cli_text", command, "--input", source))

    def test_json_csv_roundtrip_and_union_of_columns(self):
        records = [
            {"name": "Алиса, А.", "age": 22},
            {"name": "Борис\nБ.", "city": "Москва"},
        ]
        source = self.write_file("people.json", json.dumps(records, ensure_ascii=False))
        csv_path = self.tmp / "nested" / "people.csv"
        result = self.run_cli("cli_convert", "json2csv", "--in", source, "--out", csv_path)
        self.assert_success(result)
        with csv_path.open(encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            converted = list(reader)
            self.assertEqual(reader.fieldnames, ["name", "age", "city"])
        expected = [
            {"name": "Алиса, А.", "age": "22", "city": ""},
            {"name": "Борис\nБ.", "age": "", "city": "Москва"},
        ]
        self.assertEqual(converted, expected)
        json_path = self.tmp / "restored.json"
        result = self.run_cli("cli_convert", "csv2json", "--in", csv_path, "--out", json_path)
        self.assert_success(result)
        self.assertEqual(json.loads(json_path.read_text(encoding="utf-8")), expected)
        self.assertIn("Алиса", json_path.read_text(encoding="utf-8"))

    def test_invalid_json_is_reported_before_output_is_written(self):
        for content in ("", "[]", "{}", "[1, 2]", "{broken"):
            with self.subTest(content=content):
                source = self.write_file("invalid.json", content)
                output = self.write_file("preserved.csv", "existing data\n")
                result = self.run_cli("cli_convert", "json2csv", "--in", source, "--out", output)
                self.assert_cli_error(result)
                self.assertEqual(output.read_text(encoding="utf-8"), "existing data\n")

    def test_invalid_csv_is_reported(self):
        for command, suffix in (("csv2json", "json"), ("csv2xlsx", "xlsx")):
            for content in ("", "name,name\nAlice,Bob\n", "name,age\nAlice,22,extra\n"):
                with self.subTest(command=command, content=content):
                    source = self.write_file("invalid.csv", content)
                    result = self.run_cli(
                        "cli_convert", command, "--in", source, "--out", self.tmp / f"out.{suffix}"
                    )
                    self.assert_cli_error(result)

    def test_converter_functions_raise_file_not_found(self):
        from src.lab05.xlsx_stdlib import csv_to_xlsx
        from src.lab05.json_csv import csv_to_json, json_to_csv

        for converter, input_suffix, output_suffix in (
            (json_to_csv, "json", "csv"),
            (csv_to_json, "csv", "json"),
            (csv_to_xlsx, "csv", "xlsx"),
        ):
            with self.subTest(converter=converter.__name__):
                with self.assertRaises(FileNotFoundError):
                    converter(str(self.tmp / f"absent.{input_suffix}"), str(self.tmp / f"out.{output_suffix}"))

    def test_xlsx_contents_and_literal_strings(self):
        rows = [["name", "note"], ["Алиса", "  <текст> & пробелы  "], ["Борис", "=1+1"]]
        csv_text = io.StringIO(newline="")
        csv.writer(csv_text).writerows(rows)
        source = self.write_file("people.csv", csv_text.getvalue())
        output = self.tmp / "nested" / "people.xlsx"
        result = self.run_cli("cli_convert", "csv2xlsx", "--in", source, "--out", output)
        self.assert_success(result)
        with ZipFile(output) as archive:
            self.assertIsNone(archive.testzip())
            for name in ("[Content_Types].xml", "_rels/.rels", "xl/_rels/workbook.xml.rels"):
                ET.fromstring(archive.read(name))
            workbook = ET.fromstring(archive.read("xl/workbook.xml"))
            sheet = workbook.find("s:sheets/s:sheet", SPREADSHEET_NS)
            self.assertIsNotNone(sheet)
            self.assertEqual(sheet.get("name"), "Sheet1")
            worksheet = ET.fromstring(archive.read("xl/worksheets/sheet1.xml"))
        actual_rows = []
        for row in worksheet.findall("s:sheetData/s:row", SPREADSHEET_NS):
            actual_rows.append([
                "".join(cell.itertext()) for cell in row.findall("s:c", SPREADSHEET_NS)
            ])
            for cell in row.findall("s:c", SPREADSHEET_NS):
                self.assertEqual(cell.get("t"), "inlineStr")
                self.assertIsNone(cell.find("s:f", SPREADSHEET_NS))
        self.assertEqual(actual_rows, rows)
        columns = worksheet.findall("s:cols/s:col", SPREADSHEET_NS)
        self.assertEqual(len(columns), 2)
        for column in columns:
            self.assertGreaterEqual(float(column.get("width")), 8)


if __name__ == "__main__":
    unittest.main()
