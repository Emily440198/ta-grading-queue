# CISC project:

"""
Algorithm: Merge Sort

Problem 1: TA Grading Queue Organizer:

Data: a list of submissions (student_id, submitted_at, file_name). New submissions can be added.
User action: click “Add submission” (generates a new record) and keep the queue ordered by
submission time.
App output: show the ordered queue and animate how items move as the queue is re-ordered.

TAs grade assignment submissions in the order they were submitted.
New submissions keep arriving, so the queue has to be re-ordered by
submission time. This app uses MERGE SORT (with no built-in
sorting) to order the queue and lets the user go through every split,
comparison and merge.

File layout:
    1. Data and input validation
    2. Merge sort that records every step for the visualization
    3. Turning the recorded steps into HTML pictures
    4. Gradio user interface (event handlers + layout)
"""

import os  # only used to find the data file and to read Render's PORT setting
import random  # random submissions
import time  # time.sleep() for the animation speed

import gradio as gr

MAX_QUEUE_SIZE = 16  # keeps the animation readable
DATA_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "data", "sample_submissions.csv"
)
SPEEDS = {"Slow": 1.2, "Normal": 0.6, "Fast": 0.2}  # seconds per animation step
LETTERS_AND_DIGITS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
FILE_NAME_CHARACTERS = LETTERS_AND_DIGITS + "abcdefghijklmnopqrstuvwxyz_-."
DAYS_IN_MONTH = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]  # Jan to Dec

# 1. DATA AND INPUT VALIDATION:
"""
One submission is a dictionary:
{"student_id": "S2041", "submitted_at": "2026-12-08 14:32", "file_name": "A2_S2041.py"}
The queue is a list of these dictionaries.

Times are stored as text in "YYYY-MM-DD HH:MM" form with leading zeros. Because
the biggest unit (year) comes first and every part has a fixed width, comparing
two of these strings with < gives the same answer as comparing the real times
"""


def two_digits(number):
    """Return a number as text with a leading zero if needed."""
    if number < 10:
        return "0" + str(number)
    return str(number)


def only_uses(text, allowed):
    """True if every character of text appears in the string allowed."""
    for ch in text:
        if ch not in allowed:
            return False
    return True


def is_leap_year(year):
    """Leap years are divisible by 4, except centuries that are not divisible by 400."""
    if year % 400 == 0:
        return True
    if year % 100 == 0:
        return False
    return year % 4 == 0


def validate_student_id(text):
    """Return a cleaned student ID, or raise ValueError with a message.

    Rules: not empty, letters and digits only, at most 12 characters.
    """
    text = str(text).strip().upper()
    if text == "":
        raise ValueError("Student ID is empty. Enter an ID such as S1234.")
    if not only_uses(text, LETTERS_AND_DIGITS):
        raise ValueError(
            f"Student ID '{text}' can only contain letters and digits (ex: S1234)."
        )
    if len(text) > 12:
        raise ValueError("Student ID is too long (12 characters maximum).")
    return text


def validate_time(text):
    """Return a cleaned 'YYYY-MM-DD HH:MM' string, or raise ValueError.

    Steps: split the text into a date part and a clock part, split those into
    numbers, check every part is digits, then check each number is in range
    (month 1-12, a real day for that month, hour 0-23, minute 0-59).
    """
    text = str(text).strip()
    example = "Use YYYY-MM-DD HH:MM with a 24-hour clock, ex: 2026-12-08 14:32."
    if text == "":
        raise ValueError("Submission time is empty. " + example)

    parts = text.split()  # ["2026-12-08", "14:32"]
    if len(parts) != 2:
        raise ValueError(f"'{text}' is not a valid time. " + example)
    date_parts = parts[0].split("-")  # ["2026", "12", "08"]
    clock_parts = parts[1].split(":")  # ["14", "32"]
    if len(date_parts) != 3 or len(clock_parts) != 2:
        raise ValueError(f"'{text}' is not a valid time. " + example)

    for piece in date_parts + clock_parts:  # every piece must be a whole number
        if not piece.isdigit():
            raise ValueError(f"'{text}' is not a valid time. " + example)
    if len(date_parts[0]) != 4:
        raise ValueError(f"'{text}': the year must have 4 digits. " + example)

    year = int(date_parts[0])
    month = int(date_parts[1])
    day = int(date_parts[2])
    hour = int(clock_parts[0])
    minute = int(clock_parts[1])

    if month < 1 or month > 12:
        raise ValueError(f"'{text}': month must be between 1 and 12.")
    days = DAYS_IN_MONTH[month - 1]
    if month == 2 and is_leap_year(year):
        days = 29
    if day < 1 or day > days:
        raise ValueError(f"'{text}': that month only has {days} days.")
    if hour > 23 or minute > 59:
        raise ValueError(f"'{text}': hours go from 00 to 23 and minutes from 00 to 59.")

    # Rebuild the text with leading zeros so string comparison stays correct
    # ex: "2026-12-8 9:05" becomes "2026-12-08 09:05".
    return f"{year}-{two_digits(month)}-{two_digits(day)} {two_digits(hour)}:{two_digits(minute)}"


def validate_file_name(text):
    """Return a cleaned file name, or raise ValueError.

    Only letters, digits, _ - and . are allowed, so a typed name can never
    contain characters that would break the web page.
    """
    text = str(text).strip()
    if text == "":
        raise ValueError("File name is empty. Enter a name such as A2_S1234.py.")
    if len(text) > 40:
        raise ValueError("File name is too long (40 characters maximum).")
    if not only_uses(text, FILE_NAME_CHARACTERS):
        raise ValueError(
            f"File name '{text}' can only use letters, digits, _ - and . (ex: A2_S1234.py)."
        )
    return text


def make_submission(student_id, submitted_at, file_name):
    """Validate every field and build one submission dictionary."""
    return {
        "student_id": validate_student_id(student_id),
        "submitted_at": validate_time(submitted_at),
        "file_name": validate_file_name(file_name),
    }


def random_submission():
    """Generate a realistic random submission on the due date (Dec 8, 2026)."""
    student_id = "S" + str(random.randint(1000, 3999))
    hour = random.randint(8, 23)
    minute = random.randint(0, 59)
    submitted_at = "2026-12-08 " + two_digits(hour) + ":" + two_digits(minute)
    return make_submission(student_id, submitted_at, "A2_" + student_id + ".py")


def load_sample_queue(path=DATA_FILE):
    """Read the sample queue from data/sample_submissions.csv (validated row by row).

    Each line looks like:  S2041,2026-12-08 14:32,A2_S2041.py
    The first line is a header and is skipped.
    """
    queue = []
    with open(path) as f:
        lines = f.readlines()
    for line in lines[1:]:  # skip the header line
        line = line.strip()
        if line == "":  # ignore blank lines
            continue
        fields = line.split(",")
        if len(fields) != 3:
            raise ValueError(f"Bad line in sample file: '{line}' (expected 3 values).")
        queue.append(make_submission(fields[0], fields[1], fields[2]))
    return queue


# 2. MERGE SORT THAT RECORDS EVERY STEP

# Decomposition of merge sort:
#   - Divide:  split the range [lo, hi) into a left half and a right half
#   - Conquer: recursively sort each half (a range of 0 or 1 item is already sorted)
#   - Combine: merge the two sorted halves by repeatedly comparing their front items

# While sorting, we save "snapshots" (steps) that the GUI replays. A snapshot is
# a list of (submission, role) pairs for the WHOLE queue, plus a message.
# Roles tell the picture how to colour each card:
#   "idle"   - outside the part currently being worked on
#   "left"   - waiting in the left half
#   "right"  - waiting in the right half
#   "merged" - already placed into the merged (sorted) run
#   "done"   - final sorted queue


def comes_before(a, b):
    """True if submission a should be graded before (or tied with) submission b.

    Using <= (not <) means that when two times are EQUAL we take the one from the
    LEFT half first. The left half holds items that were earlier in the queue,
    so tied submissions keep their original order: merge sort is STABLE.
    """
    return a["submitted_at"] <= b["submitted_at"]


def merge_sort_with_steps(queue):
    """Sort a queue of submissions by time using merge sort.

    Args:
        queue (list[dict]): submissions in any order (not modified).
    Returns:
        (sorted_queue, steps, comparisons)
        sorted_queue (list[dict]): a new list ordered from earliest to latest.
        steps (list[dict]): snapshots to replay in the GUI.
        comparisons (int): how many time comparisons merge sort made.
    """
    work = list(queue)  # copy so the caller's list is not changed
    steps = []
    counter = {"comparisons": 0}  # dictionary so the helpers can update it

    _record(
        steps,
        work,
        None,
        "start",
        f"Start: {len(work)} submission(s) in the order they arrived. "
        "Merge sort will split the queue into halves, then merge them back in time order.",
    )
    _merge_sort(work, 0, len(work), steps, counter)
    _record(
        steps,
        work,
        None,
        "done",
        f"Done! The queue is ordered from earliest to latest submission "
        f"using {counter['comparisons']} comparison(s).",
    )
    return work, steps, counter["comparisons"]


def _merge_sort(work, lo, hi, steps, counter):
    """Recursively sort work[lo:hi] in place (positions lo up to, not including, hi)."""
    if hi - lo <= 1:  # base case: 0 or 1 item is already sorted
        return
    mid = (lo + hi) // 2  # divide: find the middle

    roles = _roles_for_range(len(work), lo, mid, hi)
    _record(
        steps,
        work,
        roles,
        "split",
        f"Split positions {lo + 1}–{hi} into a left half ({lo + 1}–{mid}) "
        f"and a right half ({mid + 1}–{hi}).",
    )

    _merge_sort(work, lo, mid, steps, counter)  # conquer: sort the left half
    _merge_sort(work, mid, hi, steps, counter)  # conquer: sort the right half
    _merge(work, lo, mid, hi, steps, counter)  # combine: merge the two sorted halves


def _merge(work, lo, mid, hi, steps, counter):
    """Merge the sorted runs work[lo:mid] and work[mid:hi] back into work[lo:hi]."""
    left = work[lo:mid]  # copy of the sorted left half
    right = work[mid:hi]  # copy of the sorted right half
    merged = []  # the new sorted run, built front to back
    i = 0  # index of the next unplaced item in left
    j = 0  # index of the next unplaced item in right

    _record_merge(
        steps,
        work,
        lo,
        hi,
        merged,
        left,
        i,
        right,
        j,
        "merge",
        f"Merge the left half and right half of positions {lo + 1}–{hi}. "
        "Both halves are already in time order.",
    )

    # Repeatedly compare the FRONT item of each half and take the earlier one.
    while i < len(left) and j < len(right):
        a = left[i]
        b = right[j]
        counter["comparisons"] += 1
        if comes_before(a, b):
            merged.append(a)
            i += 1
            if a["submitted_at"] == b["submitted_at"]:
                why = (
                    f"Tie at {_clock(a)}: take {a['student_id']} from the LEFT half first "
                    f"so it stays ahead of {b['student_id']} (stable, fair order)."
                )
            else:
                why = (
                    f"Compare {a['student_id']} ({_clock(a)}) with {b['student_id']} ({_clock(b)}): "
                    f"{a['student_id']} was submitted earlier, so it goes next."
                )
        else:
            merged.append(b)
            j += 1
            why = (
                f"Compare {a['student_id']} ({_clock(a)}) with {b['student_id']} ({_clock(b)}): "
                f"{b['student_id']} was submitted earlier, so it goes next."
            )
        _record_merge(steps, work, lo, hi, merged, left, i, right, j, "compare", why)

    # One half is empty, so whatever is left in the other half is already in order.
    while i < len(left):
        merged.append(left[i])
        i += 1
        _record_merge(
            steps,
            work,
            lo,
            hi,
            merged,
            left,
            i,
            right,
            j,
            "copy",
            f"Right half is empty: move {merged[-1]['student_id']} straight to the end.",
        )
    while j < len(right):
        merged.append(right[j])
        j += 1
        _record_merge(
            steps,
            work,
            lo,
            hi,
            merged,
            left,
            i,
            right,
            j,
            "copy",
            f"Left half is empty: move {merged[-1]['student_id']} straight to the end.",
        )

    # Write the merged run back into the working queue.
    k = 0
    while k < len(merged):
        work[lo + k] = merged[k]
        k += 1

    roles = ["idle"] * len(work)
    k = lo
    while k < hi:
        roles[k] = "merged"
        k += 1
    _record(
        steps,
        work,
        roles,
        "merged",
        f"Positions {lo + 1}–{hi} are now merged into one sorted run.",
    )


def _roles_for_range(n, lo, mid, hi):
    """Roles for a split: left half, right half, everything else idle."""
    roles = ["idle"] * n
    k = lo
    while k < hi:
        if k < mid:
            roles[k] = "left"
        else:
            roles[k] = "right"
        k += 1
    return roles


def _record(steps, work, roles, kind, message, compare=None):
    """Save one snapshot of the whole queue."""
    if roles is None:
        if kind == "done":
            roles = ["done"] * len(work)
        else:
            roles = ["idle"] * len(work)
    items = []
    k = 0
    while k < len(work):
        items.append((work[k], roles[k]))
        k += 1
    steps.append({"items": items, "kind": kind, "message": message, "compare": compare})


def _record_merge(steps, work, lo, hi, merged, left, i, right, j, kind, message):
    """Snapshot during a merge: the active range is shown as
    [already merged] + [left items still waiting] + [right items still waiting],
    so every card is always visible exactly once and the user can watch it move."""
    view = work[:lo] + merged + left[i:] + right[j:] + work[hi:]
    roles = ["idle"] * len(work)
    k = lo
    while k < hi:
        offset = k - lo
        if offset < len(merged):
            roles[k] = "merged"
        elif offset < len(merged) + (len(left) - i):
            roles[k] = "left"
        else:
            roles[k] = "right"
        k += 1
    # The two cards that will be compared next (front of each half), if both exist.
    compare = None
    if i < len(left) and j < len(right):
        compare = (lo + len(merged), lo + len(merged) + (len(left) - i))
    _record(steps, view, roles, kind, message, compare)


def _clock(sub):
    """Just the HH:MM part of a submission time, for short messages."""
    return sub["submitted_at"][11:]


# 3. TURNING A STEP INTO A PICTURE (HTML)
# Second half of code is AI heavy with lots more help

CSS = """
.tq-board{display:flex;flex-wrap:wrap;gap:10px;padding:6px 0}
.tq-card{width:118px;border-radius:10px;padding:8px 10px;border:2px solid #c9ced8;
         background:#f4f5f8;color:#1c2230;font-family:system-ui,sans-serif;transition:all .25s}
.tq-card .pos{font-size:12px;color:#5d6576}
.tq-card .time{font-size:20px;font-weight:700;line-height:1.2}
.tq-card .sid{font-size:14px;font-weight:600}
.tq-card .file{font-size:11px;color:#5d6576;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.tq-idle{opacity:.45}
.tq-left{background:#e3eeff;border-color:#2f6fd6}
.tq-right{background:#fff0e0;border-color:#d97a16}
.tq-merged{background:#e3f6ea;border-color:#2e9a5a}
.tq-done{background:#e3f6ea;border-color:#2e9a5a}
.tq-compare{box-shadow:0 0 0 4px #b3261e;transform:translateY(-4px)}
.tq-legend{display:flex;flex-wrap:wrap;gap:14px;font-size:13px;margin-top:6px}
.tq-legend span{display:inline-flex;align-items:center;gap:6px}
.tq-sw{width:16px;height:16px;border-radius:4px;border:2px solid;display:inline-block}
.tq-empty{padding:18px;border:2px dashed #c9ced8;border-radius:10px;color:#5d6576;text-align:center}
"""

LEGEND = """
<div class="tq-legend">
  <span><i class="tq-sw" style="background:#e3eeff;border-color:#2f6fd6"></i>Left half (waiting)</span>
  <span><i class="tq-sw" style="background:#fff0e0;border-color:#d97a16"></i>Right half (waiting)</span>
  <span><i class="tq-sw" style="background:#e3f6ea;border-color:#2e9a5a"></i>Merged / sorted</span>
  <span><i class="tq-sw" style="background:#f4f5f8;border-color:#b3261e;box-shadow:0 0 0 2px #b3261e"></i>Being compared</span>
  <span><i class="tq-sw" style="background:#f4f5f8;border-color:#c9ced8;opacity:.5"></i>Not involved in this step</span>
</div>
"""


def render_step(step):
    """Draw one recorded step as a row of submission cards."""
    if step is None or len(step["items"]) == 0:
        return '<div class="tq-empty">The queue is empty. Add a submission or load the sample queue.</div>'
    compare = step["compare"]
    cards = []
    k = 0
    while k < len(step["items"]):
        sub, role = step["items"][k]
        classes = f"tq-card tq-{role}"
        if compare is not None and (k == compare[0] or k == compare[1]):
            classes += " tq-compare"
        cards.append(
            f'<div class="{classes}">'
            f'<div class="pos">#{k + 1}</div>'
            f'<div class="time">{_clock(sub)}</div>'
            f'<div class="sid">{sub["student_id"]}</div>'
            f'<div class="file" title="{sub["file_name"]}">{sub["file_name"]}</div>'
            f"</div>"
        )
        k += 1
    return '<div class="tq-board">' + "".join(cards) + "</div>"


def queue_rows(queue):
    """Rows for a Gradio table: position, student, time, file."""
    rows = []
    k = 0
    while k < len(queue):
        s = queue[k]
        rows.append([k + 1, s["student_id"], s["submitted_at"], s["file_name"]])
        k += 1
    return rows


def explain_result(sorted_queue, comparisons):
    """A plain-language summary of the sorted queue for the user."""
    if len(sorted_queue) == 0:
        return "Nothing to grade yet: the queue is empty."
    first, last = sorted_queue[0], sorted_queue[-1]
    ties = []
    k = 1
    while k < len(sorted_queue):
        if sorted_queue[k]["submitted_at"] == sorted_queue[k - 1]["submitted_at"]:
            ties.append(
                f"{sorted_queue[k - 1]['student_id']} and {sorted_queue[k]['student_id']} "
                f"({sorted_queue[k]['submitted_at']})"
            )
        k += 1
    text = (
        f"**Grade in this order (earliest first).** {first['student_id']} is graded first "
        f"(submitted {first['submitted_at']}), and {last['student_id']} is graded last "
        f"(submitted {last['submitted_at']}). Merge sort made **{comparisons} comparisons** "
        f"for {len(sorted_queue)} submission(s)."
    )
    if len(ties) > 0:
        text += (
            " Submissions with the same time kept their original order because merge sort is "
            "stable: " + "; ".join(ties) + "."
        )
    return text


# 4. GRADIO USER INTERFACE

# The app keeps three pieces of state:
# queue_state - the current list of submissions
# steps_state - the recorded merge sort steps (empty until Sort is pressed)
# idx_state   - which step is on screen

TABLE_HEADERS = ["#", "Student ID", "Submitted at", "File"]


def _step_text(steps, idx):
    if len(steps) == 0:
        return "Press **Sort queue with Merge Sort** to see the steps."
    return f"**Step {idx + 1} of {len(steps)}.** {steps[idx]['message']}"


def _show(queue, steps, idx, status, result_md="", result_rows=None):
    """Build every output in one place so all handlers stay consistent."""
    if len(steps) > 0:
        picture = render_step(steps[idx])
    elif len(queue) > 0:
        # Not sorted yet: show the queue as plain cards in arrival order.
        items = []
        for sub in queue:
            items.append((sub, "idle"))
        picture = render_step({"items": items, "compare": None})
    else:
        picture = render_step(None)
    # The slider counts steps from 1 (what the user sees); idx counts from 0.
    slider = gr.Slider(
        minimum=1,
        maximum=max(len(steps), 2),
        step=1,
        value=idx + 1,
        interactive=len(steps) > 1,
        label="Step",
    )
    if result_rows is None:
        result_rows = []
    return (
        queue,
        steps,
        idx,
        queue_rows(queue),
        status,
        picture,
        _step_text(steps, idx),
        slider,
        result_rows,
        result_md,
    )


def _sort_and_show(queue, status):
    """Run merge sort on the queue, keep the sorted order as the new queue."""
    if len(queue) == 0:
        return _show(
            queue,
            [],
            0,
            "⚠️ The queue is empty. Add a submission or load the sample queue first.",
        )
    sorted_queue, steps, comparisons = merge_sort_with_steps(queue)
    return _show(
        sorted_queue,
        steps,
        0,
        status,
        explain_result(sorted_queue, comparisons),
        queue_rows(sorted_queue),
    )


def on_add_random(queue, auto_sort):
    if len(queue) >= MAX_QUEUE_SIZE:
        return _show(
            queue,
            [],
            0,
            f"⚠️ The queue is full ({MAX_QUEUE_SIZE} submissions max, so the animation stays readable). "
            "Clear the queue or sort the current one.",
        )
    new = random_submission()
    queue = queue + [new]
    status = f"✅ Added {new['student_id']} (submitted {new['submitted_at']}) to the end of the queue."
    if auto_sort:
        return _sort_and_show(queue, status + " Re-sorting with merge sort…")
    return _show(queue, [], 0, status + " Press Sort to put it in order.")


def on_add_manual(queue, auto_sort, student_id, submitted_at, file_name):
    if len(queue) >= MAX_QUEUE_SIZE:
        return _show(
            queue,
            [],
            0,
            f"⚠️ The queue is full ({MAX_QUEUE_SIZE} submissions max). Clear it first.",
        )
    try:
        new = make_submission(student_id, submitted_at, file_name)
    except ValueError as err:  # bad input: explain what to fix
        return _show(queue, [], 0, f"❌ {err}")
    queue = queue + [new]
    status = f"✅ Added {new['student_id']} (submitted {new['submitted_at']})."
    if auto_sort:
        return _sort_and_show(queue, status + " Re-sorting with merge sort…")
    return _show(queue, [], 0, status + " Press Sort to put it in order.")


def on_load_sample(queue, auto_sort):
    try:
        queue = load_sample_queue()
    except (OSError, ValueError) as err:
        return _show(queue, [], 0, f"❌ Could not load the sample file: {err}")
    return _show(
        queue,
        [],
        0,
        f"✅ Loaded {len(queue)} sample submissions in the order they arrived "
        "(not sorted yet). Press Sort to order them.",
    )


def on_clear(queue):
    return _show([], [], 0, "🧹 Queue cleared.")


def on_sort(queue):
    return _sort_and_show(
        queue, "🔀 Sorted with merge sort. Use Next/Back or Play to watch each step."
    )


def on_move(steps, idx, delta):
    """Shared logic for Back / Next buttons."""
    if len(steps) == 0:
        return idx, render_step(None), _step_text(steps, 0), gr.Slider(value=1)
    idx = max(0, min(len(steps) - 1, idx + delta))
    return (
        idx,
        render_step(steps[idx]),
        _step_text(steps, idx),
        gr.Slider(value=idx + 1),
    )


def on_slider(steps, value):
    if len(steps) == 0:
        return 0, render_step(None), _step_text(steps, 0)
    idx = max(0, min(len(steps) - 1, int(value) - 1))  # slider is 1-based
    return idx, render_step(steps[idx]), _step_text(steps, idx)


def on_play(steps, idx, speed):
    """Animate from the current step to the end.

    Note: this uses `yield` instead of `return`. A function with `yield` is a
    "generator": Gradio runs it, and every time it reaches `yield` it updates
    the screen with those values, then continues the loop. That is how the
    animation shows one step at a time. (Not from the lectures; needed for Gradio.)
    """
    if len(steps) == 0:
        yield idx, render_step(
            None
        ), "Press **Sort queue with Merge Sort** first.", gr.Slider(value=1)
        return
    if idx >= len(steps) - 1:  # at the end already: replay from the start
        idx = 0
    delay = SPEEDS.get(speed, 0.6)
    while idx < len(steps):
        yield idx, render_step(steps[idx]), _step_text(steps, idx), gr.Slider(
            value=idx + 1
        )
        time.sleep(delay)
        idx += 1


INTRO = f"""
# 📥 TA Grading Queue Organizer: Merge Sort Visualizer
TAs grade submissions **in the order they were submitted**. New submissions keep arriving, so the queue must be
re-ordered by submission time. This app re-orders it with **merge sort** and shows every split, comparison and merge.

**How to use it:** 1) Load the sample queue or add submissions (random or your own). 2) Press **Sort queue with Merge Sort**.
3) Press **▶ Play** to animate, or step with **Next / Back** or the slider. Times use `YYYY-MM-DD HH:MM` (24-hour clock).
The queue holds up to {MAX_QUEUE_SIZE} submissions so the animation stays readable.
"""


def build_app():
    """Lay out the Gradio page and connect each button to its handler.

    gr.State holds values between button clicks (like variables that live on the page).
    button.click(function, inputs, outputs) means: when clicked, call function with the
    current values of inputs, and put what it returns into outputs.
    """
    with gr.Blocks(title="TA Grading Queue – Merge Sort") as demo:
        gr.Markdown(INTRO)
        queue_state = gr.State([])
        steps_state = gr.State([])
        idx_state = gr.State(0)

        with gr.Row():
            with gr.Column(scale=1):
                gr.Markdown("### 1. Build the queue")
                add_random_btn = gr.Button(
                    "➕ Add submission (random)", variant="secondary"
                )
                with gr.Accordion("Add your own submission", open=False):
                    sid_box = gr.Textbox(label="Student ID", placeholder="S1234")
                    time_box = gr.Textbox(
                        label="Submitted at (YYYY-MM-DD HH:MM)",
                        placeholder="2026-12-08 14:32",
                    )
                    file_box = gr.Textbox(label="File name", placeholder="A2_S1234.py")
                    add_manual_btn = gr.Button("Add this submission")
                with gr.Row():
                    sample_btn = gr.Button("📂 Load sample queue")
                    clear_btn = gr.Button("🧹 Clear queue")
                auto_sort = gr.Checkbox(
                    value=True, label="Re-sort automatically when a submission is added"
                )
                status = gr.Markdown(
                    "Start by loading the sample queue or adding a submission."
                )
            with gr.Column(scale=2):
                gr.Markdown("### Current queue")
                queue_table = gr.Dataframe(
                    headers=TABLE_HEADERS, value=[], interactive=False, wrap=True
                )
                sort_btn = gr.Button("🔀 Sort queue with Merge Sort", variant="primary")

        gr.Markdown("### 2. Watch merge sort step by step")
        step_text = gr.Markdown(_step_text([], 0))
        picture = gr.HTML(render_step(None))
        gr.HTML(LEGEND)
        with gr.Row():
            back_btn = gr.Button("◀ Back")
            next_btn = gr.Button("Next ▶")
            play_btn = gr.Button("▶ Play", variant="primary")
            speed = gr.Radio(
                list(SPEEDS.keys()), value="Normal", label="Animation speed"
            )
        slider = gr.Slider(
            minimum=1, maximum=2, step=1, value=1, label="Step", interactive=False
        )

        gr.Markdown("### 3. Result: the order to grade in")
        result_md = gr.Markdown("")
        result_table = gr.Dataframe(
            headers=TABLE_HEADERS, value=[], interactive=False, wrap=True
        )

        all_outputs = [
            queue_state,
            steps_state,
            idx_state,
            queue_table,
            status,
            picture,
            step_text,
            slider,
            result_table,
            result_md,
        ]

        add_random_btn.click(on_add_random, [queue_state, auto_sort], all_outputs)
        add_manual_btn.click(
            on_add_manual,
            [queue_state, auto_sort, sid_box, time_box, file_box],
            all_outputs,
        )
        sample_btn.click(on_load_sample, [queue_state, auto_sort], all_outputs)
        clear_btn.click(on_clear, [queue_state], all_outputs)
        sort_btn.click(on_sort, [queue_state], all_outputs)

        move_outputs = [idx_state, picture, step_text, slider]
        back_btn.click(
            lambda s, i: on_move(s, i, -1), [steps_state, idx_state], move_outputs
        )
        next_btn.click(
            lambda s, i: on_move(s, i, +1), [steps_state, idx_state], move_outputs
        )
        slider.release(
            on_slider, [steps_state, slider], [idx_state, picture, step_text]
        )
        play_btn.click(on_play, [steps_state, idx_state, speed], move_outputs)
    return demo


if __name__ == "__main__":
    # Render tells the app which port to use through the PORT environment variable
    # (os.environ is a dictionary of those settings); 7860 is the local default.
    build_app().launch(
        server_name="0.0.0.0", server_port=int(os.environ.get("PORT", 7860)), css=CSS
    )
