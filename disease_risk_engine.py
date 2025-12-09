# disease_risk_engine.py

def compute_blast_risk(rainfall_14d, avg_rh, avg_temp, ndvi_drop_pct=None):
    """
    Returns: 'low', 'medium', 'high' risk string
    """
    score = 0
    if rainfall_14d is not None and rainfall_14d > 100:
        score += 1
    if avg_rh is not None and avg_rh > 85:
        score += 1
    if avg_temp is not None and 22 <= avg_temp <= 28:
        score += 1
    if ndvi_drop_pct is not None:
        if ndvi_drop_pct <= -15:
            score += 3
        elif ndvi_drop_pct <= -10:
            score += 2
        elif ndvi_drop_pct <= -5:
            score += 1
    if score >= 4:
        return "high"
    elif score >= 2:
        return "medium"
    else:
        return "low"

# Example usage:
if __name__ == "__main__":
    # Example: 120mm rain, 88% RH, 25C, -12% NDVI drop
    print(compute_blast_risk(120, 88, 25, -12))
