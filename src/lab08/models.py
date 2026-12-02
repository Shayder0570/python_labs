from datetime import date

STUDENT_FIELDS = ("fio", "birthdate", "group", "gpa")


def validate_student(rec: dict) -> None:
    if not isinstance(rec, dict) or set(rec) != set(STUDENT_FIELDS):
        raise ValueError("У студента должны быть поля fio, birthdate, group и gpa")

    for field in ("fio", "group"):
        if not isinstance(rec[field], str) or not rec[field].strip():
            raise ValueError(f"{field} должно быть непустой строкой")

    try:
        birthday = date.fromisoformat(rec["birthdate"])
    except (ValueError, TypeError):
        value = rec["birthdate"]
        raise ValueError(f"birthdate: {value!r} — ожидается дата YYYY-MM-DD по календарю") from None
    if birthday.isoformat() != rec["birthdate"]:
        raise ValueError("birthdate должна быть в формате YYYY-MM-DD")
    if birthday > date.today():
        raise ValueError("birthdate не может быть в будущем")

    gpa = rec["gpa"]
    if isinstance(gpa, bool) or not isinstance(gpa, (int, float)):
        raise ValueError("gpa должен быть числом")
    if not 0 <= gpa <= 5:
        raise ValueError("gpa должен быть от 0 до 5")


def student_from_dict(d: dict) -> dict:
    validate_student(d)
    return {
        "fio": d["fio"].strip(),
        "birthdate": d["birthdate"],
        "group": d["group"].strip(),
        "gpa": float(d["gpa"]),
    }


def make_student(fio, birthdate, group, gpa) -> dict:
    return student_from_dict(
        {"fio": fio, "birthdate": birthdate, "group": group, "gpa": gpa}
    )


def student_age(rec: dict, today=None) -> int:
    if today is None:
        today = date.today()
    birthday = date.fromisoformat(rec["birthdate"])
    age = today.year - birthday.year
    if (today.month, today.day) < (birthday.month, birthday.day):
        age -= 1
    if age < 0:
        raise ValueError("На указанную дату студент ещё не родился")
    return age


def format_student(rec: dict) -> str:
    parts = rec["fio"].split()
    short_name = parts[0]
    if len(parts) > 1:
        initials = "".join(part[0].upper() + "." for part in parts[1:])
        short_name += " " + initials

    age = student_age(rec)
    word = "лет"
    if not 11 <= age % 100 <= 14:
        if age % 10 == 1:
            word = "год"
        elif 2 <= age % 10 <= 4:
            word = "года"
    return f"{short_name} ({rec['group']}), {age} {word}, GPA {rec['gpa']:.2f}"


def student_to_dict(rec: dict) -> dict:
    validate_student(rec)
    return rec.copy()


def update_student(rec: dict, **fields) -> dict:
    new_student = rec.copy()
    for key, value in fields.items():
        if key not in STUDENT_FIELDS:
            raise KeyError(key)
        new_student[key] = value
    return student_from_dict(new_student)
