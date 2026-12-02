"""CSV → XLSX без внешних библиотек: XLSX — ZIP-архив с XML-файлами."""

from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

from ._common import checked_paths, read_csv


SPREADSHEET_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
RELATIONSHIP_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PACKAGE_NS = "http://schemas.openxmlformats.org/package/2006/relationships"


def _column_name(number: int) -> str:
    """Номер столбца начиная с 1 → A, B, …, Z, AA, …"""
    name = ""
    while number:
        number, remainder = divmod(number - 1, 26)
        name = chr(65 + remainder) + name
    return name


def _xml(element: ET.Element) -> bytes:
    return ET.tostring(element, encoding="utf-8", xml_declaration=True)


def csv_to_xlsx(csv_path: str | Path, xlsx_path: str | Path) -> None:
    """Создать книгу с листом Sheet1 и автошириной колонок (минимум 8).

    Ячейки хранятся как строки: ведущие нули и текст, начинающийся с «=»,
    сохраняются без изменения и не превращаются в формулы.
    """
    source, target = checked_paths(csv_path, xlsx_path, ".csv", ".xlsx")
    table = read_csv(source)
    if len(table) > 1_048_576 or len(table[0]) > 16_384:
        raise ValueError("Таблица превышает допустимое число строк или столбцов XLSX")
    for row in table:
        for value in row:
            if len(value) > 32_767:
                raise ValueError("Ячейка XLSX не может содержать более 32767 символов")
            if re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]", value):
                raise ValueError("CSV содержит управляющий символ, недопустимый в XML")

    worksheet = ET.Element("worksheet", {"xmlns": SPREADSHEET_NS})
    ET.SubElement(worksheet, "dimension", {"ref": f"A1:{_column_name(len(table[0]))}{len(table)}"})
    columns = ET.SubElement(worksheet, "cols")
    for number, values in enumerate(zip(*table), start=1):
        width = max(8, min(255, max(len(value) for value in values) + 2))
        ET.SubElement(columns, "col", {
            "min": str(number), "max": str(number),
            "width": str(width), "customWidth": "1",
        })
    sheet_data = ET.SubElement(worksheet, "sheetData")
    for row_number, values in enumerate(table, start=1):
        row = ET.SubElement(sheet_data, "row", {"r": str(row_number)})
        for column_number, value in enumerate(values, start=1):
            cell = ET.SubElement(row, "c", {
                "r": f"{_column_name(column_number)}{row_number}", "t": "inlineStr",
            })
            inline_string = ET.SubElement(cell, "is")
            ET.SubElement(inline_string, "t", {"xml:space": "preserve"}).text = value

    workbook = ET.Element("workbook", {
        "xmlns": SPREADSHEET_NS, "xmlns:r": RELATIONSHIP_NS,
    })
    sheets = ET.SubElement(workbook, "sheets")
    ET.SubElement(sheets, "sheet", {"name": "Sheet1", "sheetId": "1", "r:id": "rId1"})

    relationships = ET.Element("Relationships", {"xmlns": PACKAGE_NS})
    ET.SubElement(relationships, "Relationship", {
        "Id": "rId1", "Type": f"{RELATIONSHIP_NS}/officeDocument",
        "Target": "xl/workbook.xml",
    })
    workbook_relationships = ET.Element("Relationships", {"xmlns": PACKAGE_NS})
    ET.SubElement(workbook_relationships, "Relationship", {
        "Id": "rId1", "Type": f"{RELATIONSHIP_NS}/worksheet",
        "Target": "worksheets/sheet1.xml",
    })

    content_types = ET.Element("Types", {
        "xmlns": "http://schemas.openxmlformats.org/package/2006/content-types",
    })
    ET.SubElement(content_types, "Default", {
        "Extension": "rels", "ContentType": "application/vnd.openxmlformats-package.relationships+xml",
    })
    ET.SubElement(content_types, "Default", {"Extension": "xml", "ContentType": "application/xml"})
    for part, kind in (("/xl/workbook.xml", "sheet.main"), ("/xl/worksheets/sheet1.xml", "worksheet")):
        ET.SubElement(content_types, "Override", {
            "PartName": part,
            "ContentType": f"application/vnd.openxmlformats-officedocument.spreadsheetml.{kind}+xml",
        })

    target.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(target, "w", ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", _xml(content_types))
        archive.writestr("_rels/.rels", _xml(relationships))
        archive.writestr("xl/workbook.xml", _xml(workbook))
        archive.writestr("xl/_rels/workbook.xml.rels", _xml(workbook_relationships))
        archive.writestr("xl/worksheets/sheet1.xml", _xml(worksheet))
