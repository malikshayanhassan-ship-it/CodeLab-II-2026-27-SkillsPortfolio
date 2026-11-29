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
    """Convert a percentage into a grade letter (A, B, C, D or F)."""
    for boundary, grade in GRADE_BOUNDARIES:
        if percentage >= boundary:
            return grade
    return "F"


@dataclass
class Student:
    """One student's record: number, name, three coursework marks and exam mark."""
    code: int
    name: str
    coursework: list
    exam: int

    # Totals are properties rather than stored values, so they can never get
    # out of step with the marks after an update.
    @property
    def coursework_total(self):
        """Sum of the three coursework marks (out of 60)."""
        return sum(self.coursework)

    @property
    def overall_total(self):
        """Coursework total plus exam mark (out of 160)."""
        return self.coursework_total + self.exam

    @property
    def percentage(self):
        """Overall total as a percentage of the 160 marks available."""
        return self.overall_total / TOTAL_MAX * 100

    @property
    def grade(self):
        """Grade letter worked out from the percentage."""
        return calculate_grade(self.percentage)

    def to_file_line(self):
        """Return the record in the comma-separated format of studentMarks.txt."""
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
    """Write the student count and every record back to the data file."""
    with open(file_path, "w", encoding="utf-8") as data_file:
        data_file.write(f"{len(students)}\n")
        for student in students:
            data_file.write(student.to_file_line() + "\n")


def format_student(student):
    """Return one student's results as lines of text for the details panel."""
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
    """Return the student with the highest overall total, or None if empty."""
    return max(students, key=lambda student: student.overall_total, default=None)


def find_lowest(students):
    """Return the student with the lowest overall total, or None if empty."""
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


# ---------------------------------------------------------------------------
# GUI
# ---------------------------------------------------------------------------

def apply_theme(root):
    """Fonts and colours for the ttk widgets ('clam' allows recolouring)."""
    root.configure(bg=BG)
    default_font = tkfont.nametofont("TkDefaultFont")
    default_font.configure(family=FONT, size=10)

    style = ttk.Style(root)
    style.theme_use("clam")
    button_colours = {
        "Primary": (PRIMARY, PRIMARY_DARK, "white"),
        "Danger": (DANGER, DANGER_DARK, "white"),
        "Light": ("#E2E8F0", "#CBD5E1", TEXT),
        "Nav": (SIDEBAR, SIDEBAR_HOVER, "#E2E8F0"),
    }
    for name, (colour, hover, text) in button_colours.items():
        style.configure(f"{name}.TButton", background=colour, foreground=text,
                        borderwidth=0, focuscolor=colour, padding=(14, 7),
                        font=(FONT, 10, "bold"))
        style.map(f"{name}.TButton", background=[("pressed", hover), ("active", hover)])
    style.configure("Nav.TButton", anchor="w", padding=(14, 9), font=(FONT, 10))

    # Row height comes from the font, so rows never overlap at high display scaling.
    style.configure("Treeview", background=CARD, fieldbackground=CARD, foreground=TEXT,
                    rowheight=default_font.metrics("linespace") + 12, borderwidth=0)
    style.map("Treeview", background=[("selected", PRIMARY)],
              foreground=[("selected", "white")])
    style.configure("Treeview.Heading", background="#E2E8F0", foreground=TEXT,
                    font=(FONT, 10, "bold"), relief="flat", padding=(6, 7))
    style.map("Treeview.Heading", background=[("active", "#CBD5E1")])
    style.configure("TCombobox", padding=4)


def styled_entry(parent, **options):
    """Create a flat text box that matches the app's colour scheme."""
    return tk.Entry(parent, relief="flat", bg="#F8FAFC", font=(FONT, 10),
                    highlightthickness=1, highlightbackground="#CBD5E1",
                    highlightcolor=PRIMARY, **options)


class StudentForm(tk.Toplevel):
    """Pop-up form used to add a new student or update an existing one."""

    FIELDS = ["Student number", "Name", "Coursework 1", "Coursework 2",
              "Coursework 3", "Exam"]

    def __init__(self, parent, title, on_save, existing_codes, student=None):
        """Build the form, filling it in when an existing student is updated."""
        super().__init__(parent)
        self.title(title)
        self.resizable(False, False)
        self.configure(bg=CARD)
        self.on_save = on_save
        self.existing_codes = existing_codes
        self.editing = student is not None

        banner = tk.Frame(self, bg=HEADER, padx=20, pady=10)
        banner.pack(fill="x")
        tk.Label(banner, text=title, font=(FONT, 13, "bold"), fg="white",
                 bg=HEADER).pack(anchor="w")

        body = tk.Frame(self, bg=CARD, padx=20, pady=15)
        body.pack()
        limits = ["1000-9999", "", "0-20", "0-20", "0-20", "0-100"]

        self.entries = {}
        for row, (field, limit) in enumerate(zip(self.FIELDS, limits)):
            tk.Label(body, text=field, bg=CARD, fg=TEXT, font=(FONT, 10)).grid(
                row=row, column=0, sticky="w", pady=5)
            entry = styled_entry(body, width=26)
            entry.grid(row=row, column=1, padx=10, pady=5, ipady=3)
            tk.Label(body, text=limit, bg=CARD, fg=MUTED, font=(FONT, 9)).grid(
                row=row, column=2, sticky="w")
            self.entries[field] = entry

        if student:
            values = [student.code, student.name, *student.coursework, student.exam]
            for field, value in zip(self.FIELDS, values):
                self.entries[field].insert(0, str(value))
            # The student number identifies the record, so it is not editable.
            self.entries["Student number"].config(state="readonly")

        buttons = tk.Frame(body, bg=CARD)
        buttons.grid(row=len(self.FIELDS), column=0, columnspan=3, pady=(14, 0))
        ttk.Button(buttons, text="Save", style="Primary.TButton", width=12,
                   command=self.save).pack(side="left", padx=4)
        ttk.Button(buttons, text="Cancel", style="Light.TButton", width=12,
                   command=self.destroy).pack(side="left", padx=4)
        self.bind("<Return>", lambda event: self.save())
        self.bind("<Escape>", lambda event: self.destroy())

        # Make the form modal: the main window waits until it is closed.
        self.transient(parent)
        self.grab_set()
        self.entries["Name" if self.editing else "Student number"].focus_set()

    def save(self):
        """Validate the form and pass the new or updated student back to the app."""
        try:
            code = int(self.entries["Student number"].get())
            coursework = [int(self.entries[f"Coursework {n}"].get()) for n in (1, 2, 3)]
            exam = int(self.entries["Exam"].get())
        except ValueError:
            messagebox.showerror("Invalid input",
                                 "Student number and marks must be whole numbers.", parent=self)
            return

        name = self.entries["Name"].get().strip()
        try:
            validate_student(code, name, coursework, exam)
        except ValueError as error:
            messagebox.showerror("Invalid input", str(error), parent=self)
            return

        if not self.editing and code in self.existing_codes:
            messagebox.showerror("Invalid input",
                                 f"Student number {code} already exists.", parent=self)
            return

        self.on_save(Student(code, name, coursework, exam))
        self.destroy()


class StudentManagerApp:
    # Table columns: (id, heading, widest expected text, sort option used when clicked)
    """The main window: the menu options and everything they display."""
    COLUMNS = [
        ("code", "Number", "9999", "Student number"),
        ("name", "Name", "Gareth Southgate-Smith", "Name"),
        ("coursework", "Coursework /60", "60", "Coursework"),
        ("exam", "Exam /100", "100", "Exam"),
        ("percentage", "Overall %", "100.00", "Overall mark"),
        ("grade", "Grade", "A", "Overall mark"),
    ]

    def __init__(self, root, students, data_file):
        """Build the whole window and show the loaded students."""
        self.root = root
        self.students = students
        self.data_file = data_file
        # Current table order; None keeps the order from the file.
        self.sort_by = None
        self.sort_column = None
        self.descending = False

        self.root.title("Student Manager")
        apply_theme(root)
        self.font = tkfont.nametofont("TkDefaultFont")
        # Canvas sizes are in pixels, so scale them to match display scaling.
        self.scale = root.winfo_fpixels("1i") / 96

        self.build_header()
        body = tk.Frame(root, bg=BG)
        body.pack(fill="both", expand=True)
        self.build_sidebar(body)

        main = tk.Frame(body, bg=BG, padx=16, pady=14)
        main.pack(side="left", fill="both", expand=True)
        main.columnconfigure(0, weight=1)
        main.rowconfigure(2, weight=1)
        self.build_stat_cards(main)
        self.build_toolbar(main)
        self.build_table(main)
        self.build_side_panel(main)

        self.refresh_table()
        # The window starts at the size its widgets need, and cannot be
        # shrunk below that.
        self.root.update_idletasks()
        self.root.minsize(self.root.winfo_reqwidth(), self.root.winfo_reqheight())
        self.show_output("Welcome",
                         f"Loaded {len(self.students)} students\nfrom {self.data_file.name}.\n\n"
                         "Choose an option from the menu.\n\n"
                         "Select a student in the table\n(double-click to view) for\n"
                         "options 2, 7 and 8.")

    # --- layout -----------------------------------------------------------

    def build_header(self):
        """Build the header bar with the title and an Exit button."""
        header = tk.Frame(self.root, bg=HEADER, padx=20, pady=12)
        header.pack(fill="x")
        tk.Label(header, text="Student Manager", font=(FONT, 18, "bold"), fg="white",
                 bg=HEADER).pack(side="left")
        tk.Label(header, text="Coursework & exam results", font=(FONT, 10), fg="#99F6E4",
                 bg=HEADER).pack(side="left", padx=12, pady=(6, 0))
        ttk.Button(header, text="Exit", style="Danger.TButton",
                   command=self.root.destroy).pack(side="right")

    def build_sidebar(self, parent):
        """Build the sidebar with the eight menu options from the brief."""
        sidebar = tk.Frame(parent, bg=SIDEBAR, padx=10, pady=16)
        sidebar.pack(side="left", fill="y")

        sections = [
            ("MENU", [
                ("1.  View all student records", self.view_all),
                ("2.  View individual record", self.view_individual),
                ("3.  Highest total score", self.show_highest),
                ("4.  Lowest total score", self.show_lowest),
            ]),
            ("EXTENSION", [
                ("5.  Sort student records", self.sort_records),
                ("6.  Add a student record", self.add_student),
                ("7.  Delete a student record", self.delete_student),
                ("8.  Update a student record", self.update_student),
            ]),
        ]
        for title, options in sections:
            tk.Label(sidebar, text=title, font=(FONT, 9, "bold"), fg="#64748B",
                     bg=SIDEBAR).pack(anchor="w", padx=8, pady=(8, 4))
            for text, command in options:
                ttk.Button(sidebar, text=text, style="Nav.TButton", width=28,
                           command=command).pack(fill="x", pady=1)

        tk.Label(sidebar, text=f"Data file\n{self.data_file.name}", justify="left",
                 font=(FONT, 9), fg="#64748B", bg=SIDEBAR).pack(side="bottom", anchor="w", padx=8)

    def build_stat_cards(self, parent):
        """Build the four summary cards along the top."""
        row = tk.Frame(parent, bg=BG)
        row.grid(row=0, column=0, columnspan=2, sticky="ew")
        cards = [("Students", "#4F46E5"), ("Class average", "#7C3AED"),
                 ("Highest", GRADE_COLOURS["A"]), ("Lowest", GRADE_COLOURS["F"])]
        self.stat_labels = []
        for column, (title, colour) in enumerate(cards):
            row.columnconfigure(column, weight=1, uniform="stats")
            card = tk.Frame(row, bg=CARD, highlightbackground=BORDER, highlightcolor=BORDER, highlightthickness=1)
            card.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 12, 0))
            tk.Frame(card, bg=colour, height=4).pack(fill="x")
            inner = tk.Frame(card, bg=CARD, padx=14, pady=8)
            inner.pack(fill="both", expand=True)
            tk.Label(inner, text=title.upper(), font=(FONT, 8, "bold"), fg=MUTED,
                     bg=CARD).pack(anchor="w")
            value = tk.Label(inner, text="-", font=(FONT, 20, "bold"), fg=colour, bg=CARD)
            value.pack(anchor="w")
            detail = tk.Label(inner, text="", font=(FONT, 9), fg=MUTED, bg=CARD)
            detail.pack(anchor="w")
            self.stat_labels.append((value, detail))

    def build_toolbar(self, parent):
        """Build the search box and the sort controls."""
        bar = tk.Frame(parent, bg=CARD, padx=12, pady=9, highlightbackground=BORDER, highlightcolor=BORDER,
                       highlightthickness=1)
        bar.grid(row=1, column=0, columnspan=2, sticky="ew", pady=12)

        tk.Label(bar, text="Search", font=(FONT, 10, "bold"), fg=TEXT, bg=CARD).pack(side="left")
        self.search_text = tk.StringVar()
        # Re-filter the table every time the search text changes.
        self.search_text.trace_add("write", lambda *args: self.refresh_table())
        styled_entry(bar, textvariable=self.search_text, width=24).pack(
            side="left", padx=8, ipady=4)
        ttk.Button(bar, text="Clear", style="Light.TButton",
                   command=lambda: self.search_text.set("")).pack(side="left")

        ttk.Button(bar, text="Sort", style="Primary.TButton",
                   command=self.sort_records).pack(side="right")
        self.order_choice = ttk.Combobox(bar, state="readonly", width=11,
                                         values=["Ascending", "Descending"])
        self.order_choice.current(0)
        self.order_choice.pack(side="right", padx=8)
        self.sort_choice = ttk.Combobox(bar, state="readonly", width=15, values=list(SORT_KEYS))
        self.sort_choice.current(0)
        self.sort_choice.pack(side="right")
        tk.Label(bar, text="Sort by", font=(FONT, 10, "bold"), fg=TEXT,
                 bg=CARD).pack(side="right", padx=(0, 8))

    def build_table(self, parent):
        """Build the student table with clickable headings for sorting."""
        frame = tk.Frame(parent, bg=CARD, highlightbackground=BORDER, highlightcolor=BORDER, highlightthickness=1)
        frame.grid(row=2, column=0, sticky="nsew")

        self.table = ttk.Treeview(frame, show="headings", selectmode="browse", height=10,
                                  columns=[column[0] for column in self.COLUMNS])
        for column_id, heading, widest_text, _ in self.COLUMNS:
            anchor = "w" if column_id == "name" else "center"
            # Measured from the font (with room for a sort arrow) rather than
            # fixed in pixels, so headings are never clipped.
            width = max(self.font.measure(heading + " ▼"), self.font.measure(widest_text)) + 28
            self.table.heading(column_id, text=heading, anchor=anchor,
                               command=lambda column=column_id: self.sort_by_heading(column))
            self.table.column(column_id, width=width, minwidth=width, anchor=anchor)
        self.table.tag_configure("odd", background="#F8FAFC")
        self.table.tag_configure("fail", background="#FEE2E2", foreground="#991B1B")

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.table.bind("<Double-1>", lambda event: self.view_individual())
        self.table.bind("<Return>", lambda event: self.view_individual())

    def build_side_panel(self, parent):
        """Build the details panel and the grade chart beside the table."""
        panel = tk.Frame(parent, bg=BG)
        panel.grid(row=2, column=1, sticky="ns", padx=(12, 0))

        details = tk.Frame(panel, bg=CARD, padx=14, pady=10, highlightbackground=BORDER, highlightcolor=BORDER,
                           highlightthickness=1)
        details.pack(fill="both", expand=True)
        tk.Label(details, text="Details", font=(FONT, 11, "bold"), fg=TEXT,
                 bg=CARD).pack(anchor="w")
        self.output = ScrolledText(details, font=("Consolas", 10), width=36, height=10,
                                   wrap="word", relief="flat", bg=CARD, fg=TEXT,
                                   state="disabled")
        self.output.pack(fill="both", expand=True, pady=(4, 0))

        chart_card = tk.Frame(panel, bg=CARD, padx=14, pady=10, highlightbackground=BORDER, highlightcolor=BORDER,
                              highlightthickness=1)
        chart_card.pack(fill="x", pady=(12, 0))
        tk.Label(chart_card, text="Grade distribution", font=(FONT, 11, "bold"), fg=TEXT,
                 bg=CARD).pack(anchor="w")
        self.chart = tk.Canvas(chart_card, width=int(260 * self.scale),
                               height=int(132 * self.scale), bg=CARD, highlightthickness=0)
        self.chart.pack(pady=(6, 0))

    # --- display helpers --------------------------------------------------

    def refresh_table(self):
        """Redraw the table using the current search text and sort order."""
        shown = search_students(self.students, self.search_text.get())
        if self.sort_by:
            shown = sort_students(shown, self.sort_by, self.descending)

        self.table.delete(*self.table.get_children())
        for index, student in enumerate(shown):
            # Failing rows are highlighted; the rest alternate for readability.
            tag = "fail" if student.grade == "F" else ("odd" if index % 2 else "")
            self.table.insert("", tk.END, iid=str(student.code), tags=(tag,) if tag else (),
                              values=(student.code, student.name,
                                      student.coursework_total, student.exam,
                                      f"{student.percentage:.2f}", student.grade))

        for column_id, heading, _, _ in self.COLUMNS:
            arrow = ""
            if column_id == self.sort_column:
                arrow = " ▼" if self.descending else " ▲"
            self.table.heading(column_id, text=heading + arrow)
        self.update_dashboard(len(shown))

    def update_dashboard(self, shown_count):
        """Refresh the summary cards and the grade chart."""
        count, average = class_summary(self.students)
        highest, lowest = find_highest(self.students), find_lowest(self.students)
        values = [
            (str(count), f"{shown_count} shown in the table"),
            (f"{average:.1f}%" if count else "-",
             f"Grade {calculate_grade(average)}" if count else ""),
            (f"{highest.percentage:.1f}%", highest.name) if highest else ("-", ""),
            (f"{lowest.percentage:.1f}%", lowest.name) if lowest else ("-", ""),
        ]
        for (value_label, detail_label), (value, detail) in zip(self.stat_labels, values):
            value_label.config(text=value)
            detail_label.config(text=detail)
        self.draw_grade_chart()

    def draw_grade_chart(self):
        """Draw one horizontal bar per grade, scaled to the most common grade."""
        canvas, s = self.chart, self.scale
        canvas.delete("all")
        counts = grade_distribution(self.students)
        most = max(counts.values()) or 1
        left, bar_height, gap = 26 * s, 18 * s, 7 * s
        bar_space = int(canvas.cget("width")) - left - 34 * s

        for row, (grade, count) in enumerate(counts.items()):
            top = 4 * s + row * (bar_height + gap)
            middle = top + bar_height / 2
            colour = GRADE_COLOURS[grade]
            canvas.create_text(8 * s, middle, text=grade, font=(FONT, 10, "bold"), fill=colour)
            canvas.create_rectangle(left, top, left + bar_space, top + bar_height,
                                    fill="#F1F5F9", outline="")
            if count:
                canvas.create_rectangle(left, top, left + bar_space * count / most,
                                        top + bar_height, fill=colour, outline="")
            canvas.create_text(left + bar_space + 10 * s, middle, text=str(count),
                               anchor="w", font=(FONT, 10, "bold"), fill=TEXT)

    def show_output(self, title, body):
        """Replace the text in the details panel."""
        self.output.config(state="normal")
        self.output.delete("1.0", tk.END)
        self.output.insert(tk.END, f"{title}\n{'=' * len(title)}\n\n{body}\n")
        self.output.config(state="disabled")

    def summary_text(self, students):
        """Return the class size, average and grade breakdown as text."""
        count, average = class_summary(students)
        grades = "  ".join(f"{grade}:{number}"
                           for grade, number in grade_distribution(students).items())
        return (f"Number of students: {count}\n"
                f"Average percentage: {average:.2f}%\n"
                f"Grades: {grades}")

    def show_students(self, title, students):
        """Show several student records followed by the class summary."""
        records = "\n\n".join(format_student(student) for student in students)
        self.show_output(title, f"{records}\n\n{'-' * 34}\n{self.summary_text(students)}")

    def selected_student(self):
        """Return the student selected in the table, or None with a warning."""
        selection = self.table.selection()
        if not selection:
            messagebox.showwarning("No student selected",
                                   "Please select a student in the table first.")
            return None
        code = int(selection[0])
        return next(student for student in self.students if student.code == code)

    def highlight(self, student):
        """Select a student's row, clearing the search if it hides them."""
        if not self.table.exists(str(student.code)):
            self.search_text.set("")
        self.table.selection_set(str(student.code))
        self.table.see(str(student.code))

    def save_changes(self):
        """Save the students to the file, showing an error if that fails."""
        try:
            save_students(self.data_file, self.students)
        except OSError as error:
            messagebox.showerror("Save failed", f"Could not save changes:\n{error}")

    # --- menu options -----------------------------------------------------

    def view_all(self):
        """Menu option 1: show every student record and the class summary."""
        self.search_text.set("")
        self.show_students("All student records", self.students)

    def view_individual(self):
        """Menu option 2: show the student selected in the table."""
        student = self.selected_student()
        if student:
            self.show_output("Student record", format_student(student))

    def show_highest(self):
        """Menu option 3: show the student with the highest total."""
        student = find_highest(self.students)
        if student:
            self.highlight(student)
            self.show_output("Highest total score", format_student(student))

    def show_lowest(self):
        """Menu option 4: show the student with the lowest total."""
        student = find_lowest(self.students)
        if student:
            self.highlight(student)
            self.show_output("Lowest total score", format_student(student))

    def sort_records(self):
        """Menu option 5: sort the table by the chosen field and order."""
        self.sort_by = self.sort_choice.get()
        self.descending = self.order_choice.get() == "Descending"
        # Show the arrow on the first column that sorts this way.
        self.sort_column = next(column[0] for column in self.COLUMNS
                                if column[3] == self.sort_by)
        self.refresh_table()
        ordered = sort_students(self.students, self.sort_by, self.descending)
        self.show_students(f"Sorted by {self.sort_by.lower()} "
                           f"({self.order_choice.get().lower()})", ordered)

    def sort_by_heading(self, column_id):
        """Clicking a heading sorts by it; clicking it again reverses the order."""
        if self.sort_column == column_id:
            self.descending = not self.descending
        else:
            self.sort_column, self.descending = column_id, False
        self.sort_by = next(column[3] for column in self.COLUMNS if column[0] == column_id)
        self.sort_choice.set(self.sort_by)
        self.order_choice.set("Descending" if self.descending else "Ascending")
        self.refresh_table()

    def add_student(self):
        """Menu option 6: open the form for a new student."""
        existing_codes = {student.code for student in self.students}
        StudentForm(self.root, "Add student", self.on_student_added, existing_codes)

    def on_student_added(self, student):
        """Add the new student, save the file and show their record."""
        self.students.append(student)
        self.save_changes()
        self.refresh_table()
        self.highlight(student)
        self.show_output("Student added", format_student(student))

    def delete_student(self):
        """Menu option 7: delete the selected student after confirming."""
        student = self.selected_student()
        if student is None:
            return
        if not messagebox.askyesno("Delete student",
                                   f"Delete {student.name} ({student.code})?\n"
                                   "This cannot be undone."):
            return
        self.students.remove(student)
        self.save_changes()
        self.refresh_table()
        self.show_output("Student deleted", f"{student.name} ({student.code})\nwas removed.")

    def update_student(self):
        """Menu option 8: open the form filled in with the selected student."""
        student = self.selected_student()
        if student:
            StudentForm(self.root, "Update student", self.on_student_updated,
                        existing_codes=set(), student=student)

    def on_student_updated(self, updated):
        # Replace the record that has the same student number.
        """Replace the student's record, save the file and show it."""
        for index, student in enumerate(self.students):
            if student.code == updated.code:
                self.students[index] = updated
                break
        self.save_changes()
        self.refresh_table()
        self.highlight(updated)
        self.show_output("Student updated", format_student(updated))


def main():
    """Load the student file, show an error if that fails, otherwise open the window."""
    root = tk.Tk()
    try:
        students = load_students(DATA_FILE)
    except (OSError, ValueError) as error:
        root.withdraw()
        messagebox.showerror("Could not load data", f"{DATA_FILE.name}:\n{error}")
        root.destroy()
        return

    StudentManagerApp(root, students, DATA_FILE)
    root.mainloop()


if __name__ == "__main__":
    main()
