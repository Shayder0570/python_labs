import argparse
import csv
import sys

from src.lab08.models import format_student, make_student
from .group import add_student, find_students, list_students, remove_student, stats, update_student


def build_parser():
    parser = argparse.ArgumentParser(description="Список студентов в CSV")
    parser.add_argument("--db", default="data/lab09/students.csv", help="путь к файлу CSV")
    commands = parser.add_subparsers(dest="command", required=True)

    add = commands.add_parser("add", help="добавить студента")
    add.add_argument("--fio", required=True)
    add.add_argument("--birthdate", required=True)
    add.add_argument("--group", required=True)
    add.add_argument("--gpa", required=True)

    listing = commands.add_parser("list", help="вывести список студентов")
    listing.add_argument("--sort", choices=["fio", "gpa"])
    find = commands.add_parser("find", help="найти по части ФИО")
    find.add_argument("--q", required=True)
    remove = commands.add_parser("remove", help="удалить по полному ФИО")
    remove.add_argument("--fio", required=True)

    update = commands.add_parser("update", help="изменить запись")
    update.add_argument("--fio", required=True)
    update.add_argument("--birthdate")
    update.add_argument("--group")
    update.add_argument("--gpa")
    report = commands.add_parser("stats", help="показать статистику")
    # Разрешаем писать --db и после названия команды.
    for subparser in (add, listing, find, remove, update, report):
        subparser.add_argument("--db", default=argparse.SUPPRESS, help="путь к файлу CSV")
    return parser


def read_gpa(value):
    try:
        return float(value)
    except ValueError:
        raise ValueError("gpa должен быть числом") from None


def print_stats(path):
    result = stats(path)
    print("Всего студентов:", result["count"])
    if result["count"] == 0:
        return
    print(f"Средний балл: {result['avg_gpa']:.2f}")
    print(f"Минимум: {result['min_gpa']:.2f}, максимум: {result['max_gpa']:.2f}")
    print("По группам:")
    for name, count in result["groups"].items():
        print(f"  {name}: {count}")
    print("Лучшие по баллу:")
    for student in result["top_5_students"]:
        print(f"  {student['fio']} — {student['gpa']:.2f}")


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "add":
            student = make_student(args.fio, args.birthdate, args.group, read_gpa(args.gpa))
            add_student(args.db, student)
            print("Добавлен студент:", student["fio"])
        elif args.command == "list":
            for student in list_students(args.db, args.sort):
                print(format_student(student))
        elif args.command == "find":
            for student in find_students(args.db, args.q):
                print(format_student(student))
        elif args.command == "remove":
            print("Удалено записей:", remove_student(args.db, args.fio))
        elif args.command == "update":
            fields = {}
            for key in ("group", "birthdate"):
                value = getattr(args, key)
                if value is not None:
                    fields[key] = value
            if args.gpa is not None:
                fields["gpa"] = read_gpa(args.gpa)
            if update_student(args.db, args.fio, **fields):
                print("Запись обновлена")
            else:
                print("Студент не найден")
        else:
            print_stats(args.db)
    except (ValueError, KeyError, OSError, csv.Error) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
