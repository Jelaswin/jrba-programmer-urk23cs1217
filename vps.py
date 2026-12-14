"""Command-line tool for loading bookings, exporting reports, and finding van routes."""

import argparse
import csv
import json
from pathlib import Path
import sys

from algorithms import build_graph, shortest_route
from models import Hub, make_parcel


# AI-assisted (Gemini), checked by me.
def _parse_number(text):
    """Parse a numeric string into an int when whole, otherwise a float."""
    value = float(text)
    if value.is_integer():
        return int(value)
    return value


# AI-assisted (Gemini), checked by me.
def load_bookings(path):
    """Load bookings CSV into a Hub of valid parcels and a list of rejected row dicts."""
    hub = Hub("Tiruchirappalli")
    rejected = []

    with open(path, "r", encoding="utf-8", newline="") as csv_file:
        reader = csv.reader(csv_file)
        for line_number, row in enumerate(reader, start=1):
            if line_number == 1:
                continue
            if not row or all(cell.strip() == "" for cell in row):
                continue

            cleaned = [cell.strip() for cell in row]
            if len(cleaned) != 5:
                rejected.append(
                    {
                        "line": line_number,
                        "reason": f"Expected 5 values, got {len(cleaned)}",
                    }
                )
                continue

            parcel_id, sender, destination, weight_text, service = cleaned
            try:
                weight_kg = float(weight_text)
            except ValueError:
                rejected.append(
                    {
                        "line": line_number,
                        "reason": f"Invalid weight: {weight_text!r}",
                    }
                )
                continue

            try:
                parcel = make_parcel(parcel_id, sender, destination, weight_kg, service)
                hub.add(parcel)
            except ValueError as exc:
                rejected.append({"line": line_number, "reason": str(exc)})

    return hub, rejected


# AI-assisted (Gemini), checked by me.
def _load_roads(path):
    """Load road network CSV rows as (town_a, town_b, km) tuples."""
    rows = []
    with open(path, "r", encoding="utf-8", newline="") as csv_file:
        reader = csv.reader(csv_file)
        for line_number, row in enumerate(reader, start=1):
            if line_number == 1:
                continue
            if not row or all(cell.strip() == "" for cell in row):
                continue
            town_a, town_b, km_text = (cell.strip() for cell in row)
            rows.append((town_a, town_b, _parse_number(km_text)))
    return rows


# AI-assisted (Gemini), checked by me.
def _run_summary(bookings_path):
    """Print the 4-line booking summary report."""
    hub, rejected = load_bookings(bookings_path)
    service_counts = {}
    for parcel in hub:
        service_counts[parcel.service] = service_counts.get(parcel.service, 0) + 1

    service_summary = ", ".join(
        f"{service}={service_counts[service]}" for service in sorted(service_counts)
    )
    print(f"Valid bookings: {len(hub)}")
    print(f"Rejected rows: {len(rejected)}")
    print(f"Total charge: Rs {hub.total_revenue()}")
    print(f"By service: {service_summary}")
    return 0


# AI-assisted (Gemini), checked by me.
def _run_export(bookings_path, output_path_str):
    """Export valid parcels and rejected rows to a JSON report file."""
    hub, rejected = load_bookings(bookings_path)
    output_path = Path(output_path_str)
    if str(output_path.parent) not in ("", "."):
        output_path.parent.mkdir(parents=True, exist_ok=True)

    payload = {
        "valid_count": len(hub),
        "rejected": rejected,
        "total_charge": hub.total_revenue(),
        "parcels": [parcel.to_dict() for parcel in hub],
    }
    with open(output_path, "w", encoding="utf-8") as json_file:
        json.dump(payload, json_file, indent=2)

    print(f"Wrote {output_path_str} ({len(hub)} parcels)")
    return 0


# AI-assisted (Gemini), checked by me.
def _run_route(start, end, roads_path):
    """Print the shortest van route between two towns or a no-route message."""
    rows = _load_roads(roads_path)
    graph = build_graph(rows)
    total_km, towns = shortest_route(graph, start, end)
    if total_km is None:
        print(f"No route from {start} to {end}")
    else:
        print(f"{' -> '.join(towns)} ({total_km} km)")
    return 0


# AI-assisted (Gemini), checked by me.
def _build_parser():
    """Build the argparse CLI parser for summary, export, and route commands."""
    parser = argparse.ArgumentParser(description="Vaigai Parcel Service CLI tool")
    subparsers = parser.add_subparsers(dest="command", required=True)

    summary_parser = subparsers.add_parser("summary", help="Show booking summary")
    summary_parser.add_argument("bookings", help="Path to bookings CSV file")

    export_parser = subparsers.add_parser("export", help="Export bookings to JSON")
    export_parser.add_argument("bookings", help="Path to bookings CSV file")
    export_parser.add_argument("output", help="Path to output JSON file")

    route_parser = subparsers.add_parser("route", help="Find shortest van route")
    route_parser.add_argument("start", metavar="from", help="Starting town")
    route_parser.add_argument("end", metavar="to", help="Destination town")
    route_parser.add_argument(
        "--roads",
        default="data/roads.csv",
        help="Path to roads CSV file (default: data/roads.csv)",
    )

    return parser


# AI-assisted (Gemini), checked by me.
def main(argv=None):
    """Parse CLI arguments, run the selected command, and return exit code."""
    parser = _build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "summary":
            return _run_summary(args.bookings)
        if args.command == "export":
            return _run_export(args.bookings, args.output)
        if args.command == "route":
            return _run_route(args.start, args.end, args.roads)
    except FileNotFoundError as exc:
        missing_path = exc.filename if exc.filename else getattr(args, "bookings", getattr(args, "roads", ""))
        print(f"Error: file not found: {missing_path}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 1


if __name__ == "__main__":
    sys.exit(main())
