# Algorithm Complexity Analysis (`algorithms.py`)

This document records the time and space complexity of the five algorithm functions in `algorithms.py` (`build_graph` is excluded as specified).

Here `n` is the number of input items, `d` is the number of unique duplicate IDs in `find_duplicates`, `V` is the number of towns (vertices), and `E` is the number of roads (edges) in `graph`.

## Summary Table

| Function | Time Complexity | Time Reason | Space Complexity | Space Reason |
| --- | --- | --- | --- | --- |
| `binary_search` | `O(log n)` | Halves the `[low, high]` search range on each iteration of the `while` loop until `target` is found or the range is empty. | `O(1)` | Uses only a fixed number of scalar variables (`low`, `high`, `mid`, `current_item`) with no extra lists or recursion. |
| `merge_sort` | `O(n log n)` | Splits the list in half across `O(log n)` recursion levels and slices/merges all `n` elements at each level via `_merge`. | `O(n)` | Allocates slice copies (`items[:mid]`, `items[mid:]`) and new `merged` lists holding up to `O(n)` items across active calls. |
| `find_duplicates` | `O(n + d log d)` average (`O(n log n)` worst case) | Scanning `ids` with hash sets (`seen`, `duplicates`) takes `O(n)` average time, and `sorted(duplicates)` adds `O(d log d)` time to sort the `d` unique duplicates alphabetically (`O(n log n)` when `d` scales with `n`). | `O(n)` | The `seen` set, `duplicates` set, and final sorted list store up to `O(n)` IDs in the worst case. |
| `top_k_heaviest` | `O(n log n)` | When `k > 0`, `sorted(parcels, ...)` sorts all `n` parcels before slicing `[:k]` (`O(1)` when `k <= 0`). | `O(n)` | `sorted(...)` allocates `ranked_parcels` of size `n` and the returned slice holds up to `min(k, n)` IDs (`O(1)` when `k <= 0`). |
| `shortest_route` | `O((V + E) log V)` | Dijkstra's algorithm with `heapq` pops each reachable town and relaxes up to `2E` undirected edge directions, with `heappush`/`heappop` costing `O(log V)` each (`O(1)` if `start == end` or an unknown town raises `ValueError`). | `O(V + E)` | `distances`, `previous_town`, `visited`, and `route` store up to `O(V)` towns, while `priority_queue` can accumulate up to `O(E)` entries without in-place decrease-key. |

## Implementation Notes

- **`binary_search(sorted_items, target)`**: Iterative binary search avoids recursion stack overhead (`O(1)` space) and runs in `O(1)` best-case time if `target` is at the initial midpoint.
- **`merge_sort(items, key=None)`**: Always returns a new list (`list(items)` when `len(items) <= 1`). Although slicing creates temporary sublists at each level, total slice work per level is `O(n)`, so time stays `O(n log n)` and space stays `O(n)`.
- **`find_duplicates(ids)`**: Detecting duplicates using `seen` and `duplicates` sets is `O(n)` average time, avoiding an `O(n^2)` nested loop. However, because the function must return duplicates in alphabetical order via `sorted(duplicates)`, the complete function is `O(n + d log d)` rather than strictly `O(n)` when `d` grows with `n`.
- **`top_k_heaviest(parcels, k)`**: Because the implementation calls `sorted(parcels, key=lambda parcel: (-parcel[1], parcel[0]))` on the full list before taking `[:k]`, its runtime is `O(n log n)` and auxiliary space is `O(n)` regardless of `k` (except the early return `[]` for `k <= 0`).
- **`shortest_route(graph, start, end)`**: Uses lazy deletion (`if current_town in visited: continue`) instead of updating priorities inside `priority_queue`. At most `O(E)` entries are pushed to the heap, and since `O(log(V + E)) = O(log(V^2)) = O(log V)` for simple graphs, heap operations take `O(log V)` time each.
