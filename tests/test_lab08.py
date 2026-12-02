import unittest
from datetime import date

from src.lab08.models import make_student, student_age


class StudentAgeTests(unittest.TestCase):
    def test_age_around_birth(self):
        student = make_student("Орлова Анна", "2007-09-20", "БИВТ-26", 4)
        with self.assertRaises(ValueError):
            student_age(student, date(2007, 9, 19))
        self.assertEqual(student_age(student, date(2007, 9, 20)), 0)
        self.assertEqual(student_age(student, date(2026, 9, 19)), 18)
        self.assertEqual(student_age(student, date(2026, 9, 20)), 19)
