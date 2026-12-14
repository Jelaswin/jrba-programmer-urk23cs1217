"""Benchmark comparing list scan, binary_search, and set lookup times."""

import random
import time

from algorithms import binary_search


# AI-assisted (Gemini), checked by me.
def time_lookups(container, targets, use_binary_search=False):
    """Return elapsed seconds for looking up all targets in container."""
    start_time = time.perf_counter()
    if use_binary_search:
        for target in targets:
            binary_search(container, target)
    else:
        for target in targets:
            _ = target in container
    return time.perf_counter() - start_time


# AI-assisted (Gemini), checked by me.
def run_benchmark():
    """Run 500 random lookups across four input sizes and print a timing table."""
    sizes = [1_000, 10_000, 100_000, 1_000_000]
    num_lookups = 500
    rng = random.Random(42)

    print(
        f"{'n':>10} | {'x in list (s)':>14} | {'binary_search (s)':>17} | {'x in set (s)':>13}"
    )
    print("-" * 63)

    for n in sizes:
        sorted_list = list(range(n))
        lookup_set = set(sorted_list)
        targets = [rng.randint(0, 2 * n - 1) for _ in range(num_lookups)]

        list_time = time_lookups(sorted_list, targets)
        binary_time = time_lookups(sorted_list, targets, use_binary_search=True)
        set_time = time_lookups(lookup_set, targets)

        print(
            f"{n:>10,} | {list_time:>14.6f} | {binary_time:>17.6f} | {set_time:>13.6f}"
        )


if __name__ == "__main__":
    run_benchmark()
