# ndvi_stats.py
import os
import sys
import numpy as np
import rasterio
import rasterio.plot
import matplotlib.pyplot as plt
from glob import glob
import json

def read_ndvi(path):
    with rasterio.open(path) as src:
        arr = src.read(1)
        profile = src.profile
        nodata = src.nodata
    return arr, nodata, profile

def mask_invalid(ndvi_arr, nodata=None, valid_range=(-1.0, 1.0)):
    mask = np.zeros_like(ndvi_arr, dtype=bool)
    if nodata is not None:
        mask |= (ndvi_arr == nodata)
    mask |= (ndvi_arr < valid_range[0]) | (ndvi_arr > valid_range[1])
    return np.ma.masked_array(ndvi_arr, mask=mask)

def mean_stats(masked_arr):
    if masked_arr.count() == 0:
        return {"mean": None, "median": None, "std": None, "count": 0}
    return {
        "mean": float(masked_arr.mean()),
        "median": float(np.ma.median(masked_arr)),
        "std": float(masked_arr.std()),
        "count": int(masked_arr.count())
    }

def compute_baseline_from_folder(folder, geojson_path=None):
    files = sorted(glob(os.path.join(folder, "*.tif")))
    if not files:
        raise FileNotFoundError("No TIFFs found in baseline folder: " + folder)
    means = []
    for f in files:
        arr, nodata, _ = read_ndvi(f)
        if geojson_path:
            arr = mask_with_geojson(arr, f, geojson_path)
        masked = mask_invalid(arr, nodata)
        stats = mean_stats(masked)
        if stats["mean"] is not None:
            means.append(stats["mean"])
    if not means:
        return None
    return float(np.mean(means))

def compute_anomaly(current_mean, baseline_mean):
    if baseline_mean is None or current_mean is None:
        return None
    pct_change = ((current_mean - baseline_mean) / baseline_mean) * 100.0
    return float(pct_change)

def plot_ndvi(arr, masked_arr, out_png="ndvi_plot.png"):
    plt.figure(figsize=(8,6))
    rasterio.plot.show(masked_arr, cmap="RdYlGn", vmin=-0.2, vmax=0.9)
    plt.title("NDVI (masked)")
    plt.colorbar()
    plt.savefig(out_png, bbox_inches="tight", dpi=150)
    print("Saved plot:", out_png)
    plt.close()

def mask_with_geojson(arr, tif_path, geojson_path):
    import rasterio
    import rasterio.mask
    import json
    with rasterio.open(tif_path) as src:
        with open(geojson_path) as gj:
            shapes = [json.load(gj)]
        out_image, out_transform = rasterio.mask.mask(src, shapes, crop=True)
        return out_image[0]

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("ndvi_tif", help="Path to NDVI GeoTIFF (float32)")
    parser.add_argument("--baseline-val", type=float, default=None, help="Baseline mean NDVI (float)")
    parser.add_argument("--baseline-folder", type=str, default=None, help="Folder of historical NDVI tifs to compute baseline")
    parser.add_argument("--geojson", type=str, default=None, help="GeoJSON file for district polygon masking")
    parser.add_argument("--plot", action="store_true", help="Save a PNG visualization")
    parser.add_argument("--out-csv", type=str, default=None, help="CSV file to append results to")
    args = parser.parse_args()

    ndvi_path = args.ndvi_tif
    if not os.path.exists(ndvi_path):
        print("File not found:", ndvi_path); sys.exit(1)

    arr, nodata, profile = read_ndvi(ndvi_path)
    if args.geojson:
        arr = mask_with_geojson(arr, ndvi_path, args.geojson)
    masked = mask_invalid(arr, nodata)
    stats = mean_stats(masked)
    print("NDVI stats:", stats)

    baseline = args.baseline_val
    if args.baseline_folder:
        try:
            baseline = compute_baseline_from_folder(args.baseline_folder, args.geojson)
            print("Computed baseline mean NDVI from folder:", baseline)
        except Exception as e:
            print("Baseline folder error:", e)

    anomaly_pct = compute_anomaly(stats["mean"], baseline) if baseline is not None else None
    print("Baseline:", baseline, "Anomaly % (current vs baseline):", anomaly_pct)

    if args.plot:
        plot_ndvi(arr, masked)

    # Save to CSV if requested
    if args.out_csv:
        import csv
        row = [os.path.basename(ndvi_path), stats["mean"], baseline, anomaly_pct]
        header = ["file", "mean_ndvi", "baseline", "anomaly_pct"]
        write_header = not os.path.exists(args.out_csv)
        with open(args.out_csv, "a", newline="") as f:
            writer = csv.writer(f)
            if write_header:
                writer.writerow(header)
            writer.writerow(row)
        print("Appended to", args.out_csv)

    # print a short recommendation for the disease engine
    if anomaly_pct is not None:
        if anomaly_pct <= -15:
            print(">>> NDVI drop <= -15%: HIGH concern (consider escalation in blast/other stress checks).")
        elif anomaly_pct <= -10:
            print(">>> NDVI drop <= -10%: MEDIUM- HIGH concern (trigger scouting).")
        elif anomaly_pct <= -5:
            print(">>> NDVI drop <= -5%: MEDIUM concern (monitor).")
        else:
            print(">>> NDVI near baseline: Low concern.")
