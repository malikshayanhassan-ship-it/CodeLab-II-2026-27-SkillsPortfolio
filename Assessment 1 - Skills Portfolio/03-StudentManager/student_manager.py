"""
Exercise 3 - Student Manager (including the extension problem)

A Tkinter app for viewing and managing the marks stored in studentMarks.txt.
The first line of the file is the number of students; each following line is
    code,name,coursework1,coursework2,coursework3,exam
Coursework marks are out of 20 each and the exam is out of 100 (160 in total).

Menu: view all, view one, highest, lowest, sort, add, delete, update.
Add, delete and update are saved straight back to studentMarks.txt.

Extra features beyond the brief:
- a dashboard with summary cards and a grade distribution bar chart
- records are shown in a striped table; clicking a column heading sorts by it
- a live search box that filters by name or student number as you type
- a styled interface with a sidebar menu and an Exit button

Acknowledgement: developed with assistance from Claude (Anthropic AI assistant).
Prompts: "Build Exercise 3 (Student Manager, including the extension problem)
from the CodeLab II Skills Portfolio brief as a Python Tkinter application,
with unit tests.", "Show the records in a sortable table with a live search
box and a grade summary." and "Give it a coloured, modern dashboard
interface with an exit button and a grade chart."
"""

import tkinter as tk
import tkinter.font as tkfont
from dataclasses import dataclass
from pathlib import Path
from tkinter import messagebox, ttk
from tkinter.scrolledtext import ScrolledText

DATA_FILE = Path(__file__).resolve().parent / "studentMarks.txt"

COURSEWORK_COUNT = 3
COURSEWORK_MAX = 20
EXAM_MAX = 100
TOTAL_MAX = COURSEWORK_COUNT * COURSEWORK_MAX + EXAM_MAX  # 160
CODE_MIN, CODE_MAX = 1000, 9999

# Checked from highest to lowest; anything below 40% is an F.
GRADE_BOUNDARIES = [(70, "A"), (60, "B"), (50, "C"), (40, "D")]
ALL_GRADES = ["A", "B", "C", "D", "F"]

# Sort option name -> function that gives the value to sort on.
SORT_KEYS = {
    "Overall mark": lambda student: student.overall_total,
    "Name": lambda student: student.name.lower(),
    "Student number": lambda student: student.code,
    "Coursework": lambda student: student.coursework_total,
    "Exam": lambda student: student.exam,
}

# Colour scheme
FONT = "Segoe UI"
BG = "#F1F5F9"
CARD = "#FFFFFF"
BORDER = "#E2E8F0"
HEADER = "#0F766E"
SIDEBAR, SIDEBAR_HOVER = "#1E293B", "#334155"
TEXT = "#1E293B"
MUTED = "#64748B"
PRIMARY, PRIMARY_DARK = "#0D9488", "#0F766E"
DANGER, DANGER_DARK = "#DC2626", "#B91C1C"
GRADE_COLOURS = {"A": "#16A34A", "B": "#0D9488", "C": "#2563EB", "D": "#D97706", "F": "#DC2626"}


# ---------------------------------------------------------------------------
# Data model and logic (no GUI code, so it can be unit tested)
# ---------------------------------------------------------------------------

def calculate_grade(percentage):
    for boundary, grade in GRADE_BOUNDARIES:
        if percentage >= boundary:
            return grade
    return "F"


@dataclass
class Student:
    code: int
    name: str
    coursework: list
    exam: int

    # Totals are properties rather than stored values, so they can never get
    # out of step with the marks after an update.
    @property
    def coursework_total(self):
        return sum(self.coursework)

    @property
    def overall_total(self):
        return self.coursework_total + self.exam

    @property
    def percentage(self):
        return self.overall_total / TOTAL_MAX * 100

    @property
    def grade(self):
        return calculate_grade(self.percentage)

    def to_file_line(self):
        marks = ",".join(str(mark) for mark in self.coursework + [self.exam])
        return f"{self.code},{self.name},{marks}"


def validate_student(code, name, coursework, exam):
    """Raise ValueError with a readable message if any value is invalid."""
    if not CODE_MIN <= code <= CODE_MAX:
        raise ValueError(f"Student number must be between {CODE_MIN} and {CODE_MAX}.")
    if not name.strip():
        raise ValueError("Student name cannot be empty.")
    if "," in name:
        raise ValueError("Student name cannot contain a comma.")
    if len(coursework) != COURSEWORK_COUNT:
        raise ValueError(f"There must be {COURSEWORK_COUNT} coursework marks.")
    for mark in coursework:
        if not 0 <= mark <= COURSEWORK_MAX:
            raise ValueError(f"Coursework marks must be between 0 and {COURSEWORK_MAX}.")
    if not 0 <= exam <= EXAM_MAX:
        raise ValueError(f"Exam mark must be between 0 and {EXAM_MAX}.")


def parse_student_line(line):
    """Turn one line of the data file into a Student."""
    parts = [part.strip() for part in line.split(",")]
    if len(parts) != 2 + COURSEWORK_COUNT + 1:
        raise ValueError(f"Expected 6 values but found {len(parts)}.")

    code_text, name, *mark_texts = parts
    try:
        code = int(code_text)
        marks = [int(mark) for mark in mark_texts]
    except ValueError:
        raise ValueError("Student number and marks must be whole numbers.") from None

    coursework, exam = marks[:COURSEWORK_COUNT], marks[COURSEWORK_COUNT]
    validate_student(code, name, coursework, exam)
    return Student(code, name, coursework, exam)


def load_students(file_path):
    """Read all students from the file. Errors mention the line number."""
    with open(file_path, encoding="utf-8") as data_file:
        lines = data_file.read().splitlines()

    students = []
    seen_codes = set()
    # Line 1 is the student count. The real data lines are trusted over that
    # number, and the count is rewritten correctly whenever the file is saved.
    for line_number, line in enumerate(lines[1:], start=2):
        if not line.strip():
            continue
        try:
            student = parse_student_line(line)
        except ValueError as error:
            raise ValueError(f"Line {line_number}: {error}") from None
        if student.code in seen_codes:
            raise ValueError(f"Line {line_number}: duplicate student number {student.code}.")
        seen_codes.add(student.code)
        students.append(student)
    return students


def save_students(file_path, students):
    with open(file_path, "w", encoding="utf-8") as data_file:
        data_file.write(f"{len(students)}\n")
        for student in students:
            data_file.write(student.to_file_line() + "\n")


def format_student(student):
    return (
        f"Name:              {student.name}\n"
        f"Student number:    {student.code}\n"
        f"Coursework total:  {student.coursework_total} / {COURSEWORK_COUNT * COURSEWORK_MAX}\n"
        f"Exam mark:         {student.exam} / {EXAM_MAX}\n"
        f"Overall:           {student.percentage:.2f}%\n"
        f"Grade:             {student.grade}"
    )


def class_summary(students):
    """Return (number of students, average percentage)."""
    if not students:
        return 0, 0.0
    average = sum(student.percentage for student in students) / len(students)
    return len(students), average


def grade_distribution(students):
    """Count how many students got each grade, e.g. {'A': 4, 'B': 1, ...}."""
    counts = {grade: 0 for grade in ALL_GRADES}
    for student in students:
        counts[student.grade] += 1
    return counts


def find_highest(students):
    return max(students, key=lambda student: student.overall_total, default=None)


def find_lowest(students):
    return min(students, key=lambda student: student.overall_total, default=None)


def find_student(students, query):
    """Find one student by exact number or by full name (not case sensitive)."""
    query = query.strip()
    for student in students:
        if query.isdigit() and student.code == int(query):
            return student
        if student.name.lower() == query.lower():
            return student
    return None


def search_students(students, query):
    """Return students whose name contains the query or whose number starts with it."""
    query = query.strip().lower()
    if not query:
        return list(students)
    return [student for student in students
            if query in student.name.lower() or str(student.code).startswith(query)]


def sort_students(students, sort_by="Overall mark", descending=False):
    """Return a new sorted list; the original order is left unchanged."""
    return sorted(students, key=SORT_KEYS[sort_by], reverse=descending)
