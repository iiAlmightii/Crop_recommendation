import requests
import sys
import json

# Usage: python ndvi_fetch.py <access_token> <min_lon> <min_lat> <max_lon> <max_lat> <from_date> <to_date> <output_file>
# Example: python ndvi_fetch.py <token> 77.0 13.0 77.25 13.25 2024-07-01 2024-07-10 ndvi.tif

def fetch_ndvi(
    access_token,
    bbox,
    from_date,
    to_date,
    output_file="ndvi.tif",
    max_cloud=30
):
    evalscript = """
function setup() {
  return {
    input: [{
      bands: ["B04","B08","dataMask"],
      units: "REFLECTANCE"
    }],
    output: [
      {
        id: "ndvi",
        bands: 1,
        sampleType: "FLOAT32"
      }
    ]
  };
}

function evaluatePixel(sample) {
  let red = sample.B04;
  let nir = sample.B08;
  let ndvi = (nir + red) === 0 ? 0 : (nir - red) / (nir + red);
  return {
    ndvi: [ndvi]
  };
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
        "output": {
            "responses": [{
                "identifier": "ndvi",
                "format": {"type": "image/tiff"}
            }]
        },
        "evalscript": evalscript
    }
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    r = requests.post(
        "https://services.sentinel-hub.com/api/v1/process",
        json=payload,
        headers=headers
    )
    if r.status_code == 200:
        with open(output_file, "wb") as f:
            f.write(r.content)
        print(f"✔ NDVI saved as {output_file}")
    else:
        print(f"❌ Error: {r.status_code} {r.text}")

if __name__ == "__main__":
    if len(sys.argv) < 9:
        print("Usage: python ndvi_fetch.py <access_token> <min_lon> <min_lat> <max_lon> <max_lat> <from_date> <to_date> <output_file>")
        sys.exit(1)
    access_token = sys.argv[1]
    min_lon = float(sys.argv[2])
    min_lat = float(sys.argv[3])
    max_lon = float(sys.argv[4])
    max_lat = float(sys.argv[5])
    from_date = sys.argv[6]
    to_date = sys.argv[7]
    output_file = sys.argv[8]
    bbox = [min_lon, min_lat, max_lon, max_lat]
    fetch_ndvi(access_token, bbox, from_date, to_date, output_file)
