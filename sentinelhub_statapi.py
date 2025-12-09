# sentinelhub_statapi.py
"""
Get mean NDVI for a bbox and date range using Sentinel Hub Statistical API (no GeoTIFF download needed).
Requires: pip install requests
"""
import requests
import sys
import json

def get_stat_ndvi(access_token, bbox, from_date, to_date, max_cloud=30):
    evalscript = """
//VERSION=3
function setup() {
  return {
    input: [{bands: ["B04", "B08", "dataMask"], units: "REFLECTANCE"}],
    output: [
      { id: "ndvi", bands: 1, sampleType: "FLOAT32" }
    ]
  };
}
function evaluatePixel(sample) {
  let red = sample.B04;
  let nir = sample.B08;
  let ndvi = (nir + red) === 0 ? 0 : (nir - red) / (nir + red);
  return { ndvi: [ndvi] };
}
"""
    payload = {
        "input": {
            "bounds": {"bbox": bbox},
            "data": [{
                "type": "S2L2A",
                "dataFilter": {
                    "timeRange": {
                        "from": f"{from_date}T00:00:00Z",
                        "to": f"{to_date}T23:59:59Z"
                    },
                    "maxCloudCoverage": max_cloud
                }
            }]
        },
        "aggregation": {
            "timeRange": {
                "from": f"{from_date}T00:00:00Z",
                "to": f"{to_date}T23:59:59Z"
            },
            "aggregationInterval": {"of": "P1D"},
            "evalscript": evalscript,
            "resx": 60,
            "resy": 60,
            "calculations": [{
                "id": "ndvi",
                "script": evalscript,
                "statistics": [{"stat": "mean"}]
            }]
        }
    }
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    url = "https://services.sentinel-hub.com/api/v1/statistics"
    r = requests.post(url, json=payload, headers=headers)
    if r.status_code == 200:
        print(json.dumps(r.json(), indent=2))
        return r.json()
    else:
        print(f"❌ Error: {r.status_code} {r.text}")
        return None

if __name__ == "__main__":
    if len(sys.argv) < 8:
        print("Usage: python sentinelhub_statapi.py <access_token> <min_lon> <min_lat> <max_lon> <max_lat> <from_date> <to_date>")
        sys.exit(1)
    access_token = sys.argv[1]
    min_lon = float(sys.argv[2])
    min_lat = float(sys.argv[3])
    max_lon = float(sys.argv[4])
    max_lat = float(sys.argv[5])
    from_date = sys.argv[6]
    to_date = sys.argv[7]
    bbox = [min_lon, min_lat, max_lon, max_lat]
    get_stat_ndvi(access_token, bbox, from_date, to_date)
