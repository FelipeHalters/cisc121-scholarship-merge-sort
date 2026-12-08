"""
Tests for the Scholarship Shortlist Merge Sort app.

Run with:   python test_app.py

Python's built-in sorted() is used ONLY here, to check that the hand-written
Merge Sort gives the right answer. The app itself never uses it.
"""

import inspect
import random

import app

# ---------------------------------------------------------------- helpers ----

def make_applicants(scores):
    """Build minimal applicant records with the given final scores."""
    records = []
    for k, score in enumerate(scores):
        records.append({"id": k, "name": f"A{k}", "gpa": 0, "hours": 0,
                        "essay": 0, "gpa_pts": 0, "essay_pts": 0,
                        "hours_pts": 0, "score": score})
    return records


def expected_order(applicants):
    """Correct answer: highest score first, ties in entry order (stable)."""
    return [a["id"] for a in sorted(applicants, key=lambda a: -a["score"])]


def ids(applicants):
    return [a["id"] for a in applicants]


def names(applicants):
    return [a["name"] for a in applicants]


def rank_example(name):
    applicants, errors, _ = app.parse_applicants(app.EXAMPLES[name])
    assert errors == [], errors
    ranked, steps, comparisons = app.merge_sort_with_steps(applicants)
    return applicants, ranked, steps, comparisons


# ------------------------------------------------------------ the tests ------

def test_score_formula_example():
    result = app.calculate_score(3.7, 40, 85)["score"]
    assert result == 76.52
    return ("Score formula: GPA 3.7, 40 h, essay 85", "76.52", f"{result:.2f}")


def test_volunteer_hours_are_capped():
    capped = app.calculate_score(3.0, 300, 80)
    at_cap = app.calculate_score(3.0, 100, 80)
    assert capped == at_cap and capped["hours_pts"] == 20.0
    return ("300 volunteer hours count the same as 100", "20.00 pts (same as 100 h)",
            f"{capped['hours_pts']:.2f} pts (same as 100 h)")


def test_typical_example_matches_sorted():
    applicants, ranked, _, _ = rank_example("Typical class (8 applicants)")
    assert ids(ranked) == expected_order(applicants)
    return ("Typical class (8 applicants)", "Same order as sorted()",
            "Same order as sorted(); #1 " + ranked[0]["name"])


def test_random_lists_match_sorted():
    random.seed(121)
    trials = 500
    for _ in range(trials):
        size = random.randint(0, app.MAX_APPLICANTS)
        # Few distinct values -> lots of ties, which also tests stability.
        scores = [random.choice([50.0, 60.5, 60.5, 72.25, 80.0, 99.99])
                  if random.random() < 0.5 else round(random.uniform(0, 100), 2)
                  for _ in range(size)]
        applicants = make_applicants(scores)
        ranked, _, _ = app.merge_sort_with_steps(applicants)
        assert ids(ranked) == expected_order(applicants), scores
    return (f"{trials} random lists (size 0-30, many ties)",
            "All match sorted()", f"All {trials} match sorted()")


def test_empty_list():
    ranked, steps, comparisons = app.merge_sort_with_steps([])
    assert ranked == [] and comparisons == 0
    assert [s["type"] for s in steps] == ["start", "done"]
    return ("Empty list (algorithm level)", "[] with 0 comparisons",
            f"{ranked} with {comparisons} comparisons")


def test_one_applicant():
    applicants, ranked, steps, comparisons = rank_example("One applicant")
    assert names(ranked) == ["Jordan Smith"] and comparisons == 0
    return ("One applicant", "Jordan Smith, 0 comparisons",
            f"{ranked[0]['name']}, {comparisons} comparisons")


def test_already_sorted():
    applicants, ranked, _, comparisons = rank_example("Already ranked (best first)")
    assert ids(ranked) == ids(applicants)
    return ("Already ranked (best first)", "Order unchanged",
            f"Order unchanged ({comparisons} comparisons)")


def test_reverse_sorted():
    applicants, ranked, _, comparisons = rank_example("Reverse ranked (worst first)")
    assert names(ranked) == list(reversed(names(applicants)))
    return ("Reverse ranked (worst first)", "Order fully reversed",
            f"Order fully reversed ({comparisons} comparisons)")


def test_all_scores_identical():
    applicants = make_applicants([70.0] * 10)
    ranked, _, _ = app.merge_sort_with_steps(applicants)
    assert ids(ranked) == list(range(10))
    return ("10 applicants with identical scores", "Entry order kept",
            "Entry order kept " + str(ids(ranked)))


def test_tie_example_is_stable():
    _, ranked, _, _ = rank_example("Tied scores (tests stability)")
    tied = [a["name"] for a in ranked if a["score"] == 65.0]
    assert tied == ["Priya Shah", "Sam Lee", "Grace Kim"]
    return ("Tied scores example (3 people at 65.00)",
            "Priya, Sam, Grace (entry order)", ", ".join(n.split()[0] for n in tied))


def test_duplicate_names_allowed():
    rows = [["Sam Lee", "3.0", "10", "70"], ["Sam Lee", "3.9", "50", "90"]]
    applicants, errors, _ = app.parse_applicants(rows)
    ranked, _, _ = app.merge_sort_with_steps(applicants)
    assert errors == [] and ranked[0]["gpa"] == 3.9
    return ("Two applicants with the same name", "Both accepted, ranked by score",
            "Both accepted, ranked by score")


def _first_error(rows):
    _, errors, _ = app.parse_applicants(rows)
    assert errors, "expected an error"
    return errors[0]


def test_gpa_out_of_range():
    error = _first_error([["Alex", "4.8", "20", "90"]])
    assert "can't be above 4.3" in error
    return ("GPA 4.8", "Error: can't be above 4.3", error)


def test_negative_hours():
    error = _first_error([["Taylor", "3.5", "-10", "85"]])
    assert "can't be below 0" in error
    return ("Volunteer hours -10", "Error: can't be below 0", error)


def test_non_numeric_essay():
    error = _first_error([["Riley", "3.0", "25", "great"]])
    assert "isn't a number" in error
    return ("Essay score \"great\"", "Error: isn't a number", error)


def test_missing_name():
    error = _first_error([["", "3.2", "30", "70"]])
    assert "name is missing" in error
    return ("Blank name", "Error: name is missing", error)


def test_nan_and_infinity_rejected():
    error_nan = _first_error([["Pat", "nan", "10", "70"]])
    error_inf = _first_error([["Pat", "3.0", "inf", "70"]])
    assert "isn't a real number" in error_nan and "isn't a real number" in error_inf
    return ("GPA \"nan\" / hours \"inf\"", "Error: isn't a real number",
            "Error: isn't a real number (both)")


def test_empty_table():
    error = _first_error([["", "", "", ""], ["", "", "", ""]])
    assert "table is empty" in error
    return ("Empty table", "Error: table is empty", error)


def test_too_many_applicants():
    rows = [[f"P{k}", "3.0", "10", "70"] for k in range(31)]
    _, errors, _ = app.parse_applicants(rows)
    assert any("limit is 30" in e for e in errors)
    return ("31 applicants", "Error: limit is 30", errors[-1])


def test_blank_rows_skipped():
    rows = [["Ana", "3.0", "10", "70"], ["", "", "", ""], ["Bo", "3.5", "20", "80"]]
    applicants, errors, _ = app.parse_applicants(rows)
    assert errors == [] and names(applicants) == ["Ana", "Bo"]
    return ("Blank row between applicants", "Row ignored, 2 applicants",
            f"Row ignored, {len(applicants)} applicants")


def test_top_n_rules():
    n_big, err_big, note_big = app.parse_top_n(10, 5)
    _, err_zero, _ = app.parse_top_n(0, 5)
    _, err_none, _ = app.parse_top_n(None, 5)
    assert n_big == 5 and err_big is None and "only 5" in note_big
    assert "at least 1" in err_zero and "at least 1" in err_none
    return ("Top N = 10 with 5 applicants / Top N = 0 / blank",
            "Shows all 5 + note / error / error", "Shows all 5 + note / error / error")


def test_cutoff_tie_warning():
    _, ranked, steps, comparisons = rank_example("Tied scores (tests stability)")
    text, _ = app.build_results(ranked, 3, comparisons, len(steps))
    assert "cut-off falls on a tie" in text
    return ("Top 3 where #3 and #4 are tied", "Warning about the tie at the cut-off",
            "Warning shown")


def test_no_builtin_sorting_in_algorithm():
    source = (inspect.getsource(app.merge_sort_with_steps)
              + inspect.getsource(app._merge_sort)
              + inspect.getsource(app._merge))
    code_lines = [line.split("#")[0] for line in source.splitlines()]
    code = "\n".join(code_lines)
    for banned in ["sorted(", ".sort(", " in "]:
        assert banned not in code, banned
    return ("Algorithm source code", "No sorted(), .sort() or `in`",
            "None found")


def test_step_log_is_consistent():
    applicants, ranked, steps, comparisons = rank_example("Typical class (8 applicants)")
    compare_steps = [s for s in steps if s["type"] == "compare"]
    assert len(compare_steps) == comparisons
    assert [applicants[k]["id"] for k in steps[-1]["order"]] == ids(ranked)
    for step in steps:
        if step["type"] == "merged":
            group = [applicants[k]["score"] for k in step["order"][step["lo"]:step["hi"]]]
            assert group == sorted(group, reverse=True)
    return ("Simulation steps (typical class)",
            "Every merged group sorted; final step = result",
            f"OK ({len(steps)} steps, {comparisons} comparisons)")


# ------------------------------------------------------------- runner --------

if __name__ == "__main__":
    tests = [value for key, value in list(globals().items())
             if key.startswith("test_") and callable(value)]
    passed = 0
    print(f"{'Test':<48} | {'Expected':<40} | {'Actual':<52} | Result")
    print("-" * 160)
    for test in tests:
        try:
            description, expected, actual = test()
            result = "PASS"
            passed += 1
        except AssertionError as problem:
            description, expected, actual = test.__name__, "-", f"FAILED: {problem}"
            result = "FAIL"
        print(f"{description:<48} | {expected:<40} | {actual:<52} | {result}")
    print("-" * 160)
    print(f"{passed} / {len(tests)} tests passed")
    raise SystemExit(0 if passed == len(tests) else 1)
