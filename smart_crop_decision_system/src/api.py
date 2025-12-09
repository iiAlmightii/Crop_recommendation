"""FastAPI application exposing prediction, yield-trends and crop-info endpoints."""
import sys
import os

# Ensure workspace root is in sys.path so imports like
# `from smart_crop_decision_system.src.utils import ...` work when uvicorn runs
root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
if root not in sys.path:
    sys.path.insert(0, root)


# --- Karnataka Ragi API ---
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from .locations import KARNATAKA_LOCATIONS
from .farm_twin import FarmDigitalTwin
from .data_loader import load_upag_karnataka
from .economic_engine import EconomicEngine
import os

app = FastAPI(title="Ragi-Karnataka API")

# Load and filter UPAG CSV for Karnataka Ragi rows at startup
data_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'Crop-Profile_-State-wise-Area,-Production-&-Yield-of-All-Crops,-(2020-21-to-2024-25).csv'))
try:
    upag_df = load_upag_karnataka(data_path)
    economic_engine = EconomicEngine(upag_df)
except Exception as e:
    upag_df = None
    economic_engine = None

class LivePredictRequest(BaseModel):
    district: str = "Bengaluru Urban"
    season: str = "Kharif"

@app.post("/predict-live")
def predict_live(body: LivePredictRequest):
    if body.district not in KARNATAKA_LOCATIONS:
        raise HTTPException(status_code=400, detail="District not allowed. Use Karnataka districts only.")
    twin = FarmDigitalTwin(district=body.district)
    twin.update_from_open_meteo()
    inputs = twin.to_user_inputs()
    # Example: use MSP for ragi (2024) in INR per quintal
    msp_per_qtl = 3846  # update as needed
    econ = economic_engine.calculate_economic_viability(body.district, msp_per_qtl)
    # Example disease risk stub
    risk = {"blast_risk": "low", "water_stress": "moderate"}
    return {"inputs": inputs, "economic": econ, "risk": risk}
