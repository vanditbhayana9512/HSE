"""
detect_anomalies.py
Reads sensor readings, computes a rolling z-score per equipment/sensor,
flags anomalies, and for each one outputs:
  1. A maintenance ticket (waste/CE angle: catch failures before they
     damage product or equipment / create scrap)
  2. A safety severity tag (HSE angle: how risky is this deviation)

This is intentionally simple (statistics, not ML) so the logic is
transparent and easy to explain/tune in a pitch.
"""

import csv
import json
import statistics
from collections import defaultdict, deque

SENSORS = ["vibration", "temperature", "current_draw"]
WINDOW = 20          # rolling window size (readings)
Z_MEDIUM = 2.5       # z-score threshold -> medium severity
Z_HIGH = 4.0         # z-score threshold -> high severity


def severity_from_zscores(zscores):
    """zscores: dict of sensor -> abs(z). Returns overall severity + which sensor drove it."""
    worst_sensor = max(zscores, key=zscores.get)
    worst_z = zscores[worst_sensor]

    if worst_z >= Z_HIGH:
        return "high", worst_sensor, worst_z
    elif worst_z >= Z_MEDIUM:
        return "medium", worst_sensor, worst_z
    else:
        return "low", worst_sensor, worst_z


def detect():
    rows = []
    with open("data/sensor_readings.csv") as f:
        reader = csv.DictReader(f)
        for r in reader:
            for s in SENSORS:
                r[s] = float(r[s])
            rows.append(r)

    # group readings per equipment, preserving order
    by_equipment = defaultdict(list)
    for r in rows:
        by_equipment[r["equipment_id"]].append(r)

    tickets = []
    ticket_counter = 1

    for eq_id, readings in by_equipment.items():
        windows = {s: deque(maxlen=WINDOW) for s in SENSORS}

        for r in readings:
            zscores = {}
            for s in SENSORS:
                val = r[s]
                w = windows[s]

                if len(w) >= 5:  # need a minimal baseline before scoring
                    mean = statistics.mean(w)
                    stdev = statistics.pstdev(w) or 0.0001  # avoid div by zero
                    z = abs((val - mean) / stdev)
                else:
                    z = 0.0

                zscores[s] = z
                w.append(val)

            severity, driver_sensor, worst_z = severity_from_zscores(zscores)

            if severity in ("medium", "high"):
                ticket = {
                    "ticket_id": f"MT-{ticket_counter:04d}",
                    "equipment_id": eq_id,
                    "timestamp": r["timestamp"],
                    "triggered_by_sensor": driver_sensor,
                    "z_score": round(worst_z, 2),
                    "readings": {s: r[s] for s in SENSORS},
                    "safety_severity": severity,
                    "maintenance_action": (
                        "Immediate inspection recommended - potential failure risk"
                        if severity == "high"
                        else "Schedule inspection within 48h"
                    ),
                    "waste_avoidance_note": (
                        "Early flag may prevent product damage, equipment "
                        "breakdown, and unplanned parts replacement."
                    ),
                }
                tickets.append(ticket)
                ticket_counter += 1

    return tickets


def main():
    tickets = detect()
    out_path = "output/maintenance_tickets.json"
    with open(out_path, "w") as f:
        json.dump(tickets, f, indent=2)

    high = sum(1 for t in tickets if t["safety_severity"] == "high")
    medium = sum(1 for t in tickets if t["safety_severity"] == "medium")

    print(f"Detected {len(tickets)} anomalies -> {out_path}")
    print(f"  High severity:   {high}")
    print(f"  Medium severity: {medium}")


if __name__ == "__main__":
    main()
