# Vaigai Parcel Service (VPS) Tool

Command-line tool and core modules for validating daily parcel bookings, calculating shipping charges, and planning shortest van routes across central Tamil Nadu.

## Setup and Running

1. Create and activate a Python virtual environment:
   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
2. Install `pytest`:
   ```powershell
   pip install pytest
   ```
3. Run commands from the repository root:
   ```powershell
   python vps.py summary data/bookings.csv
   python vps.py export data/bookings.csv out/report.json
   python vps.py route Tiruchirappalli Madurai
   ```
4. Run the test suite:
   ```powershell
   python -m pytest -v
   ```

## CLI Commands (`vps.py`)

| Command | What it does | Exit codes |
| --- | --- | --- |
| `python vps.py summary <bookings.csv>` | Validates the bookings CSV and prints valid bookings count, rejected rows count, total charge, and service breakdown (sorted A–Z). | `0` on success; `1` if the bookings file is not found. |
| `python vps.py export <bookings.csv> <output.json>` | Writes `valid_count`, `rejected`, `total_charge`, and `parcels` to `<output.json>` (creating parent folders if needed) and prints the confirmation line. | `0` on success; `1` if the bookings file is not found. |
| `python vps.py route <from> <to> [--roads <file>]` | Computes and prints the shortest road route and total km (uses `data/roads.csv` unless `--roads` is given), or prints a no-route message when disconnected. | `0` on success (including when no route exists); `1` if the roads file is not found or a town is unknown. |
