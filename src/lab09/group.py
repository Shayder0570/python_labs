import csv
from pathlib import Path
from tempfile import TemporaryDirectory

from src.lab08.models import STUDENT_FIELDS, student_from_dict


def ensure_storage(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with path.open("x", encoding="utf-8", newline="") as file:
            csv.writer(file, lineterminator="\n").writerow(STUDENT_FIELDS)
    except FileExistsError:
        pass


def load_students(path) -> list[dict]:
    ensure_storage(path)
    students = []
    with open(path, encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file, strict=True)
        if reader.fieldnames != list(STUDENT_FIELDS):
            raise ValueError("В CSV нужны столбцы fio,birthdate,group,gpa")
        for number, row in enumerate(reader, start=1):
            try:
                row["gpa"] = float(row["gpa"])
            except (TypeError, ValueError):
                raise ValueError(f"Запись {number}: gpa должен быть числом") from None
            try:
                students.append(student_from_dict(row))
            except ValueError as error:
                raise ValueError(f"Запись {number}: {error}") from error
    return students


def save_students(path, students):
    rows = [student_from_dict(student) for student in students]
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    # Сначала пишем рядом в новый файл, чтобы при ошибке старая таблица сохранилась.
    with TemporaryDirectory(dir=path.parent) as temp_dir:
        temp_path = Path(temp_dir) / "students.csv"
        with temp_path.open("w", encoding="utf-8", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=STUDENT_FIELDS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        temp_path.replace(path)


def add_student(path, student):
    record = student_from_dict(student)
    students = load_students(path)
    for existing in students:
        if existing["fio"] == record["fio"]:
            raise ValueError("Студент с таким ФИО уже есть")
    students.append(record)
    save_students(path, students)


def list_students(path, sort_by=None) -> list[dict]:
    if sort_by not in (None, "fio", "gpa"):
        raise ValueError("Сортировать можно по fio или gpa")
    students = load_students(path)
    if sort_by is None:
        return students
    return sorted(students, key=lambda student: student[sort_by])


def find_students(path, substr: str) -> list[dict]:
    query = substr.casefold()
    return [s for s in load_students(path) if query in s["fio"].casefold()]


def remove_student(path, fio: str) -> int:
    students = load_students(path)
    remaining = [s for s in students if s["fio"] != fio]
    count = len(students) - len(remaining)
    if count:
        save_students(path, remaining)
    return count


def update_student(path, fio: str, **fields) -> bool:
    for key in fields:
        if key not in STUDENT_FIELDS:
            raise KeyError(key)
    students = load_students(path)
    for student in students:
        if student["fio"] == fio:
            student.update(fields)
            save_students(path, students)
            return True
    return False


def stats(path) -> dict:
    students = load_students(path)
    grades = [s["gpa"] for s in students]
    groups = {}
    for student in students:
        group = student["group"]
        groups[group] = groups.get(group, 0) + 1
    best = sorted(students, key=lambda student: student["gpa"], reverse=True)[:5]
    return {
        "count": len(students),
        "min_gpa": min(grades, default=None),
        "max_gpa": max(grades, default=None),
        "avg_gpa": sum(grades) / len(grades) if grades else None,
        "groups": groups,
        "top_5_students": [{"fio": s["fio"], "gpa": s["gpa"]} for s in best],
    }
