# Testing

Each app was tested by running it and checking its behaviour against the brief, including invalid input and missing files. The results below are from the finished versions. The second section lists problems that testing found during development and how each was fixed.

## 1. Maths Quiz

| # | Test | Expected result | Result |
|---|---|---|---|
| 1 | Generate 500 numbers at each level | Easy 0–9, Moderate 10–99, Advanced always 4 digits | Pass |
| 2 | Generate many operations | Both `+` and `-` appear | Pass |
| 3 | Correct answer on first attempt | "Correct! +10 points", score rises by 10 | Pass |
| 4 | Wrong first answer, then correct | "Not quite – one more try", then +5 points | Pass |
| 5 | Wrong answer twice | Correct answer shown, 0 points, next question | Pass |
| 6 | Type letters (`abc`) as an answer | "Please enter a whole number", attempt **not** used up | Pass |
| 7 | Press Submit again after a question is answered | Ignored – no double scoring | Pass |
| 8 | Let the timer reach zero | "Time's up!", answer shown, 0 points | Pass |
| 9 | Play a full quiz (mix of right, second-try, wrong and timed-out answers) | 10 questions, correct to tal (70), grade B, review lists all 10 | Pass |
| 10 | Grade boundaries: 100, 90, 85, 70, 60, 50, 45, 0 | A+, A+, A, B, C, D, F, F | Pass |
| 11 | Beat the high score, then score lower | First saves to `highScores.json`, second does not replace it | Pass |
| 12 | Damaged or missing `highScores.json` | Quiz still starts with no high scores | Pass |
| 13 | Press Main Menu during a quiz | Asks to confirm, returns to menu and stops the timer | Pass |

## 2. Joke Assistant

| # | Test | Expected result | Result 
|---|---|---|---|
| 1 | Load `randomJokes.txt` | All 37 jokes loaded, each setup ends with `?` | Pass |
| 2 | Line with a second `?` in the punchline | Split only at the first `?` | Pass |
| 3 | Blank line or line with no `?` | Skipped, no crash | Pass |
| 4 | Press "Alexa tell me a Joke" | Ring spins, then the setup appears; buttons locked while spinning | Pass |
| 5 | Press "Show Punchline" | Punchline appears below the setup; button then disabled | Pass |
| 6 | Press "Next Joke" | New setup shown, old punchline cleared | Pass |
| 7 | Ask for 37 jokes in a row | All 37 different – no repeats until the deck is used up | Pass |
| 8 | Keep dealing for 1000 jokes | Never the same joke twice in a row, even after reshuffling | Pass |
| 9 | Progress counter before any joke | Shows 0 of 37 | Pass |
| 10 | Missing or empty jokes file | Clear error message instead of a crash | Pass |

## 3. Student Manager

| # | Test | Expected result | Result |
|---|---|---|---|
| 1 | Load `studentMarks.txt` | 10 students, class average 68.31% | Pass |
| 2 | Totals for Jake Hobbs (10, 11, 10, exam 43) | Coursework 31, overall 74, 46.25%, grade D | Pass |
| 3 | Grade boundaries: 70, 69.9, 60, 50, 40, 39.9 | A, B, B, C, D, F | Pass |
| 4 | Option 1 – view all | Every record plus count and averagee | Pass |
| 5 | Option 2 with no student selected | Warning asking to select a student | Pass |
| 6 | Option 3 / Option 4 | Alan Shearer (100%) / Gareth Southgate (32.5%), row highlighted | Pass |
| 7 | Option 5 – sort by overall mark, descending | Alan Shearer first | Pass |
| 8 | Click the Name heading twice | Sorts A–Z, then Z–A, with ▲/▼ ar row | Pass |
| 9 | Search "ja" | Only Jake Hobbs shown | Pass |
| 10 | Option 6 – add student 5555 | Added, file now starts with 11 | Pass |
| 11 | Add a second student with number 5555 | Rejected: "already exists" | Pass |
| 12 | Add with coursework 21, exam 101 or number 999 | Rejected with a message naming the problem | Pass |
| 13 | Option 8 – change exam mark to 99 | Saved to the file, record updated | Pass |
| 14 | Option 7 – delete student 5555 | Asks to confirm, removed, file back to 10 | Pass |
| 15 | File with a broken line or a duplicate number | Error names the line number instead of crashing | Pass |

## Problems found during testing and how they were fixed

| Problem | Cause | Fix |
|---|---|---|
| Buttons, text and table rows were cut off or overlapping on a screen with display scaling above 100% | Window sizes and table widths were fixed in pixels | Windows now size themselves to their content; table row heights and column widths are measured from the font |
| Joke Assistant window changed width with every joke | The setup label grew to fit each joke's length | Gave the joke labels a fixed width in characters |
| Joke counter reported 5 jokes told before any had been dealt | `told_this_round()` counted an empty deck as fully dealt | Returns 0 until the first deal |
| A timer tick could arrive after a question had already ended | Scheduled `after()` callbacks keep running unless cancelled | All scheduled callbacks are cancelled when the screen changes, and `tick()` ignores answered questions |
| A card border turned dark when the answer box had focus | Tkinter frames use a separate focus highlight colour | Set the focus colour to match the normal border |
| The light ring left faint marks when it dimmed after the punchline | Redrawing the thick ring outline left traces | The ring stays lit after the punchline |
