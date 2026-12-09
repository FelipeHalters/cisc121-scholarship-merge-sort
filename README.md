# Scholarship Shortlist – Merge Sort Visualizer
 
**Live app:** https://cisc121-scholarship-merge-sort.onrender.com
CISC 121 Project, Fall 2026 · Felipe Halters
 
This app ranks scholarship applicants using Merge Sort and lets you watch every step, from splitting the list apart to merging it back together in order.
 
---
 
## Chosen Problem
 
I picked the **Scholarship Shortlist** problem. Each applicant has a name, GPA, volunteer hours and an essay score. The app turns those into one final score, ranks everyone from highest to lowest with Merge Sort, and shows the top N.
 
## Chosen Algorithm: Merge Sort
 
**Why it fits**
- **It's stable.** If two applicants get the same score, they stay in the order they were entered, so the earlier applicant wins the tie. That felt like the fairest tie-break for a scholarship. Quick Sort isn't stable, so ties could flip.
- **It's always O(n log n),** even when the list is already sorted or reversed. Quick Sort with a basic pivot can drop to O(n²) on a list that's already in order.
- **Split-then-merge is easy to show step by step,** which matters because the whole point is for someone to follow along.
- It needs an extra list for merging (O(n) space), but with at most 30 applicants that doesn't matter.
 
**Preconditions and assumptions**
- The list doesn't have to be in any order first. The "already ranked" and "reverse ranked" examples show this.
- Every row has to be valid before anything is sorted: a name (up to 40 characters), GPA 0–4.3, volunteer hours 0–10,000 and essay 0–100. The app checks every row, lists each problem by row number, and won't rank until they're fixed.
- There must be 1 to 30 applicants, so the simulation stays readable.
- Top N has to be a whole number of at least 1. If it's bigger than the list, the app shows everyone and says why.
- Scores are rounded to 2 decimals so equal scores count as real ties. Ties go to whoever was entered first, because the merge uses `>=` and takes from the left half on a tie.
 
**What you see during the simulation**
 
There are two panels. The **current list** is on the left, and the **merge area** on the right is where the new sorted group gets built. Each step comes with a one-line explanation (e.g. *"Compare Aisha Khan (84.44) with Sofia Rossi (83.02). Aisha Khan has the higher score, so they move into the merge area next."*). You can go Back/Next, drag the step slider, skip to the end, or press Play to animate it.
 
| Colour | Meaning |
|---|---|
| Blue / orange | Left half / right half of the group being worked on |
| Yellow outline | The two applicants being compared (✓ = higher score, goes next), or leftovers moving over |
| Bright green | Just added to the merge area |
| Light green | Already placed in order |
| Faded | Already moved, or not part of this step |
| Dashed line | Where the group gets split |
 
Every row also has a text tag (like LEFT HALF or COMPARING), so you don't have to rely on colour alone.
 
---
 
## Demo
 
The GIF and screenshots below are from a test run of the app.
 
![Stepping through Merge Sort](screenshots/demo.gif)
 
| Entering applicants | Splitting a group |
|---|---|
| ![Input](screenshots/01_input.png) | ![Split step](screenshots/03_split_step.png) |
| **Comparing in the final merge** | **Results (Top 3 explained)** |
| ![Compare step](screenshots/02_compare_step.png) | ![Results](screenshots/04_results.png) |
| **Error messages for bad input** | **Tie at the shortlist cut-off** |
| ![Errors](screenshots/05_error_messages.png) | ![Ties](screenshots/06_ties_cutoff.png) |
 
---
 
## Problem Breakdown & Computational Thinking
 
### Scoring rule
 
**Final score (out of 100) = 50% GPA + 30% essay + 20% volunteering**
- GPA is converted with GPA / 4.3 × 100 (Queen's 4.3 scale).
- Essay score is used as is (0–100).
- Volunteer hours are capped at 100.
 
Grades count the most, the essay shows fit, and volunteering counts too, but it's capped so someone with 500 hours can't outweigh everything else. For example, a 3.7 GPA, an 85 essay and 40 hours gives 43.02 + 25.50 + 8.00 = **76.52**.
 
### Decomposition
1. Get the applicants (typed into the table, an example, or randomly generated).
2. Validate every row and the Top N value.
3. Calculate each applicant's final score.
4. Merge Sort: split the group at the middle → sort each half (recursion) → merge the two halves by comparing their front applicants.
5. Save a snapshot after every split, comparison and merge.
6. Show the snapshots one at a time.
7. Show the top N with score breakdowns, any ties, and the full ranking.
 
### Pattern recognition
- Splitting repeats until every group has one applicant (about log₂ n levels).
- Every merge is the same loop: compare the two front applicants, move the higher score into the merge area, and repeat. When one side runs out, the rest of the other side just moves over.
- That same merge happens at every level: 1 + 1, then 2 + 2, then 4 + 4, until the whole list is one group.
 
### Abstraction
- **Shown:** which group is being worked on, left vs right half, the two applicants being compared and who wins, the merge area filling up, a plain-English explanation for each step, and each score's breakdown.
- **Hidden:** the recursion stack, the raw indexes (`lo`, `mid`, `hi`, `i`, `j`), which are shown as positions instead, the index list the code actually rearranges, and floating-point details. The formula maths is tucked into a collapsible panel.
 
### Algorithm design (input → processing → output)
- **Input:** an editable Gradio table, an example dropdown, a random-applicant generator and a Top N box.
- **Processing:** validate → score → `merge_sort_with_steps()`, which returns the ranked list, the list of steps and the number of comparisons.
- **Output:** an HTML picture of the current step with step controls, plus a results section with the top N explained and a full ranking table.
 
**Data types:** the table input is a list of rows, each a list of 4 strings. Each applicant is a dict (`id`, `name`, `gpa`, `hours`, `essay`, the three point values and `score`, all numbers as floats). Merge Sort rearranges `order`, a list of int indexes into the applicant list. The simulation is a list of dicts, one snapshot per step.
 
### Flowchart
 
```mermaid
flowchart TD
    A([Open the app]) --> B["Enter applicants: table, example, or random"]
    B --> C["Choose Top N and press Rank"]
    C --> D{"Is every row valid?"}
    D -- No --> E["Show each problem by row number"]
    E --> B
    D -- Yes --> F["Calculate final scores (50/30/20)"]
    F --> G["Split the list in half until every group has 1 applicant"]
    G --> H["Take two neighbouring sorted groups"]
    H --> I{"Left front score >= right front score?"}
    I -- Yes --> J["Move left front to the merge area"]
    I -- No --> K["Move right front to the merge area"]
    J --> L{"Is one half empty?"}
    K --> L
    L -- No --> I
    L -- Yes --> M["Move leftovers over and copy the group back"]
    M --> N{"Is the whole list one sorted group?"}
    N -- No --> H
    N -- Yes --> O["Ranked list + saved steps"]
    O --> P["Simulation: Back, Next, slider, Play"]
    O --> Q["Results: Top N, ties, full ranking"]
```
 
### Implementation notes
- The sort is in section 4 of `app.py` (`merge_sort_with_steps()`, `_merge_sort()`, `_merge()`).
- It doesn't use `sorted()`, `.sort()`, `in` or any library sort, only `while` loops and index comparisons. One of the tests checks the source code for this.
- `sorted()` is only used in `test_app.py`, to check the answers.
 
---
 
## Steps to Run (local)
 
You need Python 3.10 or newer (tested on 3.13).
 
```bash
git clone https://github.com/FelipeHalters/cisc121-scholarship-merge-sort.git
cd cisc121-scholarship-merge-sort
pip install -r requirements.txt
python app.py          # then open http://localhost:7860
python test_app.py     # optional: run the tests
```
 
**requirements.txt**
```
gradio==6.33.0
```
 
**Files:** `app.py` (the app), `test_app.py` (tests), `requirements.txt`, `.python-version` (tells Render to use Python 3.13), and `screenshots/`.
 
**Data:** there's no data file. You can type your own applicants, pick one of 6 built-in examples (typical, ties, already ranked, reverse ranked, one applicant, messy input), or generate 1–30 random applicants, so nothing is hard-coded to one dataset.
 
---
 
## Render Link
 
https://cisc121-scholarship-merge-sort.onrender.com
 
It's on Render's free plan, so it goes to sleep after about 15 minutes with no visitors. If it's slow to load the first time, give it up to a minute to wake up.
 
Render settings: build command `pip install -r requirements.txt`, start command `python app.py`, Python 3.13. The app listens on `0.0.0.0` and uses Render's `PORT` variable (bottom of `app.py`).
 
---
 
## Testing
 
### Automated tests (`python test_app.py`): 23 / 23 passed
 
| What I tested | Expected | Actual | Result |
|---|---|---|---|
| Score formula (3.7 GPA, 40 h, 85 essay) | 76.52 | 76.52 | ✅ |
| 300 volunteer hours | Same points as 100 h (20.00) | 20.00 | ✅ |
| Typical class of 8 | Same order as `sorted()` | Same order | ✅ |
| 500 random lists (size 0–30, lots of ties) | All match `sorted()`, including tie order | All 500 match | ✅ |
| Empty list | `[]`, 0 comparisons | `[]`, 0 comparisons | ✅ |
| One applicant | Same applicant back, 0 comparisons | Same, 0 comparisons | ✅ |
| Already sorted / reverse sorted | Unchanged / fully reversed | Unchanged (7 comparisons) / reversed (9) | ✅ |
| 10 identical scores | Entry order kept | Entry order kept | ✅ |
| Tie example (3 people at 65.00) | Priya, Sam, Grace (entry order) | Priya, Sam, Grace | ✅ |
| Duplicate names | Both accepted | Both accepted | ✅ |
| GPA 4.8 / hours −10 / essay "great" / blank name | A clear error for each | "can't be above 4.3" / "can't be below 0" / "isn't a number" / "name is missing" | ✅ |
| GPA "nan" or hours "inf" | Error | "isn't a real number" | ✅ |
| Empty table / 31 applicants | Error | "table is empty" / "limit is 30" | ✅ |
| Blank row in the middle | Ignored | Ignored | ✅ |
| Top N = 10 with 5 people / Top N = 0 | Shows all 5 with a note / error | Same | ✅ |
| #3 and #4 tied with Top N = 3 | Cut-off tie warning | Warning shown | ✅ |
| Algorithm source code | No `sorted()`, `.sort()` or `in` | None found | ✅ |
| Simulation steps | Every merged group sorted; last step = final answer | OK (39 steps, 16 comparisons) | ✅ |
 
### Manual tests on the live app
 
| What I tried | Expected | Actual | Result |
|---|---|---|---|
| "Messy input" example → Rank | Each problem listed by row, nothing ranked | 4 row-by-row errors, simulation cleared | ✅ |
| "Tied scores" example, Top N = 3 | Ties explained + cut-off warning | Both shown | ✅ |
| "One applicant", Top N = 5 | Ranks 1 person, explains why | "…there is only 1 applicant, so they are shown." | ✅ |
| Top N = 0 | Error | "The shortlist size (Top N) must be at least 1." | ✅ |
| Generate random applicants → Rank | Ranked correctly | Ranked, highest score first | ✅ |
| Play, then Pause | Steps move on their own, then stop | Worked | ✅ |
| Back / Next / slider / Skip to end | Goes to the right step | Worked | ✅ |
| Name with an apostrophe (Liam O'Connor) | Shows correctly | Shows correctly | ✅ |
 
---
 
## Author & AI Acknowledgment
 
**Author:** Felipe Halters
 
**AI use:** I used Claude (Anthropic) at Level 4 on the AI Assessment Scale. I chose the problem and Merge Sort, went with the 50/30/20 scoring rule Claude suggested after looking it over, and asked for a simpler version of the app. Claude wrote `app.py` and `test_app.py`, made the screenshots and GIF from a test run, and drafted this README. I set up the GitHub repo, deployed the app on Render, and ran the manual tests on the live app myself.
 
**Sources:** [Gradio docs](https://www.gradio.app/docs), [Render docs](https://render.com/docs), and the CISC 121 course notes and project guidelines.
 
