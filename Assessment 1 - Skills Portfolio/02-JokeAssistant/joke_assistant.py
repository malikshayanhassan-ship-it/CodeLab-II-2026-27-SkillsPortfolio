"""
Exercise 2 - Alexa, tell me a Joke

A Tkinter joke-telling assistant. Jokes are read from randomJokes.txt, where
each line holds a setup and a punchline separated by a question mark.

Extra features beyond the brief:
- an animated "Alexa" light ring that spins while a joke is chosen
- jokes are dealt like a shuffled deck, so none repeats until all have been told
- a progress bar showing how far through the collection you are
- keyboard shortcuts: Space = new joke, P = punchline, Esc = quit
- a dark, styled interface with an Exit button

Acknowledgement: developed with assistance from Claude (Anthropic AI assistant).
Prompts: "Build Exercise 2 (Alexa tell me a Joke) from the CodeLab II Skills
Portfolio brief as a Python Tkinter application, with unit tests.", "Deal the
jokes like a shuffled deck and add a counter and keyboard shortcuts." and
"Give it a coloured, modern interface with an exit button and an animated
Alexa-style light ring."
"""

import random
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

# Resolve the data file next to this script, so the app works no matter
# which folder it is started from.
JOKES_FILE = Path(__file__).resolve().parent / "randomJokes.txt"

THINKING_MS = 900      # how long the ring spins before a joke appears
FRAME_MS = 40          # delay between animation frames (25 frames a second)

# Colour scheme (dark, like a smart speaker)
FONT = "Segoe UI"
BG = "#0F172A"
HEADER = "#020617"
CARD = "#1E293B"
TEXT = "#F1F5F9"
MUTED = "#94A3B8"
RING_IDLE = "#1E3A5F"
CYAN, CYAN_DARK = "#22D3EE", "#0891B2"
PURPLE, PURPLE_DARK = "#8B5CF6", "#7C3AED"
TEAL, TEAL_DARK = "#14B8A6", "#0D9488"
RED, RED_DARK = "#EF4444", "#DC2626"


def parse_joke(line):
    """Split one line into (setup, punchline), or return None if it is not a joke."""
    line = line.strip()
    if "?" not in line:
        return None
    # Split on the first '?' only, in case a punchline contains a question mark.
    setup, punchline = line.split("?", 1)
    setup, punchline = setup.strip(), punchline.strip()
    if not setup or not punchline:
        return None
    return setup + "?", punchline


def load_jokes(file_path):
    """Read every valid joke from the file, skipping blank or malformed lines."""
    with open(file_path, encoding="utf-8") as joke_file:
        jokes = [parse_joke(line) for line in joke_file]
    return [joke for joke in jokes if joke is not None]


class JokeDeck:
    """Deals jokes in a random order, like cards from a shuffled deck.

    Picking with random.choice every time can repeat the same joke after only
    a few clicks. Dealing from a shuffled copy guarantees every joke is told
    once before any joke is repeated.
    """

    def __init__(self, jokes):
        if not jokes:
            raise ValueError("There are no jokes to choose from.")
        self.jokes = list(jokes)
        self.remaining = []
        self.last_dealt = None
        self.round = 0

    def deal(self):
        if not self.remaining:
            self.round += 1
            self.remaining = self.jokes[:]
            random.shuffle(self.remaining)
            # pop() takes from the end of the list. If the joke about to be
            # dealt is the one just told, swap it to the front so the same
            # joke is never shown twice in a row across a reshuffle.
            if len(self.remaining) > 1 and self.remaining[-1] == self.last_dealt:
                self.remaining[0], self.remaining[-1] = self.remaining[-1], self.remaining[0]
        self.last_dealt = self.remaining.pop()
        return self.last_dealt

    def told_this_round(self):
        if self.round == 0:  # nothing has been dealt yet
            return 0
        return len(self.jokes) - len(self.remaining)
