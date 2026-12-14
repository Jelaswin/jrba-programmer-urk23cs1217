import pytest

import algorithms
import billing
import models
import vps


def test_binary_search_finds_item():
    assert algorithms.binary_search([3, 8, 15, 21], 15) == 2


def test_standard_parcel_charge():
    p = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    assert p.charge() == 100


def test_round_up_kg_rounds_up():
    assert billing.round_up_kg(2.3) == 3


def test_summary_command(capsys):
    assert vps.main(["summary", "data/bookings.csv"]) == 0
    assert "Valid bookings: 11" in capsys.readouterr().out


# ---- my own tests below ----

import json
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_round_up_kg_values():
    assert billing.round_up_kg(2.3) == 3
    assert billing.round_up_kg(0.2) == 1
    assert billing.round_up_kg(4) == 4


def test_chargeable_weight_uses_maximum():
    assert billing.chargeable_weight(2, 40, 30, 20) == 5
    assert billing.chargeable_weight(7.2, 10, 10, 10) == 8


def test_parse_amount_handles_commas_and_spaces():
    assert billing.parse_amount("Rs 1,250") == 1250
    assert billing.parse_amount(" 980 ") == 980


def test_discount_percent_includes_slab_boundaries():
    assert billing.discount_percent(4999) == 0
    assert billing.discount_percent(5000) == 5
    assert billing.discount_percent(19999) == 5
    assert billing.discount_percent(20000) == 10


def test_add_line_does_not_share_default_list():
    first = billing.add_line("Parcel VPS1001", 100)
    second = billing.add_line("Parcel VPS1002", 90)

    assert first == [{"description": "Parcel VPS1001", "amount": 100}]
    assert second == [{"description": "Parcel VPS1002", "amount": 90}]

    existing = [{"description": "Parcel VPS1000", "amount": 50}]
    updated = billing.add_line("Parcel VPS1003", 75, existing)
    assert updated is existing
    assert existing == [
        {"description": "Parcel VPS1000", "amount": 50},
        {"description": "Parcel VPS1003", "amount": 75},
    ]


def test_invoice_total_includes_all_lines():
    assert billing.invoice_total([{"amount": 3000}, {"amount": 2500}]) == {
        "subtotal": 5500,
        "discount": 275,
        "gst": 940,
        "total": 6165,
    }
    assert billing.invoice_total([{"amount": 4000}]) == {
        "subtotal": 4000,
        "discount": 0,
        "gst": 720,
        "total": 4720,
    }
    assert billing.invoice_total([]) == {
        "subtotal": 0,
        "discount": 0,
        "gst": 0,
        "total": 0,
    }


def test_algorithms_and_models_error_handling():
    graph = algorithms.build_graph([("Tiruchirappalli", "Madurai", 165)])
    with pytest.raises(ValueError, match="Unknown town: Trichy"):
        algorithms.shortest_route(graph, "Trichy", "Madurai")

    parcel = models.make_parcel("VPS1002", "Kaveri Textiles", "Thanjavur", 0.8, "Express")
    with pytest.raises(models.InvalidStatusError):
        parcel.mark_returned()


def test_load_bookings_valid_rejected_and_line_numbers():
    hub, rejected = vps.load_bookings(str(REPO_ROOT / "data" / "bookings.csv"))

    assert len(hub) == 11
    assert hub.total_revenue() == 2085
    assert [row["line"] for row in rejected] == [5, 9, 10, 12, 13, 18, 20]

    p1003 = hub.find("VPS1003")
    assert p1003 is not None
    assert p1003.sender == "Arul Pharma"

    p1011 = hub.find("VPS1011")
    assert p1011 is not None
    assert p1011.weight_kg == 9.1

    reasons_by_line = {row["line"]: row["reason"] for row in rejected}
    assert "Invalid weight" in reasons_by_line[5]
    assert "Duplicate parcel id: VPS1002" == reasons_by_line[9]
    assert "Weight" in reasons_by_line[10]
    assert "Unknown service: overnight" == reasons_by_line[12]
    assert "Invalid parcel id" in reasons_by_line[13]
    assert "Weight" in reasons_by_line[18]
    assert "Expected 5 values, got 3" == reasons_by_line[20]


def test_summary_command_exact_output(capsys, monkeypatch):
    monkeypatch.chdir(REPO_ROOT)
    exit_code = vps.main(["summary", "data/bookings.csv"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert captured.out.splitlines() == [
        "Valid bookings: 11",
        "Rejected rows: 7",
        "Total charge: Rs 2085",
        "By service: express=4, fragile=3, standard=4",
    ]


def test_export_nested_directory_and_json_structure(tmp_path, capsys, monkeypatch):
    monkeypatch.chdir(REPO_ROOT)
    out_file = tmp_path / "out" / "report.json"

    exit_code = vps.main(["export", "data/bookings.csv", str(out_file)])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.err == ""
    assert captured.out.strip() == f"Wrote {out_file} (11 parcels)"
    assert out_file.exists()

    data = json.loads(out_file.read_text(encoding="utf-8"))
    assert set(data.keys()) == {"valid_count", "rejected", "total_charge", "parcels"}
    assert data["valid_count"] == 11
    assert data["total_charge"] == 2085
    assert [r["line"] for r in data["rejected"]] == [5, 9, 10, 12, 13, 18, 20]
    assert len(data["parcels"]) == 11
    assert data["parcels"][0] == {
        "parcel_id": "VPS1001",
        "sender": "Sri Ganesh Stores",
        "destination": "Madurai",
        "service": "standard",
        "weight_kg": 2.5,
        "charge": 100,
    }
    assert data["parcels"][2]["sender"] == "Arul Pharma"


def test_export_bare_filename(tmp_path, capsys, monkeypatch):
    bookings_copy = tmp_path / "bookings.csv"
    bookings_copy.write_text(
        (REPO_ROOT / "data" / "bookings.csv").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    monkeypatch.chdir(tmp_path)

    exit_code = vps.main(["export", "bookings.csv", "report.json"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert captured.out.strip() == "Wrote report.json (11 parcels)"
    assert (tmp_path / "report.json").exists()


def test_route_found_unreachable_and_custom_roads(tmp_path, capsys, monkeypatch):
    monkeypatch.chdir(REPO_ROOT)

    assert vps.main(["route", "Tiruchirappalli", "Madurai"]) == 0
    assert capsys.readouterr().out.strip() == "Tiruchirappalli -> Dindigul -> Madurai (165 km)"

    assert vps.main(["route", "Tiruchirappalli", "Rameswaram"]) == 0
    assert capsys.readouterr().out.strip() == "No route from Tiruchirappalli to Rameswaram"

    custom_roads = tmp_path / "roads.csv"
    custom_roads.write_text("from,to,km\nAlpha,Beta,12\nBeta,Gamma,8\n", encoding="utf-8")
    assert vps.main(["route", "Alpha", "Gamma", "--roads", str(custom_roads)]) == 0
    assert capsys.readouterr().out.strip() == "Alpha -> Beta -> Gamma (20 km)"


def test_missing_files_and_unknown_town_errors(capsys, monkeypatch):
    monkeypatch.chdir(REPO_ROOT)

    assert vps.main(["summary", "missing.csv"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.strip() == "Error: file not found: missing.csv"

    assert vps.main(["export", "missing.csv", "out.json"]) == 1
    assert capsys.readouterr().err.strip() == "Error: file not found: missing.csv"

    assert vps.main(["route", "Madurai", "Karur", "--roads", "missing_roads.csv"]) == 1
    assert capsys.readouterr().err.strip() == "Error: file not found: missing_roads.csv"

    assert vps.main(["route", "Trichy", "Madurai"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.strip() == "Error: Unknown town: Trichy"
