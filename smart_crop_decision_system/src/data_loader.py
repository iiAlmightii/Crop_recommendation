# src/data_loader.py
import pandas as pd
from pathlib import Path

def load_upag_karnataka(csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    # normalize columns
    cols = {c.lower(): c for c in df.columns}
    # try common state column names
    state_col = None
    for cand in ("state", "state_name", "State"):
        if cand.lower() in cols:
            state_col = cols[cand.lower()]
            break
    if not state_col:
        raise ValueError("Could not find state column in UPAG CSV")
    # filter Karnataka rows only
    df_karnataka = df[df[state_col].astype(str).str.contains("Karnataka", case=False, na=False)].copy()
    # optionally filter crop == 'Ragi' / 'Finger millet'
    crop_col = None
    for cand in ("crop", "Crop", "CROP", "commodity"):
        if cand.lower() in cols:
            crop_col = cols[cand.lower()]
            break
    if crop_col:
        df_karnataka_ragi = df_karnataka[df_karnataka[crop_col].astype(str).str.contains("ragi|finger millet|eleusine", case=False, na=False)]
    else:
        df_karnataka_ragi = df_karnataka
    return df_karnataka_ragi
