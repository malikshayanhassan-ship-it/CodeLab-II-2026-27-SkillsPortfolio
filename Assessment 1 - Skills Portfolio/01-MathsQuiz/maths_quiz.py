"""
Exercise 1 - Maths Quiz

A Tkinter quiz of ten addition/subtraction problems. The player chooses a
difficulty level, gets two attempts per question (10 points on the first
attempt, 5 on the second) and finishes with a score out of 100 and a grade.

Extra features beyond the brief:
- a countdown timer for every question (more time for harder levels)
- a progress bar, running score and attempt counter during the quiz
- an animated score ring, timing statistics and a review of every question
- the best score for each difficulty level is saved to highScores.json
- a styled interface with an Exit button on every screen

The required function names in the brief (displayMenu, randomInt, ...) are
camelCase, so camelCase is used consistently throughout this file.

Acknowledgement: developed with assistance from Claude (Anthropic AI assistant).
Prompts: "Build Exercise 1 (Maths Quiz) from the CodeLab II Skills Portfolio
brief as a Python Tkinter application, with unit tests.", "Extend it with a
progress bar, a question review and saved high scores." and "Give it a
coloured, modern interface with an exit button and a countdown timer."
"""

# Standard library modules only - nothing extra needs installing.
import json
import random
import time
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

# Quiz rules
QUESTIONS_PER_QUIZ = 10
FIRST_ATTEMPT_POINTS = 10
SECOND_ATTEMPT_POINTS = 5
MAX_ATTEMPTS = 2
MAX_SCORE = QUESTIONS_PER_QUIZ * FIRST_ATTEMPT_POINTS
FEEDBACK_DELAY_MS = 1200  # how long "Correct!" etc. stays on screen

# The best scores are saved in the same folder as this file.
HIGH_SCORES_FILE = Path(__file__).resolve().parent / "highScores.json"

# Level number -> (name, smallest value, largest value).
# Easy = 1 digit, Moderate = 2 digits, Advanced = 4 digits, as in the brief.
DIFFICULTY_LEVELS = {
    1: ("Easy", 0, 9),
    2: ("Moderate", 10, 99),
    3: ("Advanced", 1000, 9999),
}

# Seconds allowed for each question; bigger numbers get more time.
TIME_LIMITS = {1: 15, 2: 25, 3: 45}

# Checked from highest to lowest, so the first boundary the score reaches wins.
GRADE_BOUNDARIES = [(90, "A+"), (80, "A"), (70, "B"), (60, "C"), (50, "D")]

# Colour scheme
FONT = "Segoe UI"
BG = "#EEF2F7"
CARD = "#FFFFFF"
BORDER = "#E2E8F0"
HEADER = "#312E81"
TEXT = "#1F2937"
MUTED = "#6B7280"
TRACK = "#E5E7EB"
PRIMARY, PRIMARY_DARK = "#4F46E5", "#4338CA"
SUCCESS, SUCCESS_DARK = "#16A34A", "#15803D"
WARNING, WARNING_DARK = "#F59E0B", "#D97706"
DANGER, DANGER_DARK = "#DC2626", "#B91C1C"

LEVEL_COLOURS = {1: SUCCESS, 2: WARNING, 3: DANGER}
LEVEL_BUTTON_STYLES = {1: "Success.TButton", 2: "Warning.TButton", 3: "Danger.TButton"}


# ---------------------------------------------------------------------------
# Quiz logic (no GUI code, so it can be unit tested)
# ---------------------------------------------------------------------------

def randomInt(level):
    """Return a random number whose size depends on the difficulty level."""
    _, minValue, maxValue = DIFFICULTY_LEVELS[level]
    return random.randint(minValue, maxValue)


def decideOperation():
    """Randomly choose addition or subtraction, returned as '+' or '-'."""
    return random.choice("+-")


def calculateAnswer(firstNumber, secondNumber, operation):
    """Return the correct answer for a problem."""
    if operation == "+":
        return firstNumber + secondNumber
    if operation == "-":
        return firstNumber - secondNumber
    raise ValueError(f"Unsupported operation: {operation}")


def pointsForAttempt(attempt):
    """Points awarded for a correct answer on the given attempt (1 or 2)."""
    return FIRST_ATTEMPT_POINTS if attempt == 1 else SECOND_ATTEMPT_POINTS


def isCorrect(userAnswer, correctAnswer, attempt):
    """Check an answer and return (wasCorrect, feedbackMessage).

    Returning the message instead of showing it keeps this function free of
    any GUI code, so it can be unit tested on its own.
    """
    if userAnswer == correctAnswer:
        return True, f"Correct! +{pointsForAttempt(attempt)} points."
    if attempt < MAX_ATTEMPTS:
        return False, "Not quite - you have one more try."
    return False, f"Incorrect. The answer was {correctAnswer}."


def gradeForScore(score):
    """Convert a final score out of 100 into a grade."""
    for boundary, grade in GRADE_BOUNDARIES:
        if score >= boundary:
            return grade
    # No boundary was reached, so the score is a fail.
    return "F"


def scoreColour(score):
    """Green for a good score, amber for a middling one, red for a low one."""
    if score >= 70:
        return SUCCESS
    if score >= 50:
        return WARNING
    return DANGER


def timerStage(secondsLeft, timeLimit):
    """Return 'Green', 'Amber' or 'Red' depending on how much time is left."""
    # More than half the time left is green, more than a quarter is amber.
    fractionLeft = secondsLeft / timeLimit
    if fractionLeft > 0.5:
        return "Green"
    if fractionLeft > 0.25:
        return "Amber"
    return "Red"


def formatSeconds(seconds):
    """Format a duration for display, e.g. 83 -> '1m 23s', 9 -> '9s'."""
    minutes, seconds = divmod(round(seconds), 60)
    return f"{minutes}m {seconds:02d}s" if minutes else f"{seconds}s"


def loadHighScores(filePath):
    """Return the saved best score for each level, or {} if there are none yet.

    A missing or damaged file is treated as "no high scores" so the quiz
    still starts normally.
    """
    try:
        with open(filePath, encoding="utf-8") as scoresFile:
            scores = json.load(scoresFile)
    except (OSError, json.JSONDecodeError):
        return {}
    # The file should hold a dictionary such as {"Easy": 80, "Moderate": 65}.
    if not isinstance(scores, dict):
        return {}
    # Keep only whole-number scores and ignore anything else in the file.
    return {level: score for level, score in scores.items() if isinstance(score, int)}


def saveHighScores(filePath, scores):
    """Write the best score for each level to the JSON file."""
    with open(filePath, "w", encoding="utf-8") as scoresFile:
        json.dump(scores, scoresFile, indent=2)


def updateHighScore(scores, levelName, score):
    """Store the score if it beats the best for that level. Returns True if it did."""
    # -1 is used when a level has no record yet, so even a score of 0 counts.
    if score > scores.get(levelName, -1):
        scores[levelName] = score
        return True
    return False


# ---------------------------------------------------------------------------
# GUI
# ---------------------------------------------------------------------------

TIMER_COLOURS = {"Green": SUCCESS, "Amber": WARNING, "Red": DANGER}


def applyTheme(root):
    """Set up the colours used by the ttk buttons and progress bars.

    The 'clam' theme is used because, unlike the default Windows theme,
    it allows button and progress bar colours to be changed.
    """
    root.configure(bg=BG)
    style = ttk.Style(root)
    style.theme_use("clam")

    buttonColours = {
        "Primary": (PRIMARY, PRIMARY_DARK),
        "Success": (SUCCESS, SUCCESS_DARK),
        "Warning": (WARNING, WARNING_DARK),
        "Danger": (DANGER, DANGER_DARK),
        "Header": ("#4C47B8", "#5B56CC"),
    }
    for name, (colour, hover) in buttonColours.items():
        style.configure(f"{name}.TButton", background=colour, foreground="white",
                        borderwidth=0, focuscolor=colour, padding=(16, 8),
                        font=(FONT, 10, "bold"))
        style.map(f"{name}.TButton",
                  background=[("disabled", TRACK), ("pressed", hover), ("active", hover)],
                  foreground=[("disabled", MUTED)])

    barColours = {"Quiz": PRIMARY, **TIMER_COLOURS}
    for name, colour in barColours.items():
        style.configure(f"{name}.Horizontal.TProgressbar", background=colour,
                        troughcolor=TRACK, bordercolor=TRACK, lightcolor=colour,
                        darkcolor=colour, thickness=10)


class MathsQuizApp:
    """The quiz window. A header bar stays at the top; each screen is built
    inside one container frame, which is cleared before the next screen."""

    def __init__(self, root, highScoresFile=HIGH_SCORES_FILE):
        """Set up the window, theme, quiz state and the first screen."""
        self.root = root
        self.root.title("Maths Quiz")
        self.root.resizable(False, False)
        applyTheme(root)
        # Canvas sizes are in pixels, so scale them to match display scaling.
        self.scale = root.winfo_fpixels("1i") / 96

        self.highScoresFile = highScoresFile
        self.highScores = loadHighScores(highScoresFile)
        self.feedbackDelayMs = FEEDBACK_DELAY_MS

        self.level = None
        self.score = 0
        self.questionNumber = 0
        self.attempt = 1
        self.problemText = ""
        self.correctAnswer = None
        self.answersGiven = []
        # One entry per question: (problem, answer, answers given, points, seconds).
        self.history = []
        self.inQuiz = False
        self.locked = False
        self.timeLeft = 0
        self.questionStart = 0.0

        # Ids of scheduled root.after() callbacks, so they can be cancelled
        # when the screen changes (otherwise an old timer could keep running).
        self.timerJob = None
        self.nextJob = None
        self.ringJob = None

        self.buildHeader()
        # No fixed window size: the window fits whatever each screen contains,
        # so nothing is cut off when Windows display scaling is above 100%.
        self.container = tk.Frame(root, bg=BG, padx=30, pady=20)
        self.container.pack(fill="both", expand=True)

        self.displayMenu()

    # --- shared helpers ---------------------------------------------------

    def buildHeader(self):
        """Build the header bar with the title and the Exit / Main Menu buttons."""
        header = tk.Frame(self.root, bg=HEADER, padx=20, pady=12)
        header.pack(fill="x")
        tk.Label(header, text="Maths Quiz", font=(FONT, 17, "bold"),
                 fg="white", bg=HEADER).pack(side="left")
        tk.Label(header, text="+  -  practice", font=(FONT, 10),
                 fg="#C7D2FE", bg=HEADER).pack(side="left", padx=10, pady=(5, 0))
        ttk.Button(header, text="Exit", style="Danger.TButton",
                   command=self.exitApp).pack(side="right")
        self.menuButton = ttk.Button(header, text="Main Menu", style="Header.TButton",
                                     command=self.confirmMainMenu)

    def card(self, **packOptions):
        """Create a white card frame inside the container and return it."""
        frame = tk.Frame(self.container, bg=CARD, padx=25, pady=20, highlightthickness=1,
                         highlightbackground=BORDER, highlightcolor=BORDER)
        frame.pack(fill="x", **packOptions)
        return frame

    def cancelJobs(self):
        """Cancel any scheduled timer, next-question or animation callbacks."""
        for jobName in ("timerJob", "nextJob", "ringJob"):
            job = getattr(self, jobName)
            if job is not None:
                self.root.after_cancel(job)
                setattr(self, jobName, None)

    def clearScreen(self):
        """Stop scheduled callbacks and remove every widget from the screen."""
        self.cancelJobs()
        for widget in self.container.winfo_children():
            widget.destroy()

    def exitApp(self):
        """Close the app, asking first if a quiz is in progress."""
        if self.inQuiz and not messagebox.askyesno(
                "Exit", "Exit now? Your progress in this quiz will be lost."):
            return
        self.root.destroy()

    def confirmMainMenu(self):
        """Return to the difficulty menu once the player confirms."""
        if messagebox.askyesno("Main menu", "Leave this quiz and go back to the menu?"):
            self.displayMenu()

    # --- menu -------------------------------------------------------------

    def displayMenu(self):
        """Show the difficulty level menu, with the best score for each level."""
        self.inQuiz = False
        self.menuButton.pack_forget()
        self.clearScreen()

        tk.Label(self.container, text="DIFFICULTY LEVEL", font=(FONT, 20, "bold"),
                 bg=BG, fg=TEXT).pack(anchor="w")
        tk.Label(self.container, text="Pick a level - answer ten questions before the clock runs out.",
                 font=(FONT, 10), bg=BG, fg=MUTED).pack(anchor="w", pady=(0, 12))

        for level, (name, _, maxValue) in DIFFICULTY_LEVELS.items():
            self.buildLevelCard(level, name, len(str(maxValue)))

        rules = self.card(pady=(10, 0))
        tk.Label(rules, text="How scoring works", font=(FONT, 11, "bold"),
                 bg=CARD, fg=TEXT).pack(anchor="w")
        tk.Label(rules, justify="left", bg=CARD, fg=MUTED, font=(FONT, 10),
                 text=f"•  {FIRST_ATTEMPT_POINTS} points for a correct first answer\n"
                      f"•  {SECOND_ATTEMPT_POINTS} points if you get it on your second try\n"
                      "•  0 points if both tries are wrong or the time runs out").pack(anchor="w")

    def buildLevelCard(self, level, name, digits):
        """Build one difficulty card with its rules, best score and Start button."""
        card = tk.Frame(self.container, bg=CARD, highlightthickness=1,
                        highlightbackground=BORDER, highlightcolor=BORDER)
        card.pack(fill="x", pady=5)
        tk.Frame(card, bg=LEVEL_COLOURS[level], width=8).pack(side="left", fill="y")

        info = tk.Frame(card, bg=CARD, padx=16, pady=10)
        info.pack(side="left", fill="both", expand=True)
        tk.Label(info, text=f"{level}. {name}", font=(FONT, 14, "bold"),
                 bg=CARD, fg=TEXT).pack(anchor="w")
        digitText = "Single-digit" if digits == 1 else f"{digits}-digit"
        tk.Label(info, text=f"{digitText} numbers  ·  {TIME_LIMITS[level]} seconds per question",
                 font=(FONT, 10), bg=CARD, fg=MUTED).pack(anchor="w")
        best = self.highScores.get(name)
        tk.Label(info, text=f"Best score: {best if best is not None else '-'}",
                 font=(FONT, 10, "bold"), bg=CARD, fg=LEVEL_COLOURS[level]).pack(anchor="w")

        # chosen=level fixes the value now; otherwise every button
        # would use the last value of the loop variable.
        ttk.Button(card, text="Start", style=LEVEL_BUTTON_STYLES[level],
                   command=lambda chosen=level: self.startQuiz(chosen)).pack(side="right", padx=16)

    # --- quiz -------------------------------------------------------------

    def startQuiz(self, level):
        """Reset the score and history for a new quiz at the chosen level."""
        self.level = level
        self.score = 0
        self.questionNumber = 0
        self.history = []
        self.inQuiz = True
        self.menuButton.pack(side="right", padx=(0, 10))
        self.nextQuestion()

    def nextQuestion(self):
        """Create the next problem, or show the results after the last one."""
        self.nextJob = None
        if self.questionNumber == QUESTIONS_PER_QUIZ:
            self.displayResults()
            return

        self.questionNumber += 1
        self.attempt = 1
        self.answersGiven = []
        self.locked = False
        firstNumber = randomInt(self.level)
        secondNumber = randomInt(self.level)
        operation = decideOperation()
        self.correctAnswer = calculateAnswer(firstNumber, secondNumber, operation)
        self.problemText = f"{firstNumber} {operation} {secondNumber}"
        self.displayProblem(self.problemText + " =")

    def displayProblem(self, problemText):
        """Show a problem with an answer box, progress bar and countdown timer."""
        self.clearScreen()
        levelName = DIFFICULTY_LEVELS[self.level][0]

        top = tk.Frame(self.container, bg=BG)
        top.pack(fill="x")
        tk.Label(top, text=f"Question {self.questionNumber} of {QUESTIONS_PER_QUIZ}",
                 font=(FONT, 12, "bold"), bg=BG, fg=TEXT).pack(side="left")
        self.scoreLabel = tk.Label(top, text=f"Score: {self.score}", font=(FONT, 11, "bold"),
                                   bg=PRIMARY, fg="white", padx=10, pady=2)
        self.scoreLabel.pack(side="right")
        tk.Label(top, text=levelName, font=(FONT, 10, "bold"), bg=LEVEL_COLOURS[self.level],
                 fg="white", padx=8, pady=2).pack(side="right", padx=8)

        ttk.Progressbar(self.container, style="Quiz.Horizontal.TProgressbar",
                        maximum=QUESTIONS_PER_QUIZ,
                        value=self.questionNumber - 1).pack(fill="x", pady=(8, 14))

        card = self.card()
        tk.Label(card, text=problemText, font=(FONT, 34, "bold"),
                 bg=CARD, fg=TEXT).pack(pady=(5, 10))

        answerRow = tk.Frame(card, bg=CARD)
        answerRow.pack()
        self.answerEntry = tk.Entry(answerRow, font=(FONT, 18), width=10, justify="center",
                                    relief="flat", bg="#F8FAFC", highlightthickness=2,
                                    highlightbackground=BORDER, highlightcolor=PRIMARY)
        self.answerEntry.pack(side="left", ipady=4)
        self.answerEntry.bind("<Return>", lambda event: self.submitAnswer())
        self.submitButton = ttk.Button(answerRow, text="Submit", style="Primary.TButton",
                                       command=self.submitAnswer)
        self.submitButton.pack(side="left", padx=(10, 0))

        self.attemptLabel = tk.Label(card, text=f"Attempt 1 of {MAX_ATTEMPTS}  ·  worth "
                                                f"{FIRST_ATTEMPT_POINTS} points",
                                     font=(FONT, 9), bg=CARD, fg=MUTED)
        self.attemptLabel.pack(pady=(10, 0))
        self.feedbackLabel = tk.Label(card, text="Type your answer and press Enter",
                                      font=(FONT, 11), bg=CARD, fg=MUTED)
        self.feedbackLabel.pack(pady=(4, 0))

        timerRow = tk.Frame(self.container, bg=BG)
        timerRow.pack(fill="x", pady=(14, 0))
        tk.Label(timerRow, text="Time left", font=(FONT, 10, "bold"),
                 bg=BG, fg=MUTED).pack(side="left")
        self.timerLabel = tk.Label(timerRow, text="", width=4, font=(FONT, 12, "bold"), bg=BG)
        self.timerLabel.pack(side="right")
        self.timerBar = ttk.Progressbar(timerRow, maximum=TIME_LIMITS[self.level])
        self.timerBar.pack(side="left", fill="x", expand=True, padx=10)

        self.answerEntry.focus_set()
        self.startTimer()

    # --- timer ------------------------------------------------------------

    def startTimer(self):
        """Start the countdown for the current question."""
        self.questionStart = time.monotonic()
        self.timeLeft = TIME_LIMITS[self.level]
        self.updateTimerDisplay()
        self.timerJob = self.root.after(1000, self.tick)

    def tick(self):
        """Called once a second by root.after() to count the timer down."""
        self.timerJob = None
        if self.locked:  # the question has already been answered
            return
        self.timeLeft -= 1
        self.updateTimerDisplay()
        if self.timeLeft <= 0:
            self.timeUp()
        else:
            self.timerJob = self.root.after(1000, self.tick)

    def updateTimerDisplay(self):
        """Update the seconds label and the coloured timer bar."""
        stage = timerStage(self.timeLeft, TIME_LIMITS[self.level])
        self.timerLabel.config(text=f"{self.timeLeft}s", fg=TIMER_COLOURS[stage])
        self.timerBar.config(value=self.timeLeft, style=f"{stage}.Horizontal.TProgressbar")

    def timeUp(self):
        """End the question with no points when the countdown reaches zero."""
        self.finishQuestion(0, f"Time's up! The answer was {self.correctAnswer}.", DANGER)

    # --- answering --------------------------------------------------------

    def submitAnswer(self):
        """Read the user's answer and decide what happens next."""
        if self.locked:  # the question is already over
            return
        try:
            userAnswer = int(self.answerEntry.get().strip())
        except ValueError:
            # Invalid input does not use up an attempt.
            self.feedbackLabel.config(text="Please enter a whole number.", fg=WARNING_DARK)
            return

        self.answersGiven.append(userAnswer)
        correct, message = isCorrect(userAnswer, self.correctAnswer, self.attempt)

        if correct:
            points = pointsForAttempt(self.attempt)
            self.score += points
            self.finishQuestion(points, message, SUCCESS)
        elif self.attempt < MAX_ATTEMPTS:
            self.attempt += 1
            self.feedbackLabel.config(text=message, fg=DANGER)
            self.attemptLabel.config(text=f"Attempt {self.attempt} of {MAX_ATTEMPTS}  ·  "
                                          f"worth {SECOND_ATTEMPT_POINTS} points")
            self.answerEntry.delete(0, tk.END)
        else:
            self.finishQuestion(0, message, DANGER)

    def finishQuestion(self, points, message, colour):
        """Record the result, show feedback, then move on after a short pause."""
        self.cancelJobs()
        self.locked = True
        seconds = time.monotonic() - self.questionStart
        self.history.append((self.problemText, self.correctAnswer, self.answersGiven,
                             points, seconds))

        self.scoreLabel.config(text=f"Score: {self.score}")
        self.feedbackLabel.config(text=message, fg=colour, font=(FONT, 12, "bold"))
        self.answerEntry.config(state="disabled")
        self.submitButton.state(["disabled"])
        self.nextJob = self.root.after(self.feedbackDelayMs, self.nextQuestion)

    # --- results ----------------------------------------------------------

    def displayResults(self):
        """Show the score ring, grade, statistics and a review of each question."""
        self.inQuiz = False
        self.menuButton.pack_forget()
        self.clearScreen()

        levelName = DIFFICULTY_LEVELS[self.level][0]
        newRecord = updateHighScore(self.highScores, levelName, self.score)
        if newRecord:
            try:
                saveHighScores(self.highScoresFile, self.highScores)
            except OSError:
                pass  # Not being able to save a high score should not stop the quiz.

        card = self.card()
        top = tk.Frame(card, bg=CARD)
        top.pack(fill="x")

        ringSize = int(150 * self.scale)
        ring = tk.Canvas(top, width=ringSize, height=ringSize, bg=CARD, highlightthickness=0)
        ring.pack(side="left")
        self.animateRing(ring, ringSize, self.score)

        details = tk.Frame(top, bg=CARD, padx=20)
        details.pack(side="left", fill="both")
        tk.Label(details, text="Quiz complete!", font=(FONT, 20, "bold"),
                 bg=CARD, fg=TEXT).pack(anchor="w")
        tk.Label(details, text=f"Grade {gradeForScore(self.score)}", font=(FONT, 16, "bold"),
                 bg=CARD, fg=scoreColour(self.score)).pack(anchor="w")
        tk.Label(details, text=f"{levelName} level  ·  {self.score} / {MAX_SCORE} points",
                 font=(FONT, 10), bg=CARD, fg=MUTED).pack(anchor="w")
        if newRecord:
            tk.Label(details, text="★ New high score!", font=(FONT, 11, "bold"),
                     bg=CARD, fg=WARNING_DARK).pack(anchor="w", pady=(4, 0))

        self.displayStats(card)
        self.displayReview(card)

        tk.Label(self.container, text="Would you like to play again?",
                 font=(FONT, 11), bg=BG, fg=TEXT).pack(pady=(14, 6))
        buttons = tk.Frame(self.container, bg=BG)
        buttons.pack()
        ttk.Button(buttons, text="Play Again", style="Primary.TButton",
                   command=self.displayMenu).pack(side="left", padx=5)
        ttk.Button(buttons, text="Exit", style="Danger.TButton",
                   command=self.root.destroy).pack(side="left", padx=5)

    def animateRing(self, canvas, size, target, current=0):
        """Fill the score ring a little at a time until it reaches the score."""
        self.drawScoreRing(canvas, size, current)
        if current < target:
            self.ringJob = self.root.after(12, self.animateRing, canvas, size,
                                           target, min(current + 2, target))
        else:
            self.ringJob = None

    def drawScoreRing(self, canvas, size, score):
        """Draw a grey track with a coloured arc showing the score."""
        canvas.delete("all")
        width = 14 * self.scale
        pad = width
        canvas.create_oval(pad, pad, size - pad, size - pad, outline=TRACK, width=width)
        if score > 0:
            # Tk draws nothing for an extent of exactly 360, so stop just short.
            extent = -min(score / MAX_SCORE * 360, 359.9)
            canvas.create_arc(pad, pad, size - pad, size - pad, start=90, extent=extent,
                              style="arc", outline=scoreColour(score), width=width)
        canvas.create_text(size / 2, size / 2 - 8 * self.scale, text=str(score),
                           font=(FONT, 28, "bold"), fill=TEXT)
        canvas.create_text(size / 2, size / 2 + 22 * self.scale, text=f"out of {MAX_SCORE}",
                           font=(FONT, 9), fill=MUTED)

    def displayStats(self, parent):
        """Show how many answers were right first time and how long the quiz took."""
        totalSeconds = sum(entry[4] for entry in self.history)
        firstTime = sum(1 for entry in self.history if entry[3] == FIRST_ATTEMPT_POINTS)
        stats = [
            ("Right first time", f"{firstTime} / {QUESTIONS_PER_QUIZ}"),
            ("Total time", formatSeconds(totalSeconds)),
            ("Average per question", f"{totalSeconds / QUESTIONS_PER_QUIZ:.1f}s"),
        ]
        row = tk.Frame(parent, bg=CARD)
        row.pack(fill="x", pady=(15, 0))
        for column, (title, value) in enumerate(stats):
            box = tk.Frame(row, bg="#F5F7FB", padx=12, pady=8)
            box.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 8, 0))
            row.columnconfigure(column, weight=1, uniform="stats")
            tk.Label(box, text=title, font=(FONT, 9), bg="#F5F7FB", fg=MUTED).pack(anchor="w")
            tk.Label(box, text=value, font=(FONT, 14, "bold"), bg="#F5F7FB",
                     fg=TEXT).pack(anchor="w")

    def displayReview(self, parent):
        """List every question with the user's answers, points and time taken."""
        tk.Label(parent, text="Question review", font=(FONT, 11, "bold"),
                 bg=CARD, fg=TEXT).pack(anchor="w", pady=(15, 4))
        review = tk.Text(parent, height=len(self.history), width=62, wrap="none",
                         font=("Consolas", 10), relief="flat", bg=CARD, fg=TEXT)
        review.pack(anchor="w")
        review.tag_configure("right", foreground=SUCCESS, font=("Consolas", 10, "bold"))
        review.tag_configure("wrong", foreground=DANGER, font=("Consolas", 10, "bold"))

        for number, (problem, answer, given, points, seconds) in enumerate(self.history, start=1):
            givenText = ", ".join(str(value) for value in given) or "no answer"
            review.insert(tk.END, "✓ " if points else "✗ ", "right" if points else "wrong")
            review.insert(tk.END, f"{number:>2}. {problem:>11} = {answer:<6} "
                                  f"you: {givenText:<13} +{points:<3} {seconds:4.1f}s\n")
        review.config(state="disabled")


def main():
    """Create the window and start the Tkinter event loop."""
    root = tk.Tk()
    MathsQuizApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
