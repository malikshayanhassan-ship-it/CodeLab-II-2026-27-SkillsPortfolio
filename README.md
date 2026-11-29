# Programming Skills Portfolio – CodeLab II

Three Python Tkinter applications written for the Programming Skills Portfolio assessment. Each exercise is in its own folder inside `Assessment 1 - Skills Portfolio`.

| Folder | Program | What it does |
|---|---|---|
| `01-MathsQuiz` | `maths_quiz.py` | 10-question addition/subtraction quiz with three difficulty levels, two attempts per question, a score out of 100, a grade and saved high scores |
| `02-JokeAssistant` | `joke_assistant.py` | "Alexa tell me a Joke" assistant that reads `randomJokes.txt` and shows a setup, then its punchline |
| `03-StudentManager` | `student_manager.py` | Views, searches, sorts, adds, deletes and updates the student marks in `studentMarks.txt` (including all extension tasks) |

## Requirements
- Python 3.8 or later (Tkinter is included with the standard Windows/macOS installer)
- No third-party packages

## Running a program
From a terminal in the repository folder:

```
cd "Assessment 1 - Skills Portfolio/01-MathsQuiz"
python maths_quiz.py
```

Replace the folder and file name for the other two exercises. Each program reads its data file from its own folder, so `randomJokes.txt` and `studentMarks.txt` must stay next to their scripts.

**In VS Code:** open the repository folder, install the Python extension, open the `.py` file and press **Run Python File** (the ▶ button, top right).

## Testing
The checks run on each app, and the problems testing found and how they were fixed, are listed in [TESTING.md](TESTING.md).

## 1. Maths Quiz

![Maths Quiz menu](screenshots/maths_quiz_menu.png)
![Maths Quiz question](screenshots/maths_quiz_question.png)
![Maths Quiz results](screenshots/maths_quiz_results.png)

**Brief requirements**
- Difficulty menu: Easy (1 digit), Moderate (2 digits), Advanced (4 digits)
- Random numbers and a random choice of `+` or `-` for every question
- 10 points for a correct first attempt, 5 for a correct second attempt
- Final score out of 100 with a grade (A+ to F) and a Play Again option
- Uses the function names required by the brief: `displayMenu`, `randomInt`, `decideOperation`, `displayProblem`, `isCorrect`, `displayResults`

**Extended features**
- Countdown timer for every question (15 / 25 / 45 seconds by level); the bar turns from green to amber to red as time runs out
- Progress bar, running score and attempt counter during the quiz
- Animated score ring, plus statistics: questions right first time, total time and average time per question
- Results screen reviews every question: the correct answer, what you typed, the points earned and the time taken
- Best score for each level is saved to `highScores.json` and shown on the menu
- Styled interface with colour-coded difficulty cards, and Exit / Main Menu buttons on every screen
- Non-numeric input is rejected without using up an attempt; Enter submits an answer

## 2. Joke Assistant

![Joke Assistant thinking](screenshots/joke_thinking.png)
![Joke Assistant](screenshots/joke_assistant.png)

**Brief requirements**
- Buttons: *Alexa tell me a Joke*, *Show Punchline*, *Next Joke* and *Quit*
- A random joke's setup is shown first, then its punchline on request

**Extended features**
- Animated "Alexa" light ring that spins while a joke is chosen and lights up when it is told
- Jokes are dealt like a shuffled deck (`JokeDeck`), so every joke is told once before any repeats, and never the same joke twice in a row
- Progress bar showing how far through the collection you are, with round and total counters
- Buttons are enabled only when they make sense (no punchline before a joke, nothing while the ring spins)
- Dark smart-speaker style interface with an Exit button
- Keyboard shortcuts: Space = new joke, P = punchline, Esc = quit
- Clear error message if the jokes file is missing or empty

## 3. Student Manager

![Student Manager](screenshots/student_manager.png)
![Student Manager search](screenshots/student_manager_search.png)
![Add student form](screenshots/student_form.png)

**Brief requirements**
- Options 1–4: view all records (with class size and average), view one record, highest and lowest total
- Extension options 5–8: sort (ascending/descending), add, delete and update
- Add, delete and update are saved straight back to `studentMarks.txt`, with the student count on the first line kept correct

**Extended features**
- Dashboard with summary cards (class size, class average, highest and lowest) and a grade distribution bar chart, all updated after every change
- Records are shown in a striped table; failing students are highlighted
- Clicking a column heading sorts by it (with a ▲/▼ arrow), clicking again reverses the order
- Sort by overall mark, name, student number, coursework or exam
- Live search box filters by name or student number as you type
- Styled interface with a sidebar menu and an Exit button
- All input is validated: student number 1000–9999 and unique, coursework 0–20, exam 0–100, name not empty and without commas
- A damaged data file is reported with the line number of the problem instead of crashing

## Acknowledgement
These programs were developed with assistance from Claude (Anthropic AI assistant), as noted at the top of each source file, in line with the module's referencing requirements.
