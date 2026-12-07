# TA Grading Queue Organizer: Merge Sort Visualizer

## Chosen Problem
**TA Grading Queue Organizer (Problem 1).** TAs grade assignment submissions in the order they were submitted. Submissions (`student_id`, `submitted_at`, `file_name`) keep arriving, so every time a new one is added the queue has to be re-ordered from the earliest to the latest submission time. This app keeps the queue in that order and animates how each submission moves into place.

## Chosen Algorithm: Merge Sort
**Why it fits this problem:**
- **Stable.** When two submissions have exactly the same time, merge sort keeps them in the order they arrived (it takes from the left half first on ties). For a grading queue this is the fair result, because the student who was received first stays first.
- **Predictable.** Merge sort is O(n log n) in the best, average and worst cases, so a messy queue never makes it slow, unlike quick sort's O(n²) worst case.
- **Easy to follow visually.** Its steps (split in half, then merge two sorted halves by comparing their front items) match how a person would combine two already-ordered piles of papers.

**Assumptions and preconditions:**
- Every submission must have a **valid time** in `YYYY-MM-DD HH:MM` (24-hour) format. The app checks this before adding a submission (`validate_time`) and shows a helpful error otherwise.
- Times are stored with leading zeros (for example `09:05`, never `9:5`), so comparing the time **strings** gives the same order as comparing the real times. The app re-formats every valid input to guarantee this.
- Merge sort does **not** need the input to be ordered already. Any order works.
- The queue holds at most **16** submissions so the animation stays readable. This limit is enforced with a message.
- The sort is written by hand: no `sorted()`, `.sort()` or `in` in the algorithm. `sorted()` is used only in the tests, to check the answers.

**What the user sees during the simulation:**

| Colour | Meaning |
|---|---|
| 🟦 Blue card | Waiting in the **left half** of the part being split or merged |
| 🟧 Orange card | Waiting in the **right half** |
| 🟩 Green card | Already placed in the **merged (sorted)** run |
| 🔴 Red outline (card lifted) | The two front cards that are **being compared** next |
| Faded card | Not involved in the current step |

Every step has a sentence explaining it, for example: *"Compare S2041 (14:32) with S3302 (22:58): S2041 was submitted earlier, so it goes next."* or *"Tie at 14:32: take S2041 from the LEFT half first so it stays ahead of S1450 (stable, fair order)."*

## Demo

| Sample queue loaded (unsorted) | Comparing two submissions | Tie kept in arrival order |
|---|---|---|
| ![Sample queue loaded](screenshots/01_sample_loaded.png) | ![Comparing](screenshots/02_comparing.png) | ![Tie](screenshots/03_tie_stable.png) |

| Final result | Bad time entered | Sorting an empty queue |
|---|---|---|
| ![Result](screenshots/04_sorted_result.png) | ![Bad input](screenshots/05_bad_input_error.png) | ![Empty queue](screenshots/06_empty_queue.png) |

## Problem Breakdown & Computational Thinking

### Decomposition
1. **Get the data:** load the sample queue (`data/sample_submissions.csv`), generate a random submission, or type one in.
2. **Validate the input:** student ID (letters/digits), time (`YYYY-MM-DD HH:MM`, split into numbers and range-checked, including leap years), and file name (letters, digits, `_ - .`).
3. **Merge sort the queue by `submitted_at`:**
   - Divide: split the range into a left and a right half.
   - Conquer: recursively sort each half (base case: 0 or 1 submission is already sorted).
   - Combine: merge the two sorted halves by comparing their front items.
4. **Record every step** (split, compare, copy leftovers, merged run) as a snapshot.
5. **Show the steps** in the GUI (Play, Next/Back, slider), then show the final grading order with a plain-language explanation.

### Pattern Recognition
- The same **split → sort each half → merge** pattern repeats at every level of recursion, on smaller and smaller pieces.
- Every merge repeats the same comparison: **"which front submission was earlier?"** The earlier one moves to the merged run, and the next submission from that half becomes its new front.
- When one half runs out, the rest of the other half is copied over, because it is already in order.

### Abstraction
- **Shown:** each submission as a card (position, time HH:MM, student ID, file name), which half it belongs to, the two cards being compared, the merged run growing, and a one-sentence explanation of each step.
- **Hidden:** the full date on the cards (it's in the tables), the recursion call stack, the temporary `left`/`right` list copies and index variables, and Python details. The user sees *what* moves and *why*, not memory bookkeeping.

### Algorithm Design (input → processing → output)
- **Input (GUI):** buttons (Add random, Load sample, Clear), a form for your own submission, and a checkbox to re-sort automatically when a new submission arrives.
- **Data structure:** a Python **list** of **dictionaries** `{"student_id": str, "submitted_at": str, "file_name": str}`.
- **Processing:** `merge_sort_with_steps(queue)` returns the sorted list, a list of step snapshots, and the number of comparisons.
- **Output (GUI):** coloured cards for the current step, step text, the step slider and controls, the final ordered table, and a summary (who is graded first and last, the comparison count, and which ties were kept in order).

### Flowchart
```mermaid
flowchart TD
    A([Start]) --> B[/User adds a submission, loads the sample, or presses Sort/]
    B --> C{Input valid?}
    C -- No --> D[/Show a helpful error message/] --> B
    C -- Yes --> E[Add submission to the end of the queue]
    E --> F{Queue empty?}
    F -- Yes --> D
    F -- No --> G["merge_sort(lo, hi)"]
    G --> H{"hi - lo ≤ 1?"}
    H -- Yes --> I[Already sorted: return]
    H -- No --> J[Split at mid, record a split step]
    J --> K["merge_sort(left half), then merge_sort(right half)"]
    K --> L{Both halves have items left?}
    L -- Yes --> M["Compare front times (≤ keeps ties stable), move the earlier one, record a compare step"]
    M --> L
    L -- No --> N[Copy leftover items, record a merged step]
    N --> O[/Show the steps: Play, Next/Back, slider/]
    O --> P[/Show the final grading order and summary/]
    P --> Q([End])
```

**Complexity:** O(n log n) time in every case (log n levels of splitting, n items merged per level) and O(n) extra space for the temporary halves. Re-sorting after each new submission still costs O(n log n), because merge sort is input-insensitive. This is a trade-off of using merge sort for a queue that is already almost in order.

## Steps to Run (local)
1. Install Python 3.10 or newer.
2. Clone the repository and open the folder:
   ```bash
   git clone <https://github.com/Emily440198/ta-grading-queue>
   cd ta-grading-queue
   ```
3. Install the requirements (`requirements.txt` contains `gradio`):
   ```bash
   pip install -r requirements.txt
   ```
4. Start the app and open the link it prints (http://127.0.0.1:7860):
   ```bash
   python app.py
   ```
5. (Optional) Run the tests:
   ```bash
   pip install pytest
   python -m pytest -v
   ```

## Render Link
<https://ta-grading-queue.onrender.com>


## Testing
**Automated tests** (`test_app.py`, 17 test functions, all passing). `sorted()` is used only to check results.

![All 17 tests passing](screenshots/07_tests_passing.png)

| Test | Input | Expected | Actual |
|---|---|---|---|
| Empty queue | `[]` | `[]`, 0 comparisons | ✅ Pass |
| One submission | 1 item | Unchanged, 0 comparisons | ✅ Pass |
| Typical queue | Sample CSV (8 items) | Same order as `sorted()` by time | ✅ Pass |
| Already sorted | 08:00, 09:00, 10:00 | Unchanged | ✅ Pass |
| Reversed | 10:00, 09:00, 08:00 | Reversed to 08:00, 09:00, 10:00 | ✅ Pass |
| All times equal | 3 × 14:32 | Original order kept (stable) | ✅ Pass |
| Ties split across halves | Two 14:32 submissions in different halves | Tied pair stays in arrival order | ✅ Pass |
| Different days | Dec 9 08:00 vs Dec 8 23:59 | Dec 8 first | ✅ Pass |
| Random queues, sizes 0–16 | Random times | Matches `sorted()`; nothing lost or duplicated | ✅ Pass |
| Input not modified | Sample queue | Caller's list unchanged | ✅ Pass |
| Steps are complete | Sample queue | First step = start, last = sorted result, every step shows all items | ✅ Pass |
| Bad times | `""`, `"2:30pm"`, month 13, Feb 30, `24:00`, `12/08/2026 10:00`, date with no time, 2-digit year | `ValueError` with a message | ✅ Pass |
| Leap year | Feb 29 in 2028 vs 2026 | 2028 accepted, 2026 rejected | ✅ Pass |
| Time clean-up | `"  2026-12-8 9:05 "` | `"2026-12-08 09:05"` | ✅ Pass |
| Bad ID or file name | empty, spaces, symbols, `<b>.py` | `ValueError` | ✅ Pass |
| GUI: bad time typed | `"tomorrow"` | Queue unchanged, ❌ message shown | ✅ Pass |
| GUI: valid submission added | S2 at 08:00 | Added and re-sorted to the front | ✅ Pass |

**Manual GUI tests** (see the screenshots above):

| What I tried | Expected | Actual |
|---|---|---|
| Load sample queue, Sort, Play | Animation runs to the end; final order matches times | ✅ 47 steps, 16 comparisons, correct order |
| Two submissions at 14:32 | S2041 stays ahead of S1450 | ✅ Tie message shown, order kept |
| Add a random submission with auto re-sort on | New card moves into its time slot | ✅ |
| Type `2:30pm` as the time | Clear error message, nothing added | ✅ "'2:30pm' is not a valid time…" |
| Press Sort on an empty queue | Warning instead of a crash | ✅ "The queue is empty…" |
| Add a 17th submission | Message explaining the 16-item limit | ✅ |

## Author & AI Acknowledgment
**Author:** Emily Machel, CISC 121, Fall 2026.

**AI use (Level 4, as permitted by the instructor for this project):** 

**Sources:** CISC 121 lecture slides on merge sort, [Gradio documentation](https://www.gradio.app/docs), [Render documentation](https://render.com/docs).
