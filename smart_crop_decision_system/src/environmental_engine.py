"""Environmental impact engine: water usage, soil compatibility, sustainability rating."""
from typing import Dict, Optional
import os
import pandas as pd
from .utils import load_csv_safely


class EnvironmentalEngine:
    def __init__(self, crop_recommendation_path: str = None):
        base = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
        self.crop_df = load_csv_safely([
            crop_recommendation_path or os.path.join(base, 'Crop recommendation dataset.csv'),
            crop_recommendation_path or os.path.join(base, 'data', 'crop_recommendation.csv'),
        ])

    def _lookup_water_requirement(self, crop: str) -> Optional[float]:
        if self.crop_df.empty:
            return None
        df = self.crop_df
        # try to find WATERREQUIRED or WATERREQUIRED column
        cand = [c for c in df.columns if 'WATER' in c.upper()]
        if cand:
            row = df[df[df.columns[0]].astype(str).str.contains(crop, case=False, na=False)]
            if not row.empty:
                try:
                    return float(row.iloc[0][cand[0]])
                except Exception:
                    return None
        return None

    def calculate_environmental_impact(self, crop: str, soil_ph: float) -> Dict:
        """Return water_consumption_liters_per_ha, water_efficiency_liters_per_kg, soil_ph_compatibility_score, sustainability_rating."""
        water_req = self._lookup_water_requirement(crop)
        # fallback average water requirement if unknown
        if water_req is None:
            water_req = 1500.0  # liters per ha placeholder

        # naive lookup for expected yield (we don't have yield here) - use 3 t/ha default
        expected_yield_t_per_ha = 3.0
        expected_yield_kg_per_ha = expected_yield_t_per_ha * 1000.0
        water_efficiency = water_req / expected_yield_kg_per_ha if expected_yield_kg_per_ha > 0 else None

        # soil pH compatibility: assume optimal pH for many crops is 6.0-7.5; score by distance
        optimal_low, optimal_high = 6.0, 7.5
        if soil_ph is None:
            soil_score = 50.0
        else:
            if optimal_low <= soil_ph <= optimal_high:
                soil_score = 100.0
            else:
                # penalty proportionate to distance (cap at 0)
                dist = min(abs(soil_ph - optimal_high), abs(soil_ph - optimal_low))
                soil_score = max(0.0, 100.0 - dist * 40.0)

        # sustainability rating: combine inverse water_req and pH compatibility
        # scale water_req to 0-100 where lower water -> higher score
        if water_req is None:
            water_score = 50.0
        else:
            # reasonable range 500 - 3000 -> map
            w = water_req
            w_score = max(0.0, min(1.0, (3000.0 - w) / (3000.0 - 500.0)))
            water_score = w_score * 100.0

        sustainability = 0.6 * water_score + 0.4 * soil_score

        return {
            'crop': crop,
            'water_consumption_liters_per_ha': water_req,
            'water_efficiency_liters_per_kg': water_efficiency,
            'soil_ph_compatibility_score': soil_score,
            'sustainability_rating': sustainability,
        }


def load_engine(**kwargs) -> EnvironmentalEngine:
    return EnvironmentalEngine(**kwargs)
