# Scholarship Shortlist: Merge Sort Visualizer

A Gradio app that ranks scholarship applicants by a final score and **shows Merge Sort building the ranking step by step**, then explains the Top N shortlist.

**Live app (Render):** RENDER_LINK_HERE
**Course:** CISC 121, Queen's University (Fall 2026)

---

## Chosen Problem

**Scholarship Shortlist.** Given a list of applicants (name, GPA, volunteer hours, essay score), the app calculates a final score for each applicant, ranks everyone from highest to lowest score using Merge Sort, and shows the top N applicants with an explanation of why they made the shortlist.

## Chosen Algorithm: Merge Sort

**Why Merge Sort fits this problem**

- **Stable.** Applicants with the same final score stay in the order they were entered, so a tie goes to whoever applied first. For a scholarship, that is a fair and predictable tie-break rule. Quick Sort is not stable, so tied applicants could swap places.
- **Always O(n log n).** Merge Sort takes about the same time whether the list is random, already ranked or completely reversed. Quick Sort with a simple pivot slows down to O(n²) on an already-sorted list, which is exactly what you get when someone re-ranks a list that is already in order.
- **Easy to follow visually.** "Split in half, then merge back together" is easy for a non-expert to watch: every merge is just "compare the two front applicants and take the higher score."
- **Extra memory is not a concern.** Merge Sort needs a temporary merge area (O(n) extra space), which is tiny for a shortlist of at most 30 applicants.

**Assumptions and preconditions (and how the app checks them)**

| Precondition | How the app enforces it |
|---|---|
| The list does **not** need to be in any order beforehand | Merge Sort works on any order. The examples include already-ranked and reverse-ranked lists to show this. |
| Every applicant has a name and valid numbers | Each row is validated before sorting: GPA 0-4.3, essay 0-100, volunteer hours 0-10,000, name present and at most 40 characters. Every problem is listed by row number, and ranking is blocked until the problems are fixed. |
| Scores can be compared exactly | Final scores are rounded to 2 decimals, so equal scores are true ties (no floating-point noise). |
| 1 to 30 applicants | Empty tables and lists over 30 get a clear error. 30 keeps the step-by-step simulation readable. |
| Top N is a whole number of at least 1 | Otherwise an error is shown. If N is bigger than the list, the app shows everyone and explains why. |
| Ties are broken by entry order | Guaranteed by the stable merge (`>=` sends a tie to the left half, which holds the earlier applicant). |

**What the user sees during the simulation**

The screen has two panels. **Current list** (left) shows every applicant's position. **Merge area** (right) shows the new sorted group being built. Every row has a text tag as well as a colour, so it doesn't rely on colour alone.

| Highlight | Tag | Meaning |
|---|---|---|
| Blue | LEFT HALF | Applicant is in the left half of the group being worked on |
| Orange | RIGHT HALF | Applicant is in the right half |
| Yellow outline | COMPARING / ✓ GOES NEXT / MOVING OVER | The two front applicants being compared (✓ marks the one with the higher score), or leftovers moving across as a block |
| Bright green | JUST ADDED | Applicant that just moved into the merge area |
| Light green | PLACED / SORTED GROUP / RANK #k | Already placed in order |
| Faded | MOVED or no tag | Already moved to the merge area, or not part of this step |
| Dashed line | ✂ split here | Exactly where a group is split into two halves |

Each step also has a plain-English sentence explaining what happened, for example *"Compare Aisha Khan (84.44) with Sofia Rossi (83.02). Aisha Khan has the higher score, so they move into the merge area next."* The user moves through the steps with **Back / Next**, a **step slider**, **Skip to end**, or **Play** (automatic animation, with Pause).

---

## Demo

Screenshots and GIF were captured from a test run of the app.

**Stepping through Merge Sort (GIF):**

![Demo of the simulation stepping through Merge Sort](screenshots/demo.gif)

| Entering applicants | Splitting a group |
|---|---|
| ![Input section](screenshots/01_input.png) | ![Split step](screenshots/03_split_step.png) |
| **Comparing during the final merge** | **Results with Top 3 explained** |
| ![Compare step](screenshots/02_compare_step.png) | ![Results](screenshots/04_results.png) |
| **Helpful error messages** | **Tie at the shortlist cut-off** |
| ![Errors](screenshots/05_error_messages.png) | ![Ties](screenshots/06_ties_cutoff.png) |

---

## Problem Breakdown & Computational Thinking

### The scoring rule (my design decision)

**Final score (out of 100) = 50% GPA + 30% essay + 20% volunteering**

| Input | Valid range | Converted to a 0-100 scale | Weight |
|---|---|---|---|
| GPA | 0 to 4.3 (Queen's scale) | GPA / 4.3 × 100 | 50% |
| Essay score | 0 to 100 | as entered | 30% |
| Volunteer hours | 0 or more | hours, capped at 100 | 20% |

**Why:** academics count most, the essay shows fit for the scholarship, and volunteering matters but is capped so one applicant with 500 hours can't outweigh everything else.
Example: GPA 3.7, essay 85, 40 hours gives 43.02 + 25.50 + 8.00 = **76.52**.

### Decomposition: the smaller steps

1. **Read input** from the table, an example, or randomly generated applicants.
2. **Validate** every row and the Top N value, and collect all errors.
3. **Score** each applicant with the 50/30/20 rule.
4. **Merge Sort:**
   - *Divide:* split the current group at its middle.
   - *Conquer:* sort the left half and the right half (recursively), down to groups of 1.
   - *Combine:* merge the two sorted halves by repeatedly comparing their front applicants.
5. **Record a snapshot** after every split, comparison, leftover move and finished merge.
6. **Display** one snapshot at a time (Back, Next, slider, Play).
7. **Explain the result:** Top N with score breakdowns, ties, a cut-off tie warning and the full ranking table.

### Pattern Recognition: what repeats

- **Splitting repeats** at every level: each group is cut in half until every group has one applicant (about log₂ n levels).
- **The merge loop repeats one pattern:** look at the front applicant of each half, compare their scores, move the higher one into the merge area, and advance that half's pointer. When one half runs out, the rest of the other half moves over unchanged.
- **The same merge pattern happens at every level,** first on pairs of single applicants, then groups of 2, then 4, and so on, until the whole list is one group.

### Abstraction: what is shown vs hidden

| Shown to the user | Hidden (not needed to understand the idea) |
|---|---|
| Which group is being worked on (positions and level) | The recursion call stack and function calls |
| Left half vs right half | Array indexes such as `lo`, `mid`, `hi`, `i`, `j` (shown as plain positions instead) |
| The two applicants being compared and who wins | The separate `order` list of indexes the code actually rearranges |
| The merge area filling up | Memory allocation for the temporary merge list |
| A plain-English sentence for every step | Floating-point details (scores are rounded to 2 decimals) |
| Final score with its 3-part breakdown | The raw formula maths, which is in a collapsible panel for anyone who wants it |

### Algorithm Design: input → processing → output

- **Input (GUI):** an editable Gradio table (Name, GPA, Volunteer hours, Essay score), an example dropdown, a random-applicant generator, and a Top N number box.
- **Processing:** validation → scoring → `merge_sort_with_steps()` returns the ranked list, a list of step snapshots, and the number of comparisons.
- **Output (GUI):** an HTML visualization of the current step (two panels, colour legend, progress bar, explanation), step controls (Back, Play/Pause, Next, Skip to end, step slider), and a results section (Top N explanation and a full ranking table).

**Data types and structures**

| Thing | Type / structure |
|---|---|
| Table input | `list` of rows, each a `list` of 4 `str` values (Gradio Dataframe, `type="array"`) |
| Applicant | `dict`: `id` (int, entry order), `name` (str), `gpa`/`hours`/`essay` (float), `gpa_pts`/`essay_pts`/`hours_pts` (float), `score` (float, 2 decimals) |
| What Merge Sort rearranges | `order`: a `list` of `int` indexes into the applicant list |
| Simulation | `steps`: a `list` of `dict` snapshots (`type`, `order`, `lo`, `mid`, `hi`, pointers, merge-area contents, depth) |
| Output | HTML string for the visualization, Markdown and a table for the results |

### Flowchart

```mermaid
flowchart TD
    A([User opens the app]) --> B["Enter applicants: table, example, or random"]
    B --> C["Choose Top N and press Rank"]
    C --> D{"Is every row valid?"}
    D -- No --> E["Show each problem by row number"]
    E --> B
    D -- Yes --> F["Calculate each final score: 50% GPA + 30% essay + 20% volunteering"]
    F --> G["Split the list in half again and again until every group has 1 applicant"]
    G --> H["Take two neighbouring sorted groups"]
    H --> I{"Left front score >= right front score?"}
    I -- Yes --> J["Move the left front applicant to the merge area"]
    I -- No --> K["Move the right front applicant to the merge area"]
    J --> L{"Is one half empty?"}
    K --> L
    L -- No --> I
    L -- Yes --> M["Move the leftovers across and copy the group back"]
    M --> N{"Is the whole list one sorted group?"}
    N -- No --> H
    N -- Yes --> O["Ranked list + every step saved as a snapshot"]
    O --> P["Simulation: Back, Next, slider, Play"]
    O --> Q["Results: Top N explained, ties, full ranking table"]
```

### Implementation notes

- The sort is written from scratch in `app.py` (section 4): `merge_sort_with_steps()`, `_merge_sort()` and `_merge()`.
- The algorithm uses **no** `sorted()`, `list.sort()`, `in`, or any library sorting function. It only uses `while` loops and index comparisons. A test (`test_no_builtin_sorting_in_algorithm`) checks the source code for these.
- `sorted()` is used **only** in `test_app.py`, to check the results.

---

## Steps to Run (local)

You need **Python 3.10 or newer** (tested on 3.13).

```bash
# 1. Download the code
git clone https://github.com/FelipeHalters/cisc121-scholarship-merge-sort.git
cd cisc121-scholarship-merge-sort

# 2. Install the dependency listed in requirements.txt (Gradio)
pip install -r requirements.txt

# 3. Start the app, then open http://localhost:7860 in your browser
python app.py

# 4. (Optional) Run the tests
python test_app.py
```

**requirements.txt**
```
gradio==6.33.0
```

**Project structure**
```
app.py            main application (scoring, validation, Merge Sort, Gradio UI)
test_app.py       automated tests (prints expected vs actual for each test)
requirements.txt  Python packages needed (Gradio)
.python-version   tells Render which Python version to use (3.13)
screenshots/      demo GIF and screenshots used in this README
```

**Data:** there is no data file. The app does not depend on one hard-coded dataset: users can type their own applicants, pick one of 6 built-in examples (typical, ties, already ranked, reverse ranked, one applicant, messy input), or generate 1-30 random applicants.

---

## Render Link

**Live app:** RENDER_LINK_HERE

> Render's free tier puts the app to sleep after 15 minutes without visitors. If the page takes a little while to load the first time, please wait a few seconds while it wakes up.

Deployment settings used on Render (Web Service, Free instance):

| Setting | Value |
|---|---|
| Build command | `pip install -r requirements.txt` |
| Start command | `python app.py` |
| Python version | 3.13 (from `.python-version`) |

The app listens on `0.0.0.0` and reads the port from Render's `PORT` environment variable (bottom of `app.py`).

---

## Testing

### Automated tests (`python test_app.py`)

`sorted()` is used here only to check the hand-written Merge Sort. Output from the last run: **23 / 23 passed**.

| # | What I tested | Expected | Actual | Result |
|---|---|---|---|---|
| 1 | Score formula: GPA 3.7, 40 h, essay 85 | 76.52 | 76.52 | ✅ Pass |
| 2 | 300 volunteer hours (cap) | 20.00 pts, same as 100 h | 20.00 pts, same as 100 h | ✅ Pass |
| 3 | Typical class (8 applicants) | Same order as `sorted()` | Same order; #1 Maya Chen | ✅ Pass |
| 4 | 500 random lists, sizes 0-30, many ties | All match `sorted()` (including tie order) | All 500 match | ✅ Pass |
| 5 | Empty list (algorithm level) | `[]`, 0 comparisons | `[]`, 0 comparisons | ✅ Pass |
| 6 | One applicant | Jordan Smith, 0 comparisons | Jordan Smith, 0 comparisons | ✅ Pass |
| 7 | Already ranked (best first) | Order unchanged | Order unchanged (7 comparisons) | ✅ Pass |
| 8 | Reverse ranked (worst first) | Order fully reversed | Order fully reversed (9 comparisons) | ✅ Pass |
| 9 | 10 applicants with identical scores | Entry order kept | Entry order kept [0..9] | ✅ Pass |
| 10 | Tied scores example (3 people at 65.00) | Priya, Sam, Grace (entry order) | Priya, Sam, Grace | ✅ Pass |
| 11 | Two applicants with the same name | Both accepted, ranked by score | Both accepted, ranked by score | ✅ Pass |
| 12 | GPA 4.8 | Error: can't be above 4.3 | "Row 1: GPA can't be above 4.3 (you entered 4.8)." | ✅ Pass |
| 13 | Volunteer hours -10 | Error: can't be below 0 | "Row 1: volunteer hours can't be below 0 (you entered -10)." | ✅ Pass |
| 14 | Essay score "great" | Error: isn't a number | "Row 1: essay score "great" isn't a number." | ✅ Pass |
| 15 | Blank name | Error: name is missing | "Row 1: name is missing." | ✅ Pass |
| 16 | GPA "nan" / hours "inf" | Error: isn't a real number | Error shown for both | ✅ Pass |
| 17 | Empty table | Error: table is empty | "The table is empty. Add at least one applicant…" | ✅ Pass |
| 18 | 31 applicants | Error: limit is 30 | "There are 31 applicants. The limit is 30…" | ✅ Pass |
| 19 | Blank row between applicants | Row ignored, 2 applicants | Row ignored, 2 applicants | ✅ Pass |
| 20 | Top N = 10 with 5 applicants / Top N = 0 / blank | Show all 5 + note / error / error | Show all 5 + note / error / error | ✅ Pass |
| 21 | Top 3 where #3 and #4 are tied | Warning about the tie at the cut-off | Warning shown | ✅ Pass |
| 22 | Algorithm source code | No `sorted()`, `.sort()` or `in` | None found | ✅ Pass |
| 23 | Simulation steps (typical class) | Every merged group sorted; final step = result | OK (39 steps, 16 comparisons) | ✅ Pass |

### Manual tests in the app (browser)

| What I tried | Expected | Actual | Result |
|---|---|---|---|
| "Messy input" example → Rank | Every problem listed by row, ranking blocked | 4 row-specific errors shown, simulation and results cleared ([screenshot](screenshots/05_error_messages.png)) | ✅ Pass |
| "Tied scores" example, Top N = 3 | Ties explained + cut-off warning | Ties listed, warning about #3/#4 shown ([screenshot](screenshots/06_ties_cutoff.png)) | ✅ Pass |
| "One applicant" example, Top N = 5 | Ranks 1 applicant, explains why only 1 is shown | "…there is only 1 applicant, so they are shown." | ✅ Pass |
| Top N = 0 | Error message | "The shortlist size (Top N) must be at least 1." | ✅ Pass |
| "Already ranked" / "Reverse ranked" examples | Correct ranking both ways | 7 and 9 comparisons, correct order both times | ✅ Pass |
| Generate 10 random applicants → Rank | Ranked correctly | Ranked with 23 comparisons, 52 steps | ✅ Pass |
| Play, then Pause | Steps advance automatically; Pause stops them | Advanced automatically; stayed on the same step after Pause | ✅ Pass |
| Play at the last step | Replays from the start | Restarted from step 1 | ✅ Pass |
| Back / Next / slider / Skip to end | Moves to the right step | Correct step shown each time | ✅ Pass |
| Name with an apostrophe (Liam O'Connor) | Displayed correctly | Displayed correctly everywhere | ✅ Pass |

---

## Author & AI Acknowledgment

**Author:** Felipe Halters

**AI Acknowledgment:** I used Claude (Anthropic) for this project at Level 4 on the AI Assessment Scale. I chose the problem (Scholarship Shortlist) and the algorithm (Merge Sort), reviewed and approved the 50/30/20 scoring rule that Claude suggested, and asked for the app to be kept simple. Claude wrote the code in `app.py` and `test_app.py`, captured the screenshots and demo GIF during its test run, and drafted this README. I set up the GitHub repository, deployed the app on Render, tested the live app, and reviewed the code and README. *[Edit this paragraph so it matches exactly what you did.]*

**Sources:**
- Gradio documentation: https://www.gradio.app/docs
- Render documentation (web services, port binding, Python version): https://render.com/docs
- CISC 121 course notes on Merge Sort and the CISC 121 Project Guidelines
