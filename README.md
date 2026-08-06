# Picnic Predictive Maintenance × HSE Prototype

A small prototype showing how predictive maintenance on warehouse
equipment (conveyors, AMRs, cranes) delivers **two benefits at once**:

- **Circular economy**: catching equipment issues early avoids scrapped
  product, damaged parts, and unplanned replacements.
- **HSE**: the same anomaly signal is tagged with a safety severity
  level, so early warnings double as a safety early-warning system
  (e.g. a failing conveyor motor is both a waste risk *and* a
  jam/collision/injury risk).

## What's in this folder

```
picnic-predictive-hse/
├── generate_data.py       # creates synthetic sensor readings (with injected anomalies)
├── detect_anomalies.py    # rolling z-score anomaly detection -> maintenance tickets + severity
├── dashboard.html         # simple color-coded table view of the results
├── data/                  # generated sensor_readings.csv goes here
├── output/                # generated maintenance_tickets.json goes here
└── README.md
```

## How to run it

1. **Generate synthetic sensor data**
   ```
   python3 generate_data.py
   ```
   This creates `data/sensor_readings.csv` — 5 pieces of equipment,
   2 days of readings every 5 minutes, with a couple of random spikes
   and one slow drift (simulating worn bearings on CRANE-03).

2. **Run the anomaly detector**
   ```
   python3 detect_anomalies.py
   ```
   This creates `output/maintenance_tickets.json`. Each anomaly above
   the z-score threshold becomes a ticket with:
   - which sensor triggered it (vibration / temperature / current draw)
   - a z-score (how far from normal)
   - a safety severity: `low`, `medium`, or `high`
   - a maintenance action recommendation
   - a one-line note on the waste/CE angle

3. **View the dashboard**
   Open `dashboard.html` directly in a browser. If your browser blocks
   local file fetches, use the "Choose file" picker at the top and
   select `output/maintenance_tickets.json` manually.

## Tuning it

The detection logic is deliberately simple (rolling z-score, not ML)
so it's easy to explain in a pitch and easy to tune:

- `WINDOW` — how many past readings define "normal" (default 20)
- `Z_MEDIUM` / `Z_HIGH` — thresholds for severity tagging (default 2.5 / 4.0)

Swap in `sklearn.ensemble.IsolationForest` later if you want a more
robust multivariate detector — the ticket/severity output format
wouldn't need to change.

## Next steps (real deployment)

- Replace `generate_data.py` with a real sensor feed (IoT/PLC data)
- Feed `maintenance_tickets.json` into the existing CMMS/ticketing tool
  instead of a flat file
- Log false positives/negatives to tune thresholds over time
- Correlate ticket history with actual safety incident logs to
  validate the HSE angle with real data
