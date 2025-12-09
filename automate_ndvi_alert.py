# automate_ndvi_alert.py
"""
Automate weekly NDVI fetch, anomaly calculation, and alerting (prints to console, can be extended to email/SMS).
"""
import os
import datetime
import subprocess
import csv

# Config
ACCESS_TOKEN = os.environ.get("SENTINELHUB_TOKEN") or "<your_token_here>"
BBOX = [77.0, 13.0, 77.25, 13.25]  # Example: Tumakuru
DISTRICT = "Tumakuru"
BASELINE_VAL = 0.52  # Replace with your baseline
NDVI_TIF = "ndvi_latest.tif"
NDVI_STATS_CSV = "ndvi_timeseries.csv"

# 1. Fetch NDVI for last 7 days
end = datetime.date.today()
start = end - datetime.timedelta(days=7)
from_date = start.strftime("%Y-%m-%d")
to_date = end.strftime("%Y-%m-%d")

print(f"Fetching NDVI for {DISTRICT} {from_date} to {to_date}")
cmd = [
    "python", "ndvi_fetch.py", ACCESS_TOKEN,
    str(BBOX[0]), str(BBOX[1]), str(BBOX[2]), str(BBOX[3]),
    from_date, to_date, NDVI_TIF
]
subprocess.run(cmd, check=True)

# 2. Compute mean NDVI and anomaly
print("Computing NDVI stats and anomaly...")
cmd2 = [
    "python", "ndvi_stats.py", NDVI_TIF,
    "--baseline-val", str(BASELINE_VAL),
    "--out-csv", NDVI_STATS_CSV
]
subprocess.run(cmd2, check=True)

# 3. Read anomaly and print alert
with open(NDVI_STATS_CSV) as f:
    last = list(csv.DictReader(f))[-1]
    anomaly = float(last["anomaly_pct"])
    print(f"NDVI anomaly for {DISTRICT}: {anomaly:.1f}% vs baseline {BASELINE_VAL}")
    if anomaly <= -15:
        print(f"ALERT: HIGH NDVI drop in {DISTRICT}! Escalate blast/drought checks.")
    elif anomaly <= -10:
        print(f"ALERT: MEDIUM-HIGH NDVI drop in {DISTRICT}. Trigger field scouting.")
    elif anomaly <= -5:
        print(f"ALERT: MEDIUM NDVI drop in {DISTRICT}. Monitor closely.")
    else:
        print(f"NDVI normal in {DISTRICT}.")
