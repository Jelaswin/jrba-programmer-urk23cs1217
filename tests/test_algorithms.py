"""Unit tests for Task 1 functions in algorithms.py."""

import ast
import inspect
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import algorithms


ROADS_DATA = [
    ("Tiruchirappalli", "Thanjavur", 58),
    ("Tiruchirappalli", "Karur", 80),
    ("Tiruchirappalli", "Pudukkottai", 55),
    ("Tiruchirappalli", "Perambalur", 60),
    ("Tiruchirappalli", "Dindigul", 100),
    ("Tiruchirappalli", "Namakkal", 85),
    ("Thanjavur", "Kumbakonam", 40),
    ("Thanjavur", "Pudukkottai", 60),
    ("Perambalur", "Ariyalur", 35),
    ("Ariyalur", "Kumbakonam", 60),
    ("Karur", "Namakkal", 45),
    ("Karur", "Dindigul", 75),
    ("Dindigul", "Madurai", 65),
    ("Pudukkottai", "Madurai", 120),
    ("Ramanathapuram", "Rameswaram", 55),
]


def test_required_signatures_and_one_line_docstrings():
    expected_params = {
        "binary_search": ["sorted_items", "target"],
        "merge_sort": ["items", "key"],
        "find_duplicates": ["ids"],
        "top_k_heaviest": ["parcels", "k"],
        "build_graph": ["rows"],
        "shortest_route": ["graph", "start", "end"],
    }
    for func_name, params in expected_params.items():
        func = getattr(algorithms, func_name)
        assert list(inspect.signature(func).parameters.keys()) == params
        docstring = inspect.getdoc(func)
        assert docstring is not None
        assert docstring.strip() != ""
        assert "\n" not in docstring


def test_binary_search_and_merge_sort_avoid_builtin_sorting_and_index():
    for func in (algorithms.binary_search, algorithms.merge_sort, algorithms._merge):
        tree = ast.parse(inspect.getsource(func))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    assert node.func.id != "sorted"
                elif isinstance(node.func, ast.Attribute):
                    assert node.func.attr not in ("sort", "index")


def test_binary_search_pdf_examples():
    items = [3, 8, 15, 21, 34, 55]
    assert algorithms.binary_search(items, 21) == 3
    assert algorithms.binary_search(items, 4) == -1
    assert algorithms.binary_search([], 5) == -1


def test_binary_search_edge_cases():
    items = [3, 8, 15, 21, 34, 55]
    assert algorithms.binary_search(items, 3) == 0
    assert algorithms.binary_search(items, 55) == 5
    assert algorithms.binary_search(items, 1) == -1
    assert algorithms.binary_search(items, 99) == -1
    assert algorithms.binary_search([10], 10) == 0
    assert algorithms.binary_search([10], 7) == -1
    assert algorithms.binary_search(["Ariyalur", "Karur", "Madurai", "Thanjavur"], "Madurai") == 2


def test_merge_sort_pdf_examples_and_stability():
    numbers = [42, 7, 19, 7, 3, 25]
    original_copy = list(numbers)
    sorted_numbers = algorithms.merge_sort(numbers)
    assert sorted_numbers == [3, 7, 7, 19, 25, 42]
    assert numbers == original_copy
    assert sorted_numbers is not numbers

    records = [
        ("VPS1003", "Karur"),
        ("VPS1001", "Madurai"),
        ("VPS1002", "Thanjavur"),
        ("VPS1011", "Madurai"),
        ("VPS1005", "Kumbakonam"),
    ]
    sorted_records = algorithms.merge_sort(records, key=lambda r: r[1])
    assert sorted_records == [
        ("VPS1003", "Karur"),
        ("VPS1005", "Kumbakonam"),
        ("VPS1001", "Madurai"),
        ("VPS1011", "Madurai"),
        ("VPS1002", "Thanjavur"),
    ]


def test_merge_sort_edge_cases():
    empty = []
    empty_result = algorithms.merge_sort(empty)
    assert empty_result == []
    assert empty_result is not empty

    single = [42]
    single_result = algorithms.merge_sort(single)
    assert single_result == [42]
    assert single_result is not single

    assert algorithms.merge_sort([5, 4, 3, 2, 1]) == [1, 2, 3, 4, 5]
    assert algorithms.merge_sort([7, 7, 7]) == [7, 7, 7]


def test_find_duplicates_pdf_and_edge_cases():
    ids = ["VPS1002", "VPS1005", "VPS1002", "VPS1009", "VPS1005", "VPS1002", "VPS1001"]
    assert algorithms.find_duplicates(ids) == ["VPS1002", "VPS1005"]
    assert algorithms.find_duplicates([]) == []
    assert algorithms.find_duplicates(["VPS1001", "VPS1002", "VPS1003"]) == []
    assert algorithms.find_duplicates(["Z9", "A1", "Z9", "M5", "A1", "A1"]) == ["A1", "Z9"]


def test_top_k_heaviest_pdf_and_edge_cases():
    parcels = [
        ("VPS1001", 2.5),
        ("VPS1002", 0.8),
        ("VPS1003", 12),
        ("VPS1005", 4.2),
        ("VPS1008", 6.75),
        ("VPS1011", 9.1),
        ("VPS1012", 18.4),
        ("VPS1014", 2),
        ("VPS1016", 5),
        ("VPS1013", 12),
    ]
    assert algorithms.top_k_heaviest(parcels, 3) == ["VPS1012", "VPS1003", "VPS1013"]
    assert algorithms.top_k_heaviest(parcels, 0) == []
    assert algorithms.top_k_heaviest(parcels, -2) == []
    assert algorithms.top_k_heaviest(parcels, 100) == [
        "VPS1012",
        "VPS1003",
        "VPS1013",
        "VPS1011",
        "VPS1008",
        "VPS1016",
        "VPS1005",
        "VPS1001",
        "VPS1014",
        "VPS1002",
    ]
    assert algorithms.top_k_heaviest([], 3) == []


def test_build_graph_undirected_and_empty():
    assert algorithms.build_graph([]) == {}

    graph = algorithms.build_graph(ROADS_DATA)
    assert graph["Tiruchirappalli"]["Thanjavur"] == 58
    assert graph["Thanjavur"]["Tiruchirappalli"] == 58
    assert graph["Ramanathapuram"]["Rameswaram"] == 55
    assert graph["Rameswaram"]["Ramanathapuram"] == 55


def test_shortest_route_pdf_examples():
    graph = algorithms.build_graph(ROADS_DATA)

    assert algorithms.shortest_route(graph, "Tiruchirappalli", "Madurai") == (
        165,
        ["Tiruchirappalli", "Dindigul", "Madurai"],
    )
    assert algorithms.shortest_route(graph, "Tiruchirappalli", "Kumbakonam") == (
        98,
        ["Tiruchirappalli", "Thanjavur", "Kumbakonam"],
    )
    assert algorithms.shortest_route(graph, "Karur", "Kumbakonam") == (
        178,
        ["Karur", "Tiruchirappalli", "Thanjavur", "Kumbakonam"],
    )
    assert algorithms.shortest_route(graph, "Madurai", "Ariyalur") == (
        260,
        ["Madurai", "Dindigul", "Tiruchirappalli", "Perambalur", "Ariyalur"],
    )
    assert algorithms.shortest_route(graph, "Tiruchirappalli", "Rameswaram") == (None, [])
    assert algorithms.shortest_route(graph, "Madurai", "Madurai") == (0, ["Madurai"])

    with pytest.raises(ValueError, match="Unknown town: Trichy"):
        algorithms.shortest_route(graph, "Trichy", "Madurai")


def test_shortest_route_edge_cases():
    graph = algorithms.build_graph(ROADS_DATA)

    with pytest.raises(ValueError, match="Unknown town: Chennai"):
        algorithms.shortest_route(graph, "Madurai", "Chennai")

    with pytest.raises(ValueError, match="Unknown town: GhostTown"):
        algorithms.shortest_route(graph, "GhostTown", "GhostTown")

    empty_graph = algorithms.build_graph([])
    with pytest.raises(ValueError, match="Unknown town: Madurai"):
        algorithms.shortest_route(empty_graph, "Madurai", "Karur")
