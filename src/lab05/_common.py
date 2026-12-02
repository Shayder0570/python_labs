"""Общие проверки путей и чтение таблицы CSV."""

import csv
from pathlib import Path


def checked_paths(
    input_path: str | Path,
    output_path: str | Path,
    input_suffix: str,
    output_suffix: str,
) -> tuple[Path, Path]:
    """Проверить наличие входа и расширения, не создавая выходной файл."""
    source, target = Path(input_path), Path(output_path)
    source.stat()  # При отсутствии файла сохраняем FileNotFoundError.
    if not source.is_file():
        raise ValueError(f"Входной путь не является файлом: {source}")
    if source.suffix.lower() != input_suffix:
        raise ValueError(f"Входной файл должен иметь расширение {input_suffix}")
    if target.suffix.lower() != output_suffix:
        raise ValueError(f"Выходной файл должен иметь расширение {output_suffix}")
    if source.resolve() == target.resolve():
        raise ValueError("Входной и выходной файлы должны различаться")
    return source, target


def read_csv(path: Path) -> list[list[str]]:
    """Прочитать UTF-8 CSV с уникальными заголовками и одинаковой длиной строк."""
    try:
        with path.open(encoding="utf-8", newline="") as file:
            rows = list(csv.reader(file, strict=True))
    except csv.Error as error:
        raise ValueError(f"Некорректный CSV: {error}") from error

    if not rows or not rows[0]:
        raise ValueError("Пустой CSV: требуется строка заголовков")
    header = rows[0]
    if any(not name.strip() for name in header):
        raise ValueError("CSV содержит пустое название столбца")
    if len(set(header)) != len(header):
        raise ValueError("Названия столбцов CSV должны быть уникальными")

    table = [header]
    for number, row in enumerate(rows[1:], start=2):
        if not row:  # Пустые строки между записями пропускаем.
            continue
        if len(row) != len(header):
            raise ValueError(
                f"CSV, запись {number}: ожидалось {len(header)} полей, "
                f"получено {len(row)}"
            )
        table.append(row)
    return table
