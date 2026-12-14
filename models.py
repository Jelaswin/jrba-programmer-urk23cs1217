"""Parcel domain classes, factory function, and Hub container for Task 2."""

import math
import re


class InvalidStatusError(Exception):
    """Raised when an invalid parcel status transition is attempted."""


# AI-assisted (Gemini), checked by me.
class Parcel:
    """Base parcel model with validation, billable weight, and status tracking."""

    service = ""
    _NEXT_STATUS = {
        "BOOKED": "IN_TRANSIT",
        "IN_TRANSIT": "OUT_FOR_DELIVERY",
        "OUT_FOR_DELIVERY": "DELIVERED",
    }
    _RETURNABLE_STATUSES = {"IN_TRANSIT", "OUT_FOR_DELIVERY"}

    def __init__(self, parcel_id, sender, destination, weight_kg):
        """Initialize a parcel after validating ID, parties, and weight."""
        if not isinstance(parcel_id, str) or not re.fullmatch(r"VPS[0-9]{4}", parcel_id):
            raise ValueError(f"Invalid parcel id: {parcel_id!r}")
        if not isinstance(sender, str) or not sender.strip():
            raise ValueError("Sender cannot be empty")
        if not isinstance(destination, str) or not destination.strip():
            raise ValueError("Destination cannot be empty")
        if isinstance(weight_kg, bool) or not isinstance(weight_kg, (int, float)):
            raise ValueError(f"Weight must be a number, got {weight_kg!r}")
        if not (0 < weight_kg <= 30):
            raise ValueError(f"Weight must be > 0 and <= 30 kg, got {weight_kg}")

        self.parcel_id = parcel_id
        self.sender = sender.strip()
        self.destination = destination.strip()
        self.weight_kg = weight_kg
        self.status = "BOOKED"
        self.history = ["BOOKED"]

    def billable_kg(self):
        """Return weight rounded up to the next whole kg with a minimum of 1 kg."""
        return max(1, math.ceil(self.weight_kg))

    def charge(self):
        """Return the shipping charge in rupees (implemented by subclasses)."""
        raise NotImplementedError("Subclasses must implement charge()")

    def advance(self):
        """Advance parcel to the next delivery status or raise InvalidStatusError."""
        if self.status not in self._NEXT_STATUS:
            raise InvalidStatusError(f"Cannot advance parcel from status: {self.status}")
        self.status = self._NEXT_STATUS[self.status]
        self.history.append(self.status)

    def mark_returned(self):
        """Mark an in-transit or out-for-delivery parcel as RETURNED."""
        if self.status not in self._RETURNABLE_STATUSES:
            raise InvalidStatusError(
                f"Cannot mark parcel returned from status: {self.status}"
            )
        self.status = "RETURNED"
        self.history.append(self.status)

    def to_dict(self):
        """Return a dictionary representation of the parcel including its charge."""
        return {
            "parcel_id": self.parcel_id,
            "sender": self.sender,
            "destination": self.destination,
            "service": self.service,
            "weight_kg": self.weight_kg,
            "charge": self.charge(),
        }

    def __repr__(self):
        """Return a readable string representation of the parcel."""
        return (
            f"{self.__class__.__name__}({self.parcel_id!r}, "
            f"{self.destination!r}, {self.weight_kg} kg, {self.status})"
        )


# AI-assisted (Gemini), checked by me.
class StandardParcel(Parcel):
    """Standard parcel priced at Rs 40 plus Rs 20 per billable kg."""

    service = "standard"

    def charge(self):
        """Return the standard service charge."""
        return 40 + 20 * self.billable_kg()


# AI-assisted (Gemini), checked by me.
class ExpressParcel(Parcel):
    """Express parcel priced at Rs 60 plus Rs 30 per billable kg."""

    service = "express"

    def charge(self):
        """Return the express service charge."""
        return 60 + 30 * self.billable_kg()


# AI-assisted (Gemini), checked by me.
class FragileParcel(StandardParcel):
    """Fragile parcel priced as standard charge plus Rs 25 handling fee."""

    service = "fragile"

    def charge(self):
        """Return the standard charge plus Rs 25 fragile handling fee."""
        return super().charge() + 25


SERVICE_CLASSES = {
    "standard": StandardParcel,
    "express": ExpressParcel,
    "fragile": FragileParcel,
}


# AI-assisted (Gemini), checked by me.
def make_parcel(parcel_id, sender, destination, weight_kg, service):
    """Create the appropriate Parcel subclass instance for the given service name."""
    if not isinstance(service, str):
        raise ValueError(f"Unknown service: {service}")

    normalized_service = service.strip().lower()
    parcel_cls = SERVICE_CLASSES.get(normalized_service)
    if parcel_cls is None:
        raise ValueError(f"Unknown service: {service}")

    return parcel_cls(parcel_id, sender, destination, weight_kg)


# AI-assisted (Gemini), checked by me.
class Hub:
    """Courier hub storing parcels by parcel_id in insertion order."""

    def __init__(self, name):
        """Initialize a hub with a name and an empty parcel dictionary."""
        self.name = name
        self._parcels = {}

    def add(self, parcel):
        """Add a parcel to the hub or raise ValueError on duplicate parcel_id."""
        if parcel.parcel_id in self._parcels:
            raise ValueError(f"Duplicate parcel id: {parcel.parcel_id}")
        self._parcels[parcel.parcel_id] = parcel

    def find(self, parcel_id):
        """Return the parcel matching parcel_id, or None if not found."""
        return self._parcels.get(parcel_id)

    def parcels_for(self, destination):
        """Return all parcels for destination in the order they were added."""
        return [
            parcel for parcel in self._parcels.values()
            if parcel.destination == destination
        ]

    def count_by_status(self):
        """Return a dictionary mapping each present status to its parcel count."""
        counts = {}
        for parcel in self._parcels.values():
            counts[parcel.status] = counts.get(parcel.status, 0) + 1
        return counts

    def total_revenue(self):
        """Return the total charge of all parcels not marked RETURNED."""
        return sum(
            parcel.charge()
            for parcel in self._parcels.values()
            if parcel.status != "RETURNED"
        )

    def __len__(self):
        """Return the number of parcels stored in the hub."""
        return len(self._parcels)

    def __iter__(self):
        """Iterate over parcels in the order they were added."""
        return iter(self._parcels.values())
