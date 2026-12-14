"""Unit tests for Task 2 parcel classes and Hub in models.py."""

import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import models


def test_parcel_types_charges_and_fragile_inheritance():
    standard = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    express = models.make_parcel("VPS1002", "Kaveri Textiles", "Thanjavur", 0.8, "Express")
    fragile = models.make_parcel("VPS1003", "Arul Pharma", "Karur", 12, "fragile")

    assert type(standard) is models.StandardParcel
    assert type(express) is models.ExpressParcel
    assert type(fragile) is models.FragileParcel
    assert isinstance(fragile, models.StandardParcel)
    assert isinstance(fragile, models.Parcel)

    assert standard.charge() == 100
    assert express.charge() == 90
    assert fragile.charge() == 305


def test_billable_kg_rounding():
    assert models.StandardParcel("VPS1001", "A", "B", 0.4).billable_kg() == 1
    assert models.StandardParcel("VPS1001", "A", "B", 1).billable_kg() == 1
    assert models.StandardParcel("VPS1001", "A", "B", 2.5).billable_kg() == 3
    assert models.StandardParcel("VPS1001", "A", "B", 12).billable_kg() == 12


@pytest.mark.parametrize(
    "bad_id",
    ["VPS12", "VPS12345", "VP1001", "vps1001", "VPS100A", "VPS1001\n", 1001, None],
)
def test_invalid_parcel_ids_rejected(bad_id):
    with pytest.raises(ValueError):
        models.StandardParcel(bad_id, "Sender", "Madurai", 2.0)


def test_valid_boundary_weights_and_invalid_weights():
    max_parcel = models.StandardParcel("VPS1001", "A", "B", 30)
    assert max_parcel.charge() == 640

    min_parcel = models.StandardParcel("VPS1002", "A", "B", 0.01)
    assert min_parcel.billable_kg() == 1

    for bad_weight in [0, -2, 30.5, 35, True, False, "5", None, float("nan")]:
        with pytest.raises(ValueError):
            models.StandardParcel("VPS1001", "A", "B", bad_weight)


@pytest.mark.parametrize(
    "sender,destination",
    [("", "Madurai"), ("   ", "Madurai"), ("Sender", ""), ("Sender", "   "), (None, "Madurai")],
)
def test_empty_sender_or_destination_rejected(sender, destination):
    with pytest.raises(ValueError):
        models.StandardParcel("VPS1001", sender, destination, 1.0)


def test_factory_normalization_and_unknown_service():
    p = models.make_parcel("VPS1006", "Thendral Books", "Pudukkottai", 1, " EXPRESS ")
    assert isinstance(p, models.ExpressParcel)
    assert p.service == "express"
    assert p.charge() == 90

    with pytest.raises(ValueError, match="Unknown service: overnight"):
        models.make_parcel("VPS1009", "Arul Pharma", "Ariyalur", 3, "overnight")

    with pytest.raises(ValueError):
        models.make_parcel("VPS1009", "Arul Pharma", "Ariyalur", 3, None)


def test_to_dict_and_repr():
    p = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    assert p.to_dict() == {
        "parcel_id": "VPS1001",
        "sender": "Sri Ganesh Stores",
        "destination": "Madurai",
        "service": "standard",
        "weight_kg": 2.5,
        "charge": 100,
    }
    assert repr(p) == "StandardParcel('VPS1001', 'Madurai', 2.5 kg, BOOKED)"


def test_status_transitions_history_and_errors():
    p = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    assert p.status == "BOOKED"
    assert p.history == ["BOOKED"]

    with pytest.raises(models.InvalidStatusError):
        p.mark_returned()

    p.advance()
    p.advance()
    p.advance()
    assert p.status == "DELIVERED"
    assert p.history == ["BOOKED", "IN_TRANSIT", "OUT_FOR_DELIVERY", "DELIVERED"]

    with pytest.raises(models.InvalidStatusError):
        p.advance()

    with pytest.raises(models.InvalidStatusError):
        p.mark_returned()

    p2 = models.make_parcel("VPS1002", "Kaveri Textiles", "Thanjavur", 0.8, "express")
    p2.advance()
    p2.mark_returned()
    assert p2.status == "RETURNED"
    assert p2.history == ["BOOKED", "IN_TRANSIT", "RETURNED"]

    with pytest.raises(models.InvalidStatusError):
        p2.advance()

    p3 = models.make_parcel("VPS1003", "Arul Pharma", "Karur", 12, "fragile")
    p3.advance()
    p3.advance()
    p3.mark_returned()
    assert p3.history == ["BOOKED", "IN_TRANSIT", "OUT_FOR_DELIVERY", "RETURNED"]


def test_hub_operations_and_revenue():
    hub = models.Hub("Tiruchirappalli")
    p1 = models.make_parcel("VPS1001", "Sri Ganesh Stores", "Madurai", 2.5, "standard")
    p2 = models.make_parcel("VPS1002", "Kaveri Textiles", "Thanjavur", 0.8, "Express")
    p3 = models.make_parcel("VPS1003", "Arul Pharma", "Karur", 12, "fragile")
    p4 = models.make_parcel("VPS1004", "Meenakshi Sweets", "Madurai", 1.0, "standard")

    hub.add(p1)
    hub.add(p2)
    hub.add(p3)
    assert len(hub) == 3
    assert hub.total_revenue() == 495
    assert list(hub) == [p1, p2, p3]

    with pytest.raises(ValueError, match="Duplicate parcel id: VPS1002"):
        hub.add(models.make_parcel("VPS1002", "Other", "Karur", 1.0, "standard"))

    assert hub.find("VPS1002") is p2
    assert hub.find("VPS9999") is None

    hub.find("VPS1002").advance()
    hub.find("VPS1002").mark_returned()
    assert hub.total_revenue() == 405
    assert hub.count_by_status() == {"BOOKED": 2, "RETURNED": 1}

    hub.add(p4)
    assert hub.parcels_for("Madurai") == [p1, p4]
    assert hub.parcels_for("Ariyalur") == []
    assert hub.total_revenue() == 465  # 100 + 305 + 60 (VPS1004); VPS1002 excluded
    assert hub.count_by_status() == {"BOOKED": 3, "RETURNED": 1}
