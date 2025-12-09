# src/farm_twin.py
import time
import random
from .locations import KARNATAKA_LOCATIONS
import requests  # pip install requests

class FarmDigitalTwin:
    def __init__(self, district: str = "Bengaluru Urban", variety: str = "GPU-28"):
        self.state = "Karnataka"
        self.district = district
        self.variety = variety  # only ragi varieties expected
        self.data = {}
        self.last_updated = 0.0

    def _get_lat_lon(self):
        loc = KARNATAKA_LOCATIONS.get(self.district)
        if not loc:
            loc = KARNATAKA_LOCATIONS["Bengaluru Urban"]
        return loc["lat"], loc["lon"]

    def update_from_open_meteo(self):
        lat, lon = self._get_lat_lon()
        url = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={lat}&longitude={lon}"
            "&current_weather=true&hourly=temperature_2m,relativehumidity_2m,precipitation"
        )
        res = requests.get(url, timeout=15).json()
        
        # adapt to actual response structure
        cur = res.get("current_weather", {})
        self.data["temperature"] = cur.get("temperature")
        # fallback: parse hourly arrays if needed
        # simulated soil values if sensor missing
        self.data.setdefault("ph", round(random.uniform(5.8, 7.5), 2))
        self.data.setdefault("nitrogen", random.randint(60, 120))
        self.data.setdefault("phosphorus", random.randint(20, 50))
        self.data.setdefault("potassium", random.randint(30, 60))
        self.last_updated = time.time()

    def to_user_inputs(self):
        return {
            "state": self.state,
            "district": self.district,
            "variety": self.variety,
            **self.data
        }

    def simulate_scenario(self, changes: dict):
        """Simulate what-if scenarios for ragi farming."""
        original_data = self.data.copy()
        for key, value in changes.items():
            self.data[key] = value

        # Return modified inputs for prediction
        result = self.to_user_inputs()

        # Restore original data
        self.data = original_data
        return result
