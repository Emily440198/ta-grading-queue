# CISC 121 Project Testing

"""
Tests for the TA Grading Queue merge sort app.
Run with:  python -m pytest -v
sorted() is used here ONLY to check answers (allowed by the project guidelines).
"""

import random

import pytest

from app import (
    load_sample_queue,
    make_submission,
    merge_sort_with_steps,
    on_add_manual,
    random_submission,
    validate_time,
)


def sub(student_id, time):
    """Short helper to build a valid submission."""
    return make_submission(student_id, time, "A2_" + student_id + ".py")


def times(queue):
    """Just the submission times, in queue order."""
    result = []
    for s in queue:
        result.append(s["submitted_at"])
    return result


def ids(queue):
    """Just the student IDs, in queue order."""
    result = []
    for s in queue:
        result.append(s["student_id"])
    return result


# merge sort correctness tests:


def test_merge_sort_empty_queue_returns_empty():
    result, steps, comparisons = merge_sort_with_steps([])
    assert result == []
    assert comparisons == 0


def test_merge_sort_single_submission_unchanged():
    q = [sub("S1", "2026-12-08 10:00")]
    result, steps, comparisons = merge_sort_with_steps(q)
    assert result == q
    assert comparisons == 0


def test_merge_sort_typical_queue_orders_by_time():
    q = load_sample_queue()
    result, steps, comparisons = merge_sort_with_steps(q)
    assert times(result) == sorted(times(q))


def test_merge_sort_already_sorted_stays_same():
    q = [
        sub("S1", "2026-12-08 08:00"),
        sub("S2", "2026-12-08 09:00"),
        sub("S3", "2026-12-08 10:00"),
    ]
    result, steps, comparisons = merge_sort_with_steps(q)
    assert ids(result) == ["S1", "S2", "S3"]


def test_merge_sort_reversed_queue_is_reversed():
    q = [
        sub("S3", "2026-12-08 10:00"),
        sub("S2", "2026-12-08 09:00"),
        sub("S1", "2026-12-08 08:00"),
    ]
    result, steps, comparisons = merge_sort_with_steps(q)
    assert ids(result) == ["S1", "S2", "S3"]


def test_merge_sort_equal_times_keeps_arrival_order():
    # All tied: a stable sort must not change the order at all.
    q = [
        sub("SA", "2026-12-08 14:32"),
        sub("SB", "2026-12-08 14:32"),
        sub("SC", "2026-12-08 14:32"),
    ]
    result, steps, comparisons = merge_sort_with_steps(q)
    assert ids(result) == ["SA", "SB", "SC"]


def test_merge_sort_ties_across_halves_stay_stable():
    q = [
        sub("S9", "2026-12-08 20:00"),
        sub("SA", "2026-12-08 14:32"),
        sub("S5", "2026-12-08 09:00"),
        sub("SB", "2026-12-08 14:32"),
    ]
    result, steps, comparisons = merge_sort_with_steps(q)
    assert ids(result) == ["S5", "SA", "SB", "S9"]


def test_merge_sort_different_days_compare_by_full_date():
    q = [sub("S1", "2026-12-09 08:00"), sub("S2", "2026-12-08 23:59")]
    result, steps, comparisons = merge_sort_with_steps(q)
    assert ids(result) == ["S2", "S1"]


def test_merge_sort_random_queues_match_sorted():
    random.seed(121)  # same "random" data every run
    for size in range(0, 17):
        q = []
        for k in range(size):
            q.append(random_submission())
        result, steps, comparisons = merge_sort_with_steps(q)
        assert times(result) == sorted(times(q))
        assert sorted(ids(result)) == sorted(ids(q))  # nothing lost or duplicated


def test_merge_sort_does_not_change_input_list():
    q = load_sample_queue()
    before = list(q)
    merge_sort_with_steps(q)
    assert q == before


def test_merge_sort_steps_end_with_sorted_queue():
    q = load_sample_queue()
    result, steps, comparisons = merge_sort_with_steps(q)
    assert steps[0]["kind"] == "start"
    assert steps[-1]["kind"] == "done"
    final_items = []
    for pair in steps[-1]["items"]:
        final_items.append(pair[0])
    assert final_items == result
    for step in steps:  # every snapshot shows every submission once
        assert len(step["items"]) == len(q)


# input validation tests:


def test_validate_time_bad_input_raises_value_error():
    bad_inputs = [
        "",
        "   ",
        "2:30pm",
        "2026-13-08 10:00",
        "2026-02-30 10:00",
        "2026-12-08 24:00",
        "12/08/2026 10:00",
        "2026-12-08",
        "26-12-08 10:00",
    ]
    for bad in bad_inputs:
        with pytest.raises(ValueError):
            validate_time(bad)


def test_validate_time_leap_year_february_29():
    assert (
        validate_time("2028-02-29 10:00") == "2028-02-29 10:00"
    )  # 2028 is a leap year
    with pytest.raises(ValueError):
        validate_time("2026-02-29 10:00")  # 2026 is not


def test_validate_time_strips_spaces_and_adds_zeros():
    assert validate_time("  2026-12-08 14:32 ") == "2026-12-08 14:32"
    assert validate_time("2026-12-8 9:05") == "2026-12-08 09:05"


def test_make_submission_bad_fields_raise_value_error():
    bad_fields = [
        ("", "a.py"),
        ("S 12", "a.py"),
        ("S1!", "a.py"),
        ("S1", ""),
        ("S1", "   "),
        ("S1", "<b>.py"),
    ]
    for student_id, file_name in bad_fields:
        with pytest.raises(ValueError):
            make_submission(student_id, "2026-12-08 10:00", file_name)


def test_add_manual_bad_time_shows_error_and_keeps_queue():
    queue = [sub("S1", "2026-12-08 10:00")]
    outputs = on_add_manual(queue, True, "S2", "tomorrow", "A2_S2.py")
    new_queue = outputs[0]
    status = outputs[4]
    assert new_queue == queue
    assert status.startswith("❌")


def test_add_manual_valid_input_adds_and_sorts():
    queue = [sub("S1", "2026-12-08 10:00")]
    outputs = on_add_manual(queue, True, "S2", "2026-12-08 08:00", "A2_S2.py")
    assert ids(outputs[0]) == ["S2", "S1"]
