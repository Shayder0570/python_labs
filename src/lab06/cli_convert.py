"""Конвертация таблиц. Запуск: python3 -m src.lab06.cli_convert."""

import argparse
import csv
from pathlib import Path

from src.lab05.xlsx_stdlib import csv_to_xlsx
from src.lab05.json_csv import csv_to_json, json_to_csv


def build_parser() -> argparse.ArgumentParser:
    """Создать подкоманды с обязательными входным и выходным путями."""
    parser = argparse.ArgumentParser(description="Конвертеры JSON, CSV и XLSX")
    subparsers = parser.add_subparsers(dest="command", required=True)
    commands = [
        ("json2csv", "преобразовать JSON в CSV", json_to_csv),
        ("csv2json", "преобразовать CSV в JSON", csv_to_json),
        ("csv2xlsx", "преобразовать CSV в XLSX", csv_to_xlsx),
    ]
    for name, description, converter in commands:
        command_parser = subparsers.add_parser(name, help=description)
        command_parser.add_argument("--in", dest="input", required=True, help="входной файл")
        command_parser.add_argument("--out", dest="output", required=True, help="выходной файл")
        command_parser.set_defaults(converter=converter)
    return parser


def main(argv: list[str] | None = None) -> int:
    """Запустить конвертер и вывести понятное сообщение о результате."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        args.converter(args.input, args.output)
    except FileNotFoundError as error:
        parser.error(f"Файл или каталог не найден: {error.filename or args.input}")
    except (OSError, ValueError, csv.Error) as error:
        parser.error(f"Не удалось выполнить конвертацию: {error}")
    print(f"Готово: {args.input} -> {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
