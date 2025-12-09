"""Economic viability calculations: revenue, costs, profit."""
from typing import Dict, Optional
import os
import pandas as pd
import numpy as np
from .utils import load_csv_safely



# --- Karnataka Ragi Economic Engine ---
import pandas as pd

class EconomicEngine:
    def __init__(self, upag_df: pd.DataFrame):
        # assume df already filtered to Karnataka ragi rows
        self.state_crop_df = upag_df.copy()

    def _get_latest_yield_district(self, district):
        # group by district and year -> latest estimate
        if "district" in self.state_crop_df.columns:
            df = self.state_crop_df[self.state_crop_df["district"].str.contains(district, case=False, na=False)]
            if df.empty:
                return None
            # assume a 'year' and 'yield' columns exist
            df_sorted = df.sort_values("year", ascending=False)
            return df_sorted.iloc[0].to_dict()
        return None

    def calculate_economic_viability(self, district, msp_per_qtl, processing=False):
        latest = self._get_latest_yield_district(district)
        if not latest:
            return {"error": "No data for district"}
        # simple calculation: expected income per ha
        yield_qtl_per_ha = latest.get("yield_qtl_per_ha") or latest.get("yield")
        if yield_qtl_per_ha is None:
            return {"error": "Yield missing"}
        gross_income = yield_qtl_per_ha * (msp_per_qtl)
        if processing:
            # subtract processing cost (example)
            net = gross_income - 3690.5  # example
        else:
            net = gross_income
        return {"district": district, "gross_income": gross_income, "net_income": net}
