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
        """Store the jokes; the deck is shuffled on the first deal."""
        if not jokes:
            raise ValueError("There are no jokes to choose from.")
        self.jokes = list(jokes)
        self.remaining = []
        self.last_dealt = None
        self.round = 0

    def deal(self):
        """Return the next joke, reshuffling once every joke has been told."""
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
        """Return how many jokes have been dealt since the last reshuffle."""
        if self.round == 0:  # nothing has been dealt yet
            return 0
        return len(self.jokes) - len(self.remaining)


def apply_theme(root):
    """Colours for the ttk buttons and progress bar ('clam' allows recolouring)."""
    root.configure(bg=BG)
    style = ttk.Style(root)
    style.theme_use("clam")
    button_colours = {
        "Cyan": (CYAN_DARK, "#06B6D4"),
        "Purple": (PURPLE_DARK, PURPLE),
        "Teal": (TEAL_DARK, TEAL),
        "Red": (RED_DARK, RED),
    }
    for name, (colour, hover) in button_colours.items():
        style.configure(f"{name}.TButton", background=colour, foreground="white",
                        borderwidth=0, focuscolor=colour, padding=(14, 9),
                        font=(FONT, 10, "bold"))
        style.map(f"{name}.TButton",
                  background=[("disabled", "#334155"), ("pressed", hover), ("active", hover)],
                  foreground=[("disabled", "#64748B")])
    style.configure("Cyan.Horizontal.TProgressbar", background=CYAN, troughcolor=CARD,
                    bordercolor=CARD, lightcolor=CYAN, darkcolor=CYAN, thickness=8)


class JokeAssistantApp:
    """The joke assistant window and the actions behind its buttons."""
    def __init__(self, root, jokes):
        """Set up the window, theme, widgets and keyboard shortcuts."""
        self.root = root
        self.deck = JokeDeck(jokes)
        self.total_jokes = len(jokes)
        self.current_joke = None
        self.jokes_told = 0
        self.thinking = False
        self.thinking_ms = THINKING_MS
        self.animation_job = None
        # Canvas sizes are in pixels, so scale them to match display scaling.
        self.scale = root.winfo_fpixels("1i") / 96

        # No fixed window size: the window fits its content at any display scaling.
        self.root.title("Alexa Joke Assistant")
        self.root.resizable(False, False)
        apply_theme(root)

        self.build_header()
        body = tk.Frame(root, bg=BG, padx=30, pady=20)
        body.pack(fill="both", expand=True)
        self.build_ring(body)
        self.build_speech_card(body)
        self.build_buttons(body)
        self.build_progress(body)

        root.bind("<space>", lambda event: self.tell_joke())
        root.bind("<KeyPress-p>", lambda event: self.show_punchline())
        root.bind("<KeyPress-P>", lambda event: self.show_punchline())
        root.bind("<Escape>", lambda event: root.destroy())

    # --- layout -----------------------------------------------------------

    def build_header(self):
        """Build the header bar with the title and an Exit button."""
        header = tk.Frame(self.root, bg=HEADER, padx=20, pady=12)
        header.pack(fill="x")
        tk.Label(header, text="alexa", font=(FONT, 18, "bold"), fg=CYAN,
                 bg=HEADER).pack(side="left")
        tk.Label(header, text="Joke Assistant", font=(FONT, 11), fg=MUTED,
                 bg=HEADER).pack(side="left", padx=10, pady=(5, 0))
        ttk.Button(header, text="Exit", style="Red.TButton",
                   command=self.root.destroy).pack(side="right")

    def build_ring(self, parent):
        """Create the light ring canvas and the status line beneath it."""
        self.ring_size = int(110 * self.scale)
        self.ring = tk.Canvas(parent, width=self.ring_size, height=self.ring_size,
                              bg=BG, highlightthickness=0)
        self.ring.pack()
        self.draw_ring("idle")
        self.status_label = tk.Label(parent, text="Ask me for a joke!", font=(FONT, 11),
                                     fg=MUTED, bg=BG)
        self.status_label.pack(pady=(6, 12))

    def build_speech_card(self, parent):
        """Create the card that shows the setup and the punchline."""
        card = tk.Frame(parent, bg=CARD, padx=25, pady=18)
        card.pack(fill="x")
        # A fixed width (in characters) stops the window resizing for every joke.
        wrap = int(470 * self.scale)
        self.setup_label = tk.Label(card, text="Press  “Alexa tell me a Joke”  to begin.",
                                    font=(FONT, 14), fg=TEXT, bg=CARD, width=44,
                                    wraplength=wrap, justify="center", height=3)
        self.setup_label.pack(fill="x")
        tk.Frame(card, bg="#334155", height=1).pack(fill="x", pady=8)
        self.punchline_label = tk.Label(card, text="", font=(FONT, 14, "italic"), fg=CYAN,
                                        bg=CARD, width=44, wraplength=wrap, justify="center",
                                        height=2)
        self.punchline_label.pack(fill="x")

    def build_buttons(self, parent):
        """Create the four buttons required by the brief."""
        buttons = tk.Frame(parent, bg=BG)
        buttons.pack(pady=(16, 0))
        self.tell_button = ttk.Button(buttons, text="Alexa tell me a Joke", width=22,
                                      style="Cyan.TButton", command=self.tell_joke)
        # The punchline and next buttons stay disabled until a joke is showing.
        self.punchline_button = ttk.Button(buttons, text="Show Punchline", width=22,
                                           style="Purple.TButton", command=self.show_punchline,
                                           state=tk.DISABLED)
        self.next_button = ttk.Button(buttons, text="Next Joke", width=22, style="Teal.TButton",
                                      command=self.tell_joke, state=tk.DISABLED)
        self.quit_button = ttk.Button(buttons, text="Quit", width=22, style="Red.TButton",
                                      command=self.root.destroy)

        self.tell_button.grid(row=0, column=0, padx=5, pady=5)
        self.punchline_button.grid(row=0, column=1, padx=5, pady=5)
        self.next_button.grid(row=1, column=0, padx=5, pady=5)
        self.quit_button.grid(row=1, column=1, padx=5, pady=5)

    def build_progress(self, parent):
        """Create the jokes-heard counter, progress bar and shortcut hint."""
        self.progress_label = tk.Label(parent, text=f"Jokes heard: 0 of {self.total_jokes}",
                                       font=(FONT, 10), fg=MUTED, bg=BG)
        self.progress_label.pack(pady=(16, 4))
        self.progress = ttk.Progressbar(parent, style="Cyan.Horizontal.TProgressbar",
                                        maximum=self.total_jokes)
        self.progress.pack(fill="x")
        tk.Label(parent, text="Shortcuts:  Space = new joke    P = punchline    Esc = quit",
                 font=(FONT, 9), fg="#64748B", bg=BG).pack(pady=(10, 0))

    # --- light ring -------------------------------------------------------

    def draw_ring(self, mode, angle=90):
        """Draw the light ring: dim when idle, a spinning arc when thinking,
        and fully lit when speaking."""
        canvas, size = self.ring, self.ring_size
        width = 10 * self.scale
        pad = width
        canvas.delete("all")
        canvas.create_oval(pad, pad, size - pad, size - pad, outline=RING_IDLE, width=width)
        if mode == "thinking":
            canvas.create_arc(pad, pad, size - pad, size - pad, start=angle, extent=110,
                              style="arc", outline=CYAN, width=width)
        elif mode == "speaking":
            canvas.create_oval(pad, pad, size - pad, size - pad, outline=CYAN, width=width)
        inner = size * 0.36
        canvas.create_oval(inner, inner, size - inner, size - inner,
                           fill=CYAN if mode == "speaking" else CARD, outline="")

    def spin(self, angle, frames_left):
        """Rotate the arc one step per frame, then reveal the joke."""
        self.draw_ring("thinking", angle)
        if frames_left <= 0:
            self.animation_job = None
            self.reveal_setup()
            return
        self.animation_job = self.root.after(FRAME_MS, self.spin, (angle - 20) % 360,
                                             frames_left - 1)

    # --- actions ----------------------------------------------------------

    def set_joke_buttons(self, state):
        """Enable or disable the three joke buttons together."""
        for button in (self.tell_button, self.next_button, self.punchline_button):
            button.config(state=state)

    def tell_joke(self):
        """Pick the next joke, spin the ring briefly, then show its setup."""
        if self.thinking:  # ignore clicks while the ring is spinning
            return
        self.current_joke = self.deck.deal()
        self.jokes_told += 1
        self.setup_label.config(text="")
        self.punchline_label.config(text="")

        if self.thinking_ms <= 0:
            self.reveal_setup()
            return
        self.thinking = True
        self.set_joke_buttons(tk.DISABLED)
        self.status_label.config(text="Thinking of a good one...", fg=CYAN)
        self.spin(90, self.thinking_ms // FRAME_MS)

    def reveal_setup(self):
        """Light the ring, show the joke's setup and update the progress bar."""
        self.thinking = False
        self.draw_ring("speaking")
        setup, _ = self.current_joke
        self.setup_label.config(text=setup)
        self.status_label.config(text="Here's one for you...", fg=MUTED)
        self.set_joke_buttons(tk.NORMAL)

        told = self.deck.told_this_round()
        self.progress.config(value=told)
        self.progress_label.config(text=f"Jokes heard: {told} of {self.total_jokes}   ·   "
                                        f"Round {self.deck.round}   ·   "
                                        f"{self.jokes_told} told in total")

    def show_punchline(self):
        """Show the punchline of the current joke."""
        if self.current_joke is None or self.thinking:
            return
        _, punchline = self.current_joke
        self.punchline_label.config(text=punchline)
        self.punchline_button.config(state=tk.DISABLED)
        self.status_label.config(text="Ba dum tss!", fg=PURPLE)


def main():
    """Load the jokes, show an error if that fails, otherwise open the window."""
    root = tk.Tk()
    try:
        jokes = load_jokes(JOKES_FILE)
    except OSError as error:
        root.withdraw()
        messagebox.showerror("Jokes not found", f"Could not open {JOKES_FILE.name}:\n{error}")
        root.destroy()
        return

    if not jokes:
        root.withdraw()
        messagebox.showerror("No jokes", f"{JOKES_FILE.name} does not contain any jokes.")
        root.destroy()
        return

    JokeAssistantApp(root, jokes)
    root.mainloop()


if __name__ == "__main__":
    main()
