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
    with open(filePath, "w", encoding="utf-8") as scoresFile:
        json.dump(scores, scoresFile, indent=2)


def updateHighScore(scores, levelName, score):
    """Store the score if it beats the best for that level. Returns True if it did."""
    # -1 is used when a level has no record yet, so even a score of 0 counts.
    if score > scores.get(levelName, -1):
        scores[levelName] = score
        return True
    return False