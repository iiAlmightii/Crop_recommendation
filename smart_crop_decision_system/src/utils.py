"""Utility helpers for the project.

This module provides a tiny set of helpers that other engines expect:
- load_csv_safely(paths: list[str]) -> pd.DataFrame
- robust_minmax_scale(series, feature_range=(0,100)) -> numpy array-like

Keep implementations small and dependency minimal so tests/imports work.
"""
from __future__ import annotations
import os
from typing import List, Optional, Sequence, Tuple
import pandas as pd
import numpy as np


def load_csv_safely(paths: Sequence[str]) -> pd.DataFrame:
    """Try a list of paths and return the first existing CSV as a DataFrame.

    If none exist, return an empty DataFrame.
    """
    for p in paths:
        if not p:
            continue
        try:
            # expand user and normalize
            p_exp = os.path.expanduser(p)
            if os.path.exists(p_exp) and os.path.getsize(p_exp) > 0:
                try:
                    df = pd.read_csv(p_exp)
                    return df
                except Exception:
                    # try with encoding fallback
                    try:
                        df = pd.read_csv(p_exp, encoding='utf-8', engine='python')
                        return df
                    except Exception:
                        continue
        except Exception:
            continue
    # nothing found -> empty dataframe
    return pd.DataFrame()


def robust_minmax_scale(series: pd.Series, feature_range: Tuple[float, float] = (0.0, 100.0)) -> np.ndarray:
    """Scale numeric series to a feature_range robustly.

    - Handles constant series by returning the midpoint of feature_range.
    - Ignores NaNs (keeps them as NaN in the result).
    """
    if not isinstance(series, pd.Series):
        series = pd.Series(series)

    a, b = feature_range
    vals = series.astype(float)
    # preserve mask of NaNs
    mask = vals.isna()
    clean = vals[~mask]
    if clean.empty:
        # nothing numeric -> return zeros
        out = np.full(len(vals), (a + b) / 2.0)
        out[mask] = np.nan
        return out

    minv = clean.min()
    maxv = clean.max()
    if np.isclose(maxv, minv):
        # constant series - map to midpoint
        mid = (a + b) / 2.0
        out = np.full(len(vals), mid)
        out[mask] = np.nan
        return out

    # linearly scale
    scale = (b - a) / (maxv - minv)
    res = a + (vals - minv) * scale
    res[mask] = np.nan
    return res.to_numpy()


def analyze_ragi_conditions(df: pd.DataFrame) -> dict:
    """Analyze favorable conditions for ragi growth from dataset."""
    insights = {}

    # Soil pH analysis
    ph_stats = df['SOIL_PH'].describe()
    insights['optimal_ph_range'] = f"{ph_stats['25%']:.1f} - {ph_stats['75%']:.1f}"
    insights['ph_mean'] = f"{ph_stats['mean']:.2f}"

    # Nutrient analysis
    insights['nitrogen_range'] = f"{df['N'].min()} - {df['N'].max()} kg/ha"
    insights['phosphorus_range'] = f"{df['P'].min()} - {df['P'].max()} kg/ha"
    insights['potassium_range'] = f"{df['K'].min()} - {df['K'].max()} kg/ha"

    # Temperature analysis
    temp_stats = df['TEMP'].describe()
    insights['temperature_range'] = f"{temp_stats['min']:.1f} - {temp_stats['max']:.1f}°C"
    insights['optimal_temp_range'] = f"{temp_stats['25%']:.1f} - {temp_stats['75%']:.1f}°C"

    # Water requirements
    water_stats = df['WATERREQUIRED'].describe()
    insights['water_requirement_range'] = f"{water_stats['min']:.0f} - {water_stats['max']:.0f} mm"

    # Seasonal analysis
    seasonal = df.groupby('SEASON').agg({
        'TEMP': 'mean',
        'WATERREQUIRED': 'mean',
        'N': 'mean',
        'P': 'mean',
        'K': 'mean'
    }).round(2)
    insights['seasonal_conditions'] = seasonal.to_dict()

    return insights


def seasonal_yield_analysis(df: pd.DataFrame) -> dict:
    """Analyze seasonal yield patterns for ragi."""
    # Since we don't have actual yield data, we'll use crop duration as proxy
    seasonal_analysis = {}

    duration_by_season = df.groupby('SEASON')['CROPDURATION'].agg(['mean', 'min', 'max']).round(1)
    seasonal_analysis['crop_duration_days'] = duration_by_season.to_dict()

    # Soil type preferences by season
    soil_season = df.groupby(['SEASON', 'SOIL']).size().unstack(fill_value=0)
    seasonal_analysis['soil_preferences'] = soil_season.to_dict()

    # Water requirements by season
    water_by_season = df.groupby('SEASON')['WATERREQUIRED'].agg(['mean', 'std']).round(0)
    seasonal_analysis['water_requirements'] = water_by_season.to_dict()

    return seasonal_analysis


def get_ragi_factors_affecting_yield() -> dict:
    """Return key factors affecting ragi yield."""
    return {
        'primary_factors': [
            'Soil pH (optimal: 5.5-7.5)',
            'Nitrogen availability (30-40 kg/ha)',
            'Phosphorus availability (20-30 kg/ha)',
            'Potassium availability (20-30 kg/ha)',
            'Water availability (800-1200 mm)',
            'Temperature (15-25°C)',
            'Season (Kharif preferred)'
        ],
        'secondary_factors': [
            'Soil type (loamy preferred)',
            'Humidity levels',
            'Pest and disease management',
            'Timely sowing and harvesting'
        ],
        'yield_ranges': {
            'low': '5-12 kg/ha',
            'medium': '12-18 kg/ha',
            'high': '18-25 kg/ha'
        }
    }


__all__ = ["load_csv_safely", "robust_minmax_scale", "analyze_ragi_conditions", "seasonal_yield_analysis", "get_ragi_factors_affecting_yield"]
