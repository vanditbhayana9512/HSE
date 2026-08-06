"""
generate_data.py
Creates synthetic sensor readings for warehouse equipment (conveyors, AMRs, cranes)
with a few realistic anomalies injected (spikes and gradual drift), so the
anomaly detector has something real to catch.
"""

import csv
import random
import math
from datetime import datetime, timedelta

random.seed(42)

EQUIPMENT_IDS = ["CONV-01", "CONV-02", "AMR-05", "AMR-12", "CRANE-03"]
BASELINES = {
    # equipment_id: (vibration_mean, temp_mean, current_mean)
    "CONV-01": (2.0, 35.0, 4.5),
    "CONV-02": (2.1, 34.5, 4.6),
    "AMR-05":  (1.5, 30.0, 3.2),
    "AMR-12":  (1.6, 30.5, 3.3),
    "CRANE-03": (3.0, 40.0, 6.0),
}

START = datetime(2026, 8, 1, 6, 0, 0)
INTERVAL_MIN = 15         # one reading every 15 minutes
DURATION_HOURS = 48       # 2 days of data


def make_reading(eq_id, t, drift_offset=0.0, spike=False):
    v_mean, temp_mean, cur_mean = BASELINES[eq_id]

    vibration = v_mean + drift_offset + random.gauss(0, 0.08)
    temperature = temp_mean + drift_offset * 2 + random.gauss(0, 0.5)
    current = cur_mean + drift_offset * 0.5 + random.gauss(0, 0.05)

    if spike:
        vibration += random.uniform(3.0, 5.0)
        temperature += random.uniform(8.0, 15.0)
        current += random.uniform(1.5, 3.0)

    return {
        "timestamp": t.isoformat(),
        "equipment_id": eq_id,
        "vibration": round(vibration, 3),
        "temperature": round(temperature, 2),
        "current_draw": round(current, 3),
    }


def generate():
    rows = []
    steps = int(DURATION_HOURS * 60 / INTERVAL_MIN)

    for eq_id in EQUIPMENT_IDS:
        drift = 0.0
        # pick 1-2 random spike moments per equipment
        spike_indices = set(random.sample(range(20, steps - 5), k=2))
        # CRANE-03 gets a slow drift (bearing wear) starting halfway through
        drifting = eq_id == "CRANE-03"

        for i in range(steps):
            t = START + timedelta(minutes=i * INTERVAL_MIN)

            if drifting and i > steps // 2:
                drift += 0.01  # slow degradation, e.g. worn bearing

            is_spike = i in spike_indices
            rows.append(make_reading(eq_id, t, drift_offset=drift, spike=is_spike))

    return rows


def main():
    rows = generate()
    out_path = "data/sensor_readings.csv"
    fieldnames = ["timestamp", "equipment_id", "vibration", "temperature", "current_draw"]

    with open(out_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Generated {len(rows)} readings for {len(EQUIPMENT_IDS)} equipment units.")
    print(f"Saved to {out_path}")


if __name__ == "__main__":
    main()
