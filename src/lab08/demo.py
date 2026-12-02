from pathlib import Path

from .models import format_student, update_student
from .serialize import students_from_csv, students_from_json, students_to_json


if __name__ == "__main__":
    folder = Path("data/lab08")
    students = students_from_json(folder / "students_input.json")
    students_to_json(students, folder / "students_output.json")
    saved = students_from_json(folder / "students_output.json")

    print("Студенты из students_output.json")
    for student in saved:
        print(format_student(student))
    print("После сохранения записи совпадают:", saved == students)

    print("\nПроверка даты 2006-02-30 из students_bad.json")
    try:
        students_from_json(folder / "students_bad.json")
    except ValueError as error:
        print(error)

    print("\nПопытка изменить средний балл на 7")
    try:
        update_student(students[0], gpa=7)
    except ValueError as error:
        print(error)

    print("\nСтуденты из CSV:", len(students_from_csv(folder / "students.csv")))
    updated = update_student(students[0], gpa=4.8)
    print("Балл в исходной записи:", students[0]["gpa"])
    print("Балл в новой записи:", updated["gpa"])
