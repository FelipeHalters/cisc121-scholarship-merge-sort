"""
Scholarship Shortlist - Merge Sort Visualizer
CISC 121 Project (Queen's University, Fall 2026)
Author: Felipe Halters

What this app does
1. Takes a list of scholarship applicants (name, GPA, volunteer hours, essay score).
2. Gives each applicant a final score out of 100:
       final = 50% GPA + 30% essay + 20% volunteering (hours capped at 100)
3. Ranks the applicants from highest to lowest score with a Merge Sort written
   from scratch (no sorted(), list.sort() or `in` inside the algorithm).
4. Saves every split, comparison and merge as a "step", so the user can watch
   the algorithm in a Gradio interface, then shows the Top N shortlist.
"""

import html
import math
import os
import random

import gradio as gr


# =============================================================================
# 1. SETTINGS (the scoring rule lives here so it is easy to find and change)
# =============================================================================

MAX_GPA = 4.3            # Queen's GPA scale
MAX_ESSAY = 100          # essay is marked out of 100
HOURS_CAP = 100          # volunteer hours above this count the same as 100
MAX_HOURS_INPUT = 10000  # anything above this is almost certainly a typo

WEIGHT_GPA = 0.50
WEIGHT_ESSAY = 0.30
WEIGHT_HOURS = 0.20

MAX_APPLICANTS = 30      # keeps the step-by-step simulation readable
MAX_NAME_LENGTH = 40
PLAY_SPEED = 0.9         # seconds per step when "Play" is pressed

TABLE_HEADERS = ["Name", "GPA (0-4.3)", "Volunteer hours", "Essay score (0-100)"]
RESULT_HEADERS = ["Rank", "Name", "GPA", "Volunteer hrs", "Essay",
                  "GPA pts (50%)", "Essay pts (30%)", "Volunteer pts (20%)",
                  "Final score", "Shortlisted?"]


# =============================================================================
# 2. SCORING
# =============================================================================

def calculate_score(gpa, hours, essay):
    """Turn one applicant's inputs into points and a final score out of 100.

    Each part is put on a 0-100 scale, then multiplied by its weight:
      GPA:          gpa / 4.3 * 100   -> 50%
      Essay:        essay (0-100)     -> 30%
      Volunteering: min(hours, 100)   -> 20%
    """
    if hours > HOURS_CAP:
        hours = HOURS_CAP

    gpa_points = (gpa / MAX_GPA) * 100 * WEIGHT_GPA
    essay_points = (essay / MAX_ESSAY) * 100 * WEIGHT_ESSAY
    hours_points = (hours / HOURS_CAP) * 100 * WEIGHT_HOURS

    return {
        "gpa_pts": round(gpa_points, 2),
        "essay_pts": round(essay_points, 2),
        "hours_pts": round(hours_points, 2),
        # Rounding to 2 decimals makes equal scores exact ties
        # (no tiny floating-point differences).
        "score": round(gpa_points + essay_points + hours_points, 2),
    }


# =============================================================================
# 3. INPUT VALIDATION
# =============================================================================

def cell_text(value):
    """Turn one table cell (None, a number or text) into clean text."""
    if value is None:
        return ""
    return str(value).strip()


def parse_number(text, label, row_number, low, high):
    """Read a number and check its range. Returns (number, error_message)."""
    if text == "":
        return None, f"Row {row_number}: {label} is missing."
    try:
        number = float(text)
    except ValueError:
        return None, f"Row {row_number}: {label} \"{text}\" isn't a number."
    if not math.isfinite(number):          # rejects "nan" and "inf"
        return None, f"Row {row_number}: {label} \"{text}\" isn't a real number."
    if number < low:
        return None, f"Row {row_number}: {label} can't be below {low:g} (you entered {text})."
    if number > high:
        return None, f"Row {row_number}: {label} can't be above {high:g} (you entered {text})."
    return number, None


def parse_applicants(rows):
    """Check every table row and build the applicant records.

    Returns (applicants, errors, notes):
      applicants - list of dicts, in the order they were entered
      errors     - problems that must be fixed before ranking
      notes      - extra information that does not block ranking
    """
    applicants, errors, capped_names = [], [], []

    for row_number, row in enumerate(rows or [], start=1):
        cells = [cell_text(value) for value in row] + ["", "", "", ""]
        name, gpa_text, hours_text, essay_text = cells[:4]

        # Skip rows that are completely empty.
        if name == "" and gpa_text == "" and hours_text == "" and essay_text == "":
            continue

        row_errors = []
        if name == "":
            row_errors.append(f"Row {row_number}: name is missing.")
        elif len(name) > MAX_NAME_LENGTH:
            row_errors.append(f"Row {row_number}: name is longer than {MAX_NAME_LENGTH} characters.")

        gpa, error = parse_number(gpa_text, "GPA", row_number, 0, MAX_GPA)
        if error:
            row_errors.append(error)
        hours, error = parse_number(hours_text, "volunteer hours", row_number, 0, MAX_HOURS_INPUT)
        if error:
            row_errors.append(error)
        essay, error = parse_number(essay_text, "essay score", row_number, 0, MAX_ESSAY)
        if error:
            row_errors.append(error)

        if row_errors:
            errors.extend(row_errors)
            continue

        if hours > HOURS_CAP:
            capped_names.append(name)
        applicant = {"id": len(applicants), "name": name,
                     "gpa": gpa, "hours": hours, "essay": essay}
        applicant.update(calculate_score(gpa, hours, essay))
        applicants.append(applicant)

    if not errors and len(applicants) == 0:
        errors.append("The table is empty. Add at least one applicant, load an "
                      "example, or generate random applicants.")
    if len(applicants) > MAX_APPLICANTS:
        errors.append(f"There are {len(applicants)} applicants. The limit is "
                      f"{MAX_APPLICANTS} so the simulation stays readable.")

    notes = []
    if capped_names:
        notes.append("Volunteer hours above 100 count as 100 for: " + ", ".join(capped_names) + ".")
    return applicants, errors, notes


def parse_top_n(value, applicant_count):
    """Check the shortlist size. Returns (n, error, note)."""
    if value is None:
        return None, "Enter a shortlist size (Top N) of at least 1.", None
    n = int(value)
    if n < 1:
        return None, "The shortlist size (Top N) must be at least 1.", None
    if n > applicant_count:
        if applicant_count == 1:
            note = f"You asked for the top {n}, but there is only 1 applicant, so they are shown."
        else:
            note = (f"You asked for the top {n}, but there are only {applicant_count} "
                    "applicants, so all of them are shown.")
        return applicant_count, None, note
    return n, None, None


# =============================================================================
# 4. MERGE SORT (written from scratch) + STEP RECORDING
# =============================================================================
# The sort rearranges `order`, a list of applicant indexes, instead of moving
# the applicant records themselves. After each important action it saves a
# snapshot ("step") so the GUI can replay the algorithm.
# Only while loops and index comparisons are used here: no sorted(), no .sort()
# and no `in` keyword.

def merge_sort_with_steps(applicants):
    """Rank applicants from highest to lowest score using Merge Sort.

    Returns (ranked_applicants, steps, comparison_count).
    Ties keep their original entry order because the merge is stable.
    """
    count = len(applicants)
    order = list(range(count))          # position -> applicant index
    steps = []
    counter = {"comparisons": 0}

    steps.append({"type": "start", "order": order[:]})
    _merge_sort(applicants, order, 0, count, 0, steps, counter)
    steps.append({"type": "done", "order": order[:], "comparisons": counter["comparisons"]})

    ranked = []
    position = 0
    while position < count:
        ranked.append(applicants[order[position]])
        position += 1
    return ranked, steps, counter["comparisons"]


def _merge_sort(applicants, order, lo, hi, depth, steps, counter):
    """Recursively sort the group order[lo:hi] (hi is not included)."""
    # Base case: a group with 0 or 1 applicant is already sorted.
    if hi - lo <= 1:
        return

    # 1) DIVIDE: split the group into a left half and a right half.
    mid = (lo + hi) // 2
    steps.append({"type": "split", "order": order[:], "lo": lo, "mid": mid,
                  "hi": hi, "depth": depth})

    # 2) CONQUER: sort each half on its own (this is the recursion).
    _merge_sort(applicants, order, lo, mid, depth + 1, steps, counter)
    _merge_sort(applicants, order, mid, hi, depth + 1, steps, counter)

    # 3) COMBINE: merge the two sorted halves into one sorted group.
    _merge(applicants, order, lo, mid, hi, depth, steps, counter)


def _merge(applicants, order, lo, mid, hi, depth, steps, counter):
    """Merge two sorted halves, order[lo:mid] and order[mid:hi]."""
    merged = []   # the new sorted group being built (the "merge area")
    i = lo        # front of the left half
    j = mid       # front of the right half

    # Compare the two front applicants and take the higher score,
    # until one of the halves runs out.
    while i < mid and j < hi:
        left_score = applicants[order[i]]["score"]
        right_score = applicants[order[j]]["score"]
        counter["comparisons"] += 1

        # ">=" sends a tie to the LEFT applicant, who was entered earlier.
        # This is what makes the sort stable (ties keep their entry order).
        if left_score >= right_score:
            winner = "left"
            merged.append(order[i])
        else:
            winner = "right"
            merged.append(order[j])

        steps.append({"type": "compare", "order": order[:], "lo": lo, "mid": mid,
                      "hi": hi, "i": i, "j": j, "winner": winner,
                      "tie": left_score == right_score, "buffer": merged[:],
                      "depth": depth})
        if winner == "left":
            i += 1
        else:
            j += 1

    # One half is now empty. The other half's leftovers are already in
    # order, so they move across as a block (no more comparisons needed).
    if i < mid:
        start = i
        while i < mid:
            merged.append(order[i])
            i += 1
        steps.append({"type": "leftover", "order": order[:], "lo": lo, "mid": mid,
                      "hi": hi, "i": start, "j": j, "side": "left",
                      "buffer": merged[:], "depth": depth})
    if j < hi:
        start = j
        while j < hi:
            merged.append(order[j])
            j += 1
        steps.append({"type": "leftover", "order": order[:], "lo": lo, "mid": mid,
                      "hi": hi, "i": i, "j": start, "side": "right",
                      "buffer": merged[:], "depth": depth})

    # Copy the merged group back into the main list.
    k = 0
    while k < len(merged):
        order[lo + k] = merged[k]
        k += 1
    steps.append({"type": "merged", "order": order[:], "lo": lo, "hi": hi,
                  "depth": depth})


# =============================================================================
# 5. DRAWING ONE STEP (HTML)
# =============================================================================

STEP_LABELS = {"start": "Start", "split": "Split", "compare": "Compare",
               "leftover": "Move the rest", "merged": "Merged", "done": "Done"}


def esc(text):
    """Escape user-entered text before putting it on the page."""
    return html.escape(str(text))


def row_html(position, applicant, classes, tag):
    """One applicant row: position, name, score bar, score, status tag."""
    return (f'<div class="row {classes}">'
            f'<span class="pos">{position}</span>'
            f'<span class="name">{esc(applicant["name"])}</span>'
            f'<span class="bar"><span style="width:{applicant["score"]:.1f}%"></span></span>'
            f'<span class="score">{applicant["score"]:.2f}</span>'
            f'<span class="tag">{tag}</span></div>')


def describe_step(applicants, step):
    """A plain-English sentence explaining the step."""
    kind = step["type"]
    n = len(step["order"])

    if kind == "start":
        return (f"Starting Merge Sort on <b>{n}</b> applicant(s). Merge Sort keeps splitting "
                "the list in half until every group has one applicant, then merges the "
                "groups back together from highest to lowest score.")
    if kind == "done":
        return (f"Done! All <b>{n}</b> applicant(s) are ranked from highest to lowest "
                f"final score using <b>{step['comparisons']}</b> comparison(s).")
    if kind == "split":
        lo, mid, hi = step["lo"], step["mid"], step["hi"]
        return (f"Split positions <b>{lo + 1}-{hi}</b> into a left half (<b>{lo + 1}-{mid}</b>) "
                f"and a right half (<b>{mid + 1}-{hi}</b>). Each half gets sorted on its own "
                "before they are merged.")
    if kind == "merged":
        return (f"Positions <b>{step['lo'] + 1}-{step['hi']}</b> are now one sorted group, "
                "highest score first.")
    if kind == "leftover":
        other = "right" if step["side"] == "left" else "left"
        return (f"The {other} half is empty, so the remaining {step['side']}-half "
                "applicant(s) move over as they are. They're already in order, so no "
                "comparisons are needed.")

    # kind == "compare"
    left = applicants[step["order"][step["i"]]]
    right = applicants[step["order"][step["j"]]]
    if step["tie"]:
        return (f"<b>{esc(left['name'])}</b> and <b>{esc(right['name'])}</b> are tied at "
                f"{left['score']:.2f}. The tie goes to <b>{esc(left['name'])}</b>, who was "
                "entered first. Keeping ties in their original order is what makes Merge "
                "Sort <i>stable</i>.")
    winner, loser = (left, right) if step["winner"] == "left" else (right, left)
    return (f"Compare <b>{esc(left['name'])}</b> ({left['score']:.2f}) with "
            f"<b>{esc(right['name'])}</b> ({right['score']:.2f}). "
            f"<b>{esc(winner['name'])}</b> has the higher score, so they move into the "
            f"merge area next. {esc(loser['name'])} waits for the next comparison.")


def list_row_style(step, position):
    """Decide the colour (CSS class) and tag for one row of the current list."""
    kind = step["type"]
    lo, mid, hi = step.get("lo", 0), step.get("mid", 0), step.get("hi", 0)
    i, j = step.get("i", -1), step.get("j", -1)
    in_left = lo <= position < mid
    in_right = mid <= position < hi

    if kind == "start":
        return "", ""
    if kind == "done":
        return "sorted", f"RANK #{position + 1}"
    if kind == "merged":
        return ("sorted", "SORTED GROUP") if lo <= position < hi else ("faded", "")
    if not (in_left or in_right):
        return "faded", ""                       # not part of this step
    side = "left" if in_left else "right"
    if kind == "split":
        return side, f"{side.upper()} HALF"
    if kind == "compare" and (position == i or position == j):
        mark = "&#10003; GOES NEXT" if step["winner"] == side else "COMPARING"
        return f"{side} cmp", mark
    if kind == "leftover":
        moving = (step["side"] == "left" and in_left and position >= i) or \
                 (step["side"] == "right" and in_right and position >= j)
        if moving:
            return f"{side} cmp", "MOVING OVER"
    if (in_left and position < i) or (in_right and position < j):
        return f"{side} moved", "MOVED"          # already in the merge area
    return side, f"{side.upper()} HALF"


def render_step(applicants, steps, index):
    """Build the HTML picture for steps[index]."""
    step = steps[index]
    kind = step["type"]

    # Left panel: the whole list, coloured by what this step is doing.
    rows = []
    for position, applicant_index in enumerate(step["order"]):
        if kind == "split" and position == step["mid"]:
            rows.append('<div class="split-line">&#9986; split here</div>')
        classes, tag = list_row_style(step, position)
        rows.append(row_html(position + 1, applicants[applicant_index], classes, tag))

    # Right panel: the merge area.
    if kind == "compare" or kind == "leftover":
        buffer = step["buffer"]
        if kind == "leftover":
            moved = step["mid"] - step["i"] if step["side"] == "left" else step["hi"] - step["j"]
        else:
            moved = 1
        merge_rows = []
        for k, applicant_index in enumerate(buffer):
            is_new = k >= len(buffer) - moved
            merge_rows.append(row_html(k + 1, applicants[applicant_index],
                                       "new" if is_new else "sorted",
                                       "JUST ADDED" if is_new else "PLACED"))
        merge_title = f"Merge area: building positions {step['lo'] + 1}-{step['hi']}"
        merge_html = "".join(merge_rows)
    else:
        merge_title = "Merge area"
        merge_html = {
            "start": "Press <b>Next</b> or <b>Play</b> to begin.",
            "split": "Nothing to merge yet. Merging starts once the groups are split "
                     "down to single applicants.",
            "merged": "&#10003; The merged group was copied back into the list "
                      "(green rows on the left).",
            "done": "&#127942; See the Results section below for the shortlist.",
        }[kind]
        merge_html = f'<div class="empty">{merge_html}</div>'

    where = ""
    if kind != "start" and kind != "done":
        where = f" &middot; positions {step['lo'] + 1}-{step['hi']} &middot; level {step['depth']}"
    progress = 100 * (index + 1) / len(steps)

    return ('<div class="viz">'
            f'<div class="meta">Step {index + 1} of {len(steps)} &middot; {STEP_LABELS[kind]}{where}</div>'
            f'<div class="progress"><span style="width:{progress:.1f}%"></span></div>'
            f'<div class="msg">{describe_step(applicants, step)}</div>'
            '<div class="panels">'
            f'<div class="panel"><h4>Current list</h4>{"".join(rows)}</div>'
            f'<div class="panel"><h4>{merge_title}</h4>{merge_html}</div>'
            '</div></div>')


PLACEHOLDER_HTML = ('<div class="viz"><div class="msg">Enter applicants above and press '
                    '<b>Rank applicants</b> to start the simulation.</div></div>')

LEGEND_HTML = """
<div class="legend">
  <span class="chip c-left">Left half</span>
  <span class="chip c-right">Right half</span>
  <span class="chip c-cmp">Being compared / moving</span>
  <span class="chip c-new">Just added to merge area</span>
  <span class="chip c-sorted">Placed / sorted</span>
  <span class="chip c-faded">Not part of this step</span>
</div>
"""


# =============================================================================
# 6. RESULTS (the answer to the problem, explained to the user)
# =============================================================================

def build_results(ranked, top_n, comparisons, step_count):
    """Return (markdown explanation, table rows) for the final ranking."""
    lines = [f"### 🏆 Top {top_n} shortlist"]
    for rank, a in enumerate(ranked[:top_n], start=1):
        lines.append(f"{rank}. **{esc(a['name'])}**: **{a['score']:.2f}** points "
                     f"(GPA {a['gpa']:.2f} → {a['gpa_pts']:.2f}, essay {a['essay']:g} → "
                     f"{a['essay_pts']:.2f}, volunteering {a['hours']:g} h → {a['hours_pts']:.2f})")

    lines.append("")
    lines.append("**Why this order?** Every applicant gets one final score out of 100 "
                 "(50% GPA, 30% essay, 20% volunteering). Merge Sort ranked all "
                 f"**{len(ranked)}** applicants from highest to lowest score using "
                 f"**{comparisons}** comparison(s) over **{step_count}** steps.")

    # Explain ties: applicants with the same score sit next to each other.
    ties = {}
    for a in ranked:
        ties.setdefault(a["score"], []).append(f"**{esc(a['name'])}**")
    tie_lines = [f"- {', '.join(names)} are tied at {score:.2f}. They stay in the order "
                 "they were entered, because Merge Sort is stable."
                 for score, names in ties.items() if len(names) > 1]
    if tie_lines:
        lines += ["", "**Ties:**"] + tie_lines

    # Warn if the shortlist cut-off lands in the middle of a tie.
    if top_n < len(ranked) and ranked[top_n - 1]["score"] == ranked[top_n]["score"]:
        lines += ["", f"⚠️ The cut-off falls on a tie: **{esc(ranked[top_n - 1]['name'])}** "
                      f"(#{top_n}) and **{esc(ranked[top_n]['name'])}** (#{top_n + 1}) both "
                      f"have {ranked[top_n]['score']:.2f}. Entry order decided who made the "
                      "shortlist, so a committee may want to review this tie."]

    table = [[rank, a["name"], f"{a['gpa']:.2f}", f"{a['hours']:g}", f"{a['essay']:g}",
              f"{a['gpa_pts']:.2f}", f"{a['essay_pts']:.2f}", f"{a['hours_pts']:.2f}",
              f"{a['score']:.2f}", "Yes" if rank <= top_n else ""]
             for rank, a in enumerate(ranked, start=1)]
    return "\n".join(lines), table


# =============================================================================
# 7. EXAMPLE AND RANDOM DATA
# =============================================================================

EXAMPLES = {
    "Typical class (8 applicants)": [
        ["Maya Chen", "3.9", "85", "88"],
        ["Liam O'Connor", "3.4", "120", "75"],
        ["Aisha Khan", "4.2", "40", "92"],
        ["Noah Tremblay", "2.9", "60", "81"],
        ["Sofia Rossi", "3.7", "95", "70"],
        ["Lucas Wong", "3.1", "15", "95"],
        ["Chloe Martin", "4.0", "10", "64"],
        ["Arjun Patel", "3.6", "70", "86"],
    ],
    "Tied scores (tests stability)": [
        ["Priya Shah", "4.3", "0", "50"],
        ["Ben Carter", "3.0", "50", "80"],
        ["Sam Lee", "2.15", "50", "100"],
        ["Grace Kim", "4.3", "0", "50"],
        ["Omar Haddad", "3.5", "100", "60"],
    ],
    "Already ranked (best first)": [
        ["Hannah Lee", "4.2", "100", "95"],
        ["Marcus Bell", "3.9", "80", "90"],
        ["Zoe Turner", "3.6", "60", "82"],
        ["Daniel Park", "3.2", "40", "75"],
        ["Emily Ross", "2.8", "20", "68"],
        ["Kevin Diaz", "2.4", "5", "60"],
    ],
    "Reverse ranked (worst first)": [
        ["Kevin Diaz", "2.4", "5", "60"],
        ["Emily Ross", "2.8", "20", "68"],
        ["Daniel Park", "3.2", "40", "75"],
        ["Zoe Turner", "3.6", "60", "82"],
        ["Marcus Bell", "3.9", "80", "90"],
        ["Hannah Lee", "4.2", "100", "95"],
    ],
    "One applicant": [
        ["Jordan Smith", "3.5", "40", "80"],
    ],
    "Messy input (shows error messages)": [
        ["Alex Brown", "4.8", "20", "90"],
        ["", "3.2", "30", "70"],
        ["Taylor Green", "3.5", "-10", "85"],
        ["Riley Adams", "3.0", "25", "great"],
        ["Casey Lin", "3.6", "300", "75"],
    ],
}

FIRST_NAMES = ["Maya", "Liam", "Aisha", "Noah", "Sofia", "Lucas", "Chloe", "Arjun",
               "Emma", "Mateo", "Zara", "Owen", "Leah", "Kenji", "Ines", "Ravi", "Nora",
               "Elijah", "Amara", "Felix", "Hana", "Diego", "Isla", "Yusuf", "Clara",
               "Theo", "Mei", "Jonah", "Lina", "Gabriel", "Ava", "Samir"]
LAST_NAMES = ["Chen", "Patel", "Tremblay", "Rossi", "Khan", "Martin", "Nguyen", "Smith",
              "Garcia", "Kim", "Okafor", "Silva", "Roy", "Haddad", "Wong", "Novak",
              "Murphy", "Singh", "Dubois", "Ali", "Brown", "Costa", "Lee", "Kowalski"]


def generate_random_rows(count):
    """Make `count` random applicants with realistic values."""
    first_names = random.sample(FIRST_NAMES, int(count))
    return [[f"{first} {random.choice(LAST_NAMES)}",
             f"{random.uniform(2.0, 4.3):.2f}",
             str(random.randint(0, 150)),
             str(random.randint(45, 100))]
            for first in first_names]


# =============================================================================
# 8. WHAT HAPPENS WHEN THE USER CLICKS SOMETHING
# =============================================================================

def show_step(applicants, steps, index):
    """Return (picture, slider, index) for one step of the simulation."""
    if not steps:
        # A Gradio slider needs maximum > minimum, so the empty slider uses 1-2.
        return PLACEHOLDER_HTML, gr.Slider(minimum=1, maximum=2, value=1, interactive=False), 0
    index = max(0, min(index, len(steps) - 1))
    slider = gr.Slider(minimum=1, maximum=max(2, len(steps)), value=index + 1,
                       step=1, interactive=True)
    return render_step(applicants, steps, index), slider, index


def go_next(applicants, steps, index):
    return show_step(applicants, steps, index + 1)


def go_back(applicants, steps, index):
    return show_step(applicants, steps, index - 1)


def go_end(applicants, steps, index):
    return show_step(applicants, steps, len(steps) - 1)


def go_to(slider_value, applicants, steps):
    return show_step(applicants, steps, int(slider_value) - 1)


def toggle_play(playing, steps, index):
    """Start or pause automatic playback. Returns (timer, button, playing, index)."""
    if playing or not steps:
        return gr.Timer(active=False), gr.Button(value="▶ Play"), False, index
    if index >= len(steps) - 1:
        index = 0                      # at the end: replay from the start
    return gr.Timer(active=True), gr.Button(value="⏸ Pause"), True, index


def auto_advance(applicants, steps, index, playing):
    """Called by the timer while playing: move one step forward, stop at the end."""
    picture, slider, index = show_step(applicants, steps, index + 1 if playing else index)
    if steps and playing and index < len(steps) - 1:
        return picture, slider, index, gr.Timer(active=True), gr.Button(value="⏸ Pause"), True
    return picture, slider, index, gr.Timer(active=False), gr.Button(value="▶ Play"), False


def load_example(name):
    rows = EXAMPLES.get(name)
    if rows is None:
        return gr.skip(), ""
    return [row[:] for row in rows], f"Loaded example: **{name}**. Press **Rank applicants** to run it."


def load_random(count):
    return (generate_random_rows(count),
            f"Generated **{int(count)}** random applicants. Press **Rank applicants** to run it.")


def run_ranking(rows, top_n_value):
    """Check the input, run Merge Sort, and prepare the simulation and results."""
    stop_playing = (gr.Timer(active=False), gr.Button(value="▶ Play"), False)

    applicants, errors, notes = parse_applicants(rows)
    top_n = None
    if not errors:
        top_n, top_error, top_note = parse_top_n(top_n_value, len(applicants))
        if top_error:
            errors.append(top_error)
        elif top_note:
            notes.append(top_note)

    if errors:
        status = "### ⚠️ Please fix these before ranking:\n" + "\n".join(
            "- " + esc(error) for error in errors)
        return (status, [], [], "", []) + show_step([], [], 0) + stop_playing

    ranked, steps, comparisons = merge_sort_with_steps(applicants)
    results_md, results_table = build_results(ranked, top_n, comparisons, len(steps))
    status = (f"✅ Ranked **{len(applicants)}** applicant(s) with Merge Sort "
              f"({comparisons} comparisons, {len(steps)} steps). Step through the "
              "simulation below, or scroll down for the results.")
    for note in notes:
        status += f"\n- ℹ️ {esc(note)}"
    return ((status, applicants, steps, results_md, results_table)
            + show_step(applicants, steps, 0) + stop_playing)


# =============================================================================
# 9. THE GRADIO INTERFACE
# =============================================================================

INTRO = """
# 🎓 Scholarship Shortlist: Merge Sort Visualizer
Rank scholarship applicants by a final score and **watch Merge Sort build the ranking step by step.**

**How to use it**
1. Enter applicants in the table, or load an example, or generate random applicants.
2. Choose how many applicants to shortlist (Top N).
3. Press **Rank applicants**.
4. Step through the simulation with **Back / Next**, drag the step slider, or press **Play**.
"""

SCORE_RULES = """
| Input | Valid range | Converted to a 0-100 scale | Weight |
|---|---|---|---|
| GPA | 0 to 4.3 | GPA / 4.3 x 100 | **50%** |
| Essay score | 0 to 100 | as entered | **30%** |
| Volunteer hours | 0 or more | hours, capped at 100 | **20%** |

**Final score = 50% GPA + 30% essay + 20% volunteering**, out of 100.
Example: GPA 3.7, essay 85, 40 hours gives 43.02 + 25.50 + 8.00 = **76.52**.

**Ties:** applicants with exactly the same final score stay in the order they were entered
(Merge Sort is *stable*), so the earlier application ranks higher.
"""

HOW_TO_READ = """
**How to read the simulation:** the left panel shows the whole list and which applicants this
step is working on. The right panel is the *merge area*, where Merge Sort builds a new sorted
group by repeatedly comparing the front applicant of each half and moving the higher score across.
"""

CSS = """
.viz {font-size: 14px;}
.viz .meta {font-size: 12px; opacity: .75; margin-bottom: 6px; text-transform: uppercase; letter-spacing: .04em;}
.viz .progress {height: 6px; border-radius: 3px; background: rgba(128,128,128,.2); overflow: hidden; margin-bottom: 10px;}
.viz .progress > span {display: block; height: 100%; background: #6366f1;}
.viz .msg {padding: 12px 14px; border-radius: 10px; background: rgba(99,102,241,.10);
           border: 1px solid rgba(99,102,241,.35); margin-bottom: 12px; line-height: 1.5; font-size: 15px;}
.viz .panels {display: grid; grid-template-columns: minmax(0,1.35fr) minmax(0,1fr); gap: 14px;}
@media (max-width: 800px) {.viz .panels {grid-template-columns: 1fr;}}
.viz .panel {border: 1px solid rgba(128,128,128,.3); border-radius: 10px; padding: 10px;}
.viz .panel h4 {margin: 0 0 8px 0; font-size: 14px;}
.viz .row {display: grid; grid-template-columns: 24px minmax(0,1fr) 80px 50px 112px; align-items: center;
           gap: 8px; padding: 5px 8px; margin: 3px 0; border-radius: 6px;
           border-left: 4px solid transparent; background: rgba(128,128,128,.07);}
.viz .pos {opacity: .6;}
.viz .name {overflow: hidden; text-overflow: ellipsis; white-space: nowrap;}
.viz .bar {height: 8px; background: rgba(128,128,128,.2); border-radius: 4px; overflow: hidden;}
.viz .bar > span {display: block; height: 100%; background: #6366f1;}
.viz .score {text-align: right; font-weight: 600;}
.viz .tag {font-size: 10.5px; font-weight: 700; letter-spacing: .03em; text-align: right; opacity: .85;}
.viz .left {background: rgba(59,130,246,.15); border-left-color: #3b82f6;}
.viz .right {background: rgba(249,115,22,.15); border-left-color: #f97316;}
.viz .cmp {background: rgba(250,204,21,.40); outline: 2px solid #eab308; font-weight: 700;}
.viz .moved, .viz .faded {opacity: .35;}
.viz .sorted {background: rgba(34,197,94,.16); border-left-color: #22c55e;}
.viz .new {background: rgba(34,197,94,.38); border-left-color: #16a34a; outline: 2px solid #22c55e; font-weight: 700;}
.viz .split-line {border-top: 2px dashed rgba(128,128,128,.8); margin: 8px 0 4px; padding-top: 2px;
                  font-size: 11px; opacity: .8; text-align: center;}
.viz .empty {opacity: .7; font-style: italic; padding: 8px;}
.legend {display: flex; flex-wrap: wrap; gap: 8px; font-size: 13px; margin: 4px 0;}
.legend .chip {padding: 3px 9px; border-radius: 6px; border-left: 4px solid transparent; background: rgba(128,128,128,.07);}
.legend .c-left {background: rgba(59,130,246,.15); border-left-color: #3b82f6;}
.legend .c-right {background: rgba(249,115,22,.15); border-left-color: #f97316;}
.legend .c-cmp {background: rgba(250,204,21,.40); outline: 2px solid #eab308;}
.legend .c-new {background: rgba(34,197,94,.38); outline: 2px solid #22c55e;}
.legend .c-sorted {background: rgba(34,197,94,.16); border-left-color: #22c55e;}
.legend .c-faded {opacity: .45;}
"""

with gr.Blocks(title="Scholarship Shortlist - Merge Sort", analytics_enabled=False) as demo:
    # Values remembered between clicks
    applicants_state = gr.State([])
    steps_state = gr.State([])
    index_state = gr.State(0)
    playing_state = gr.State(False)
    timer = gr.Timer(value=PLAY_SPEED, active=False)

    gr.Markdown(INTRO)
    with gr.Accordion("How the final score is calculated", open=False):
        gr.Markdown(SCORE_RULES)

    # ---- 1. Input -----------------------------------------------------------
    gr.Markdown("## 1. Enter applicants")
    with gr.Row():
        example_choice = gr.Dropdown(choices=list(EXAMPLES), value=None,
                                     label="Load an example", scale=2)
        random_count = gr.Slider(1, MAX_APPLICANTS, value=10, step=1,
                                 label="How many random applicants?", scale=2)
        random_btn = gr.Button("🎲 Generate random applicants", scale=1)
    table = gr.Dataframe(value=[row[:] for row in EXAMPLES["Typical class (8 applicants)"]],
                         headers=TABLE_HEADERS, datatype="str", type="array",
                         row_count=8, column_count=4, interactive=True,
                         show_row_numbers=True,
                         label=f"Applicants (click a cell to edit; up to {MAX_APPLICANTS} rows)")
    with gr.Row():
        top_n_box = gr.Number(value=3, precision=0, label="Shortlist size (Top N)", scale=1)
        rank_btn = gr.Button("Rank applicants with Merge Sort ▶", variant="primary", scale=2)
    status = gr.Markdown()

    # ---- 2. Simulation ------------------------------------------------------
    gr.Markdown("## 2. Watch Merge Sort work")
    gr.Markdown(HOW_TO_READ)
    gr.HTML(LEGEND_HTML)
    viz = gr.HTML(PLACEHOLDER_HTML)
    with gr.Row():
        back_btn = gr.Button("◀ Back", size="sm")
        play_btn = gr.Button("▶ Play", size="sm", variant="primary")
        next_btn = gr.Button("Next ▶", size="sm")
        end_btn = gr.Button("Skip to end ⏭", size="sm")
    step_slider = gr.Slider(minimum=1, maximum=2, value=1, step=1, label="Step",
                            interactive=False)

    # ---- 3. Results ---------------------------------------------------------
    gr.Markdown("## 3. Results")
    results_md = gr.Markdown("Results appear here after you press **Rank applicants**.")
    results_table = gr.Dataframe(headers=RESULT_HEADERS, value=[], interactive=False,
                                 wrap=True, label="Full ranking")

    # ---- Connect buttons to functions ---------------------------------------
    step_inputs = [applicants_state, steps_state, index_state]
    step_outputs = [viz, step_slider, index_state]
    play_outputs = [timer, play_btn, playing_state]

    example_choice.input(load_example, example_choice, [table, status])
    random_btn.click(load_random, random_count, [table, status])

    rank_outputs = [status, applicants_state, steps_state, results_md, results_table] \
        + step_outputs + play_outputs
    rank_btn.click(run_ranking, [table, top_n_box], rank_outputs)
    demo.load(run_ranking, [table, top_n_box], rank_outputs)   # show a demo on page load

    next_btn.click(go_next, step_inputs, step_outputs)
    back_btn.click(go_back, step_inputs, step_outputs)
    end_btn.click(go_end, step_inputs, step_outputs)
    step_slider.input(go_to, [step_slider, applicants_state, steps_state], step_outputs)
    play_btn.click(toggle_play, [playing_state, steps_state, index_state],
                   play_outputs + [index_state])
    timer.tick(auto_advance, step_inputs + [playing_state], step_outputs + play_outputs)


if __name__ == "__main__":
    # Render gives the app a port through the PORT environment variable, and the
    # app must listen on 0.0.0.0 to be reachable online. Locally it uses 7860.
    demo.launch(server_name="0.0.0.0",
                server_port=int(os.environ.get("PORT", 7860)),
                theme=gr.themes.Soft(),
                css=CSS)
