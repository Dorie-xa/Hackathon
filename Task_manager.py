#Task Scheduler

from datetime import datetime, timedelta
import random
import time
import sys



# Generate 100k tasks + parse datetime strings

NUM_TASKS  = 100_000
START_DATE = datetime(2026, 6, 19)
DATE_RANGE = 30


def generate_raw_tasks(n: int = NUM_TASKS) -> list[dict]:
    """Produce n tasks with string deadlines (simulates a file/API/DB source)."""
    raw = []
    for i in range(n):
        deadline_date = START_DATE + timedelta(days=random.randint(0, DATE_RANGE))
        raw.append({
            "name":     f"Task_{i:06d}",
            "priority": random.randint(1, 5),
            "deadline": deadline_date.strftime("%Y-%m-%d"),   # still a string
        })
    return raw


def parse_deadlines(raw_tasks: list[dict]) -> list[dict]:
    """
    Convert each task's string deadline into a real datetime object.
    strptime format: %Y=year  %m=month  %d=day
    """
    for task in raw_tasks:
        task["deadline"] = datetime.strptime(task["deadline"], "%Y-%m-%d")
    return raw_tasks



#  Sort by priority, then deadline (custom key)


def sort_key(task: dict) -> tuple:
    """
    Returns a comparison tuple.
    Python sorts tuples element-by-element:
      1st → priority  (1 = highest, so lower number wins)
      2nd → deadline  (earliest date wins on ties)
    Constraint met: named key function, NOT itemgetter.
    """
    return (task["priority"], task["deadline"])


def sort_tasks(tasks: list[dict]) -> list[dict]:
    """Sort tasks by priority then deadline. O(n log n) — Timsort."""
    return sorted(tasks, key=sort_key)


#  Filter tasks due within the next 3 days

def filter_due_within(tasks: list[dict], days: int = 3) -> list[dict]:
    """
    Return tasks whose deadline falls within `days` days from today.
    .replace(hour=0,...) normalises to midnight so string-parsed
    dates (00:00:00) compare correctly against datetime.now().
    """
    now    = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    cutoff = now + timedelta(days=days)
    return [t for t in tasks if now <= t["deadline"] <= cutoff]



#   Build dictionary index for O(1) name lookup


def build_index(tasks: list[dict]) -> dict[str, dict]:
    """
    One-time O(n) cost → every subsequent lookup is O(1).
    Maps task name → full task dict via a hash table.
    """
    return {task["name"]: task for task in tasks}


def find_task(index: dict[str, dict], name: str) -> dict | None:
    """.get() returns None on a miss — no KeyError, no loop."""
    return index.get(name)


def find_task_slow(tasks: list[dict], name: str) -> dict | None:
    """Naive O(n) loop — included only for benchmark contrast."""
    for task in tasks:
        if task["name"] == name:
            return task
    return None


#  Benchmark: sort vs loop search vs dict lookup


def measure(label: str, fn, runs: int = 1) -> tuple[float, object]:
    """Run fn() `runs` times and return (avg_seconds, last_result)."""
    start = time.perf_counter()
    result = None
    for _ in range(runs):
        result = fn()
    elapsed = (time.perf_counter() - start) / runs
    if label:
        print(f"  {label:<38} {elapsed * 1000:>10.4f} ms")
    return elapsed, result


def run_benchmark(tasks: list[dict], index: dict[str, dict]) -> None:
    target      = "Task_057382"
    SEARCH_RUNS = 1_000

    print("\n[1] Sorting 100,000 tasks  (O n log n)")
    print("-" * 55)
    sort_time, _ = measure(
        "sorted() — priority + deadline key",
        lambda: sort_tasks(tasks),
    )

    print("\n[2] Searching by name — naive loop  (O n)")
    print("-" * 55)
    slow_time, _ = measure(
        f"Linear scan for '{target}'",
        lambda: find_task_slow(tasks, target),
        runs=SEARCH_RUNS,
    )

    print("\n[3] Searching by name — dict index  (O 1)")
    print("-" * 55)
    fast_time, _ = measure(
        f"Dict lookup for '{target}'",
        lambda: find_task(index, target),
        runs=SEARCH_RUNS,
    )

    print("\n[4] Scaling test — does O(1) stay flat?")
    print("-" * 55)
    print(f"  {'Size':<12} {'Dict lookup (ms)':<22} {'Loop scan (ms)'}")
    print("  " + "-" * 50)
    for size in [1_000, 10_000, 50_000, 100_000]:
        sample       = tasks[:size]
        s_index      = build_index(sample)
        s_target     = sample[-1]["name"]
        d_time, _    = measure("", lambda: find_task(s_index, s_target), runs=500)
        l_time, _    = measure("", lambda: find_task_slow(sample, s_target), runs=500)
        print(f"  {size:<12,} {d_time*1000:<22.4f} {l_time*1000:.4f}")

    print("\n" + "=" * 55)
    print("  RESULTS SUMMARY")
    print("=" * 55)
    print(f"\n  Sort (O n log n)     : {sort_time * 1000:>10.4f} ms")
    print(f"  Loop search (O n)    : {slow_time * 1000:>10.4f} ms")
    print(f"  Dict lookup (O 1)    : {fast_time * 1000:>10.4f} ms")
    print()
    print(f"  Sort  is ~{sort_time / fast_time:>8,.0f}x  slower than dict lookup")
    print(f"  Loop  is ~{slow_time / fast_time:>8,.0f}x  slower than dict lookup")
    print()
    print("  Conclusion:")
    print("  Dict lookup stays flat — size has zero effect.")
    print("  Loop scan grows 10x every time the list grows 10x.")
    print("  Sort is unavoidable for ordering, but you pay it once.")
    print("=" * 55)


#  MAIN 


if __name__ == "__main__":
    separator = "=" * 55

    # ── Person 1: Generate + Parse ───────────────────────────
    print(separator)
    print("  PERSON 1 — Generate + Parse")
    print(separator)
    print(f"\nGenerating {NUM_TASKS:,} raw tasks...")
    raw   = generate_raw_tasks(NUM_TASKS)
    print(f"Sample before parsing : {raw[0]}")
    print(f"  deadline type       : {type(raw[0]['deadline']).__name__}")

    tasks = parse_deadlines(raw)
    print(f"\nSample after parsing  : {tasks[0]['name']} | "
          f"priority={tasks[0]['priority']} | "
          f"deadline={tasks[0]['deadline'].strftime('%Y-%m-%d')}")
    print(f"  deadline type       : {type(tasks[0]['deadline']).__name__}")
    print(f"\nTotal tasks           : {len(tasks):,}")

    # ── Person 2: Sort ───────────────────────────────────────
    print(f"\n{separator}")
    print("  PERSON 2 — Sort by priority then deadline")
    print(separator)
    sorted_tasks = sort_tasks(tasks)
    print(f"\n{'Rank':<6} {'Name':<14} {'Priority':<10} {'Deadline'}")
    print("-" * 46)
    for rank, t in enumerate(sorted_tasks[:6], 1):
        print(f"{rank:<6} {t['name']:<14} {t['priority']:<10} "
              f"{t['deadline'].strftime('%Y-%m-%d')}")
    print("  ...")
    for i in range(len(sorted_tasks) - 1):
        a, b = sorted_tasks[i], sorted_tasks[i + 1]
        assert (a["priority"], a["deadline"]) <= (b["priority"], b["deadline"])
    print(f"\nSort verified across all {len(sorted_tasks):,} tasks.")

    # ── Person 3: Filter ─────────────────────────────────────
    print(f"\n{separator}")
    print("  PERSON 3 — Filter: due within 3 days")
    print(separator)
    now    = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    cutoff = now + timedelta(days=3)
    urgent = filter_due_within(tasks, days=3)
    print(f"\nToday   : {now.strftime('%Y-%m-%d')}")
    print(f"Cutoff  : {cutoff.strftime('%Y-%m-%d')}")
    print(f"Urgent  : {len(urgent):,} tasks  "
          f"({len(urgent) / len(tasks) * 100:.1f}% of total)\n")
    print(f"{'Name':<14} {'Priority':<10} {'Deadline':<12} {'Days left'}")
    print("-" * 48)
    for t in sorted(urgent, key=lambda x: (x["deadline"], x["priority"]))[:6]:
        days_left = (t["deadline"] - now).days
        label     = "TODAY" if days_left == 0 else f"{days_left}d"
        print(f"{t['name']:<14} {t['priority']:<10} "
              f"{t['deadline'].strftime('%Y-%m-%d'):<12} {label}")

    # ── Person 4: Dictionary Index ───────────────────────────
    print(f"\n{separator}")
    print("  PERSON 4 — O(1) Dictionary Index")
    print(separator)
    index = build_index(tasks)
    print(f"\nIndex built: {len(index):,} entries")
    print(f"Index size : {sys.getsizeof(index) / 1024:.1f} KB\n")

    sample_names = [f"Task_{i:06d}" for i in random.sample(range(NUM_TASKS), 5)]
    print(f"{'Name':<14} {'Priority':<10} {'Deadline'}")
    print("-" * 38)
    for name in sample_names:
        t = find_task(index, name)
        print(f"{t['name']:<14} {t['priority']:<10} "
              f"{t['deadline'].strftime('%Y-%m-%d')}")
    print(f"\nMiss test  : find_task(index, 'Task_999999') → "
          f"{find_task(index, 'Task_999999')}")

    # ── Person 5: Benchmark ──────────────────────────────────
    print(f"\n{separator}")
    print("  PERSON 5 — Complexity Benchmark")
    print(separator)
    run_benchmark(tasks, index)