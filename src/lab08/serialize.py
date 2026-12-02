import csv
import json

from .models import STUDENT_FIELDS, student_from_dict, student_to_dict


def students_to_json(students, path):
    records = [student_to_dict(student) for student in students]
    with open(path, "w", encoding="utf-8") as file:
        json.dump(records, file, ensure_ascii=False, indent=2)
        file.write("\n")


def students_from_json(path) -> list[dict]:
    with open(path, encoding="utf-8") as file:
        records = json.load(file)
    if not isinstance(records, list):
        raise ValueError("В JSON должен быть список студентов")

    students = []
    for number, record in enumerate(records, start=1):
        try:
            students.append(student_from_dict(record))
        except ValueError as error:
            raise ValueError(f"Запись {number}: {error}") from error
    return students


def students_from_csv(path) -> list[dict]:
    students = []
    with open(path, encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != list(STUDENT_FIELDS):
            raise ValueError("В CSV нужны столбцы fio,birthdate,group,gpa")
        for number, row in enumerate(reader, start=1):
            try:
                row["gpa"] = float(row["gpa"])
            except (TypeError, ValueError):
                raise ValueError(f"Запись {number}: gpa должен быть числом") from None
            students.append(student_from_dict(row))
    return students
