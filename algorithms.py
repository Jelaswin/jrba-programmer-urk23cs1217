"""Core search, sorting, duplicate detection, and routing algorithms for Task 1."""

import heapq


# AI-assisted (Gemini), checked by me.
def binary_search(sorted_items, target):
    """Return the index of target in sorted_items, or -1 if not found."""
    low = 0
    high = len(sorted_items) - 1

    while low <= high:
        mid = (low + high) // 2
        current_item = sorted_items[mid]
        if current_item == target:
            return mid
        if current_item < target:
            low = mid + 1
        else:
            high = mid - 1

    return -1


# AI-assisted (Gemini), checked by me.
def _merge(left, right, key):
    """Merge two sorted lists into one new list while keeping equal keys in order."""
    merged = []
    left_index = 0
    right_index = 0

    while left_index < len(left) and right_index < len(right):
        left_item = left[left_index]
        right_item = right[right_index]
        left_value = left_item if key is None else key(left_item)
        right_value = right_item if key is None else key(right_item)

        if left_value <= right_value:
            merged.append(left_item)
            left_index += 1
        else:
            merged.append(right_item)
            right_index += 1

    merged.extend(left[left_index:])
    merged.extend(right[right_index:])
    return merged


# AI-assisted (Gemini), checked by me.
def merge_sort(items, key=None):
    """Return a new list with items sorted ascending using stable merge sort."""
    if len(items) <= 1:
        return list(items)

    mid = len(items) // 2
    left_half = merge_sort(items[:mid], key=key)
    right_half = merge_sort(items[mid:], key=key)
    return _merge(left_half, right_half, key)


# AI-assisted (Gemini), checked by me.
def find_duplicates(ids):
    """Return each repeated ID once in alphabetical order."""
    seen = set()
    duplicates = set()

    for parcel_id in ids:
        if parcel_id in seen:
            duplicates.add(parcel_id)
        else:
            seen.add(parcel_id)

    return sorted(duplicates)


# AI-assisted (Gemini), checked by me.
def top_k_heaviest(parcels, k):
    """Return the IDs of the k heaviest parcels, breaking weight ties by smaller ID."""
    if k <= 0:
        return []

    ranked_parcels = sorted(parcels, key=lambda parcel: (-parcel[1], parcel[0]))
    return [parcel_id for parcel_id, _weight in ranked_parcels[:k]]


# AI-assisted (Gemini), checked by me.
def build_graph(rows):
    """Build an undirected weighted graph dictionary from (town_a, town_b, km) rows."""
    graph = {}

    for town_a, town_b, km in rows:
        if town_a not in graph:
            graph[town_a] = {}
        if town_b not in graph:
            graph[town_b] = {}
        graph[town_a][town_b] = km
        graph[town_b][town_a] = km

    return graph


# AI-assisted (Gemini), checked by me.
def shortest_route(graph, start, end):
    """Find the shortest route between start and end using Dijkstra's algorithm."""
    if start not in graph:
        raise ValueError(f"Unknown town: {start}")
    if end not in graph:
        raise ValueError(f"Unknown town: {end}")
    if start == end:
        return (0, [start])

    priority_queue = [(0, start)]
    distances = {start: 0}
    previous_town = {}
    visited = set()

    while priority_queue:
        current_distance, current_town = heapq.heappop(priority_queue)

        if current_town in visited:
            continue
        visited.add(current_town)

        if current_town == end:
            break

        for neighbour, road_km in graph[current_town].items():
            if neighbour in visited:
                continue
            new_distance = current_distance + road_km
            if new_distance < distances.get(neighbour, float("inf")):
                distances[neighbour] = new_distance
                previous_town[neighbour] = current_town
                heapq.heappush(priority_queue, (new_distance, neighbour))

    if end not in distances:
        return (None, [])

    route = []
    town = end
    while town is not None:
        route.append(town)
        town = previous_town.get(town)
    route.reverse()

    return (distances[end], route)
