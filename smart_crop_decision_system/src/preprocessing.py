"""Preprocessing utilities: load data, encode and scale features, create training set."""
from typing import Tuple, Dict
import pandas as pd
import numpy as np
import os
from sklearn.preprocessing import OneHotEncoder, StandardScaler, LabelEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
import joblib


def load_crop_recommendation(path: str) -> pd.DataFrame:
    """Load crop recommendation CSV. Accepts the dataset attached in workspace by default.

    The default path if not provided will look for the file two levels up named
    'Crop recommendation dataset.csv'.
    """
    if not path:
        path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'Crop recommendation dataset.csv'))
    df = pd.read_csv(path)
    return df


def encode_and_scale(df: pd.DataFrame) -> Tuple[Pipeline, pd.DataFrame]:
    """Return a fitted pipeline (transformer) and transformed DataFrame X.

    Categorical: SOIL, SEASON (if present)
    Numeric: SOIL_PH, N, P, K, TEMP, WATERREQUIRED, RELATIVE_HUMIDITY, CROPDURATION
    """
    # normalize column names
    colmap = {c: c.strip() for c in df.columns}
    df = df.rename(columns=colmap)
    # determine feature columns
    cat_cols = []
    for c in ['SOIL', 'SEASON']:
        if c in df.columns:
            cat_cols.append(c)
    num_cols = [c for c in ['SOIL_PH', 'N', 'P', 'K', 'TEMP', 'WATERREQUIRED', 'RELATIVE_HUMIDITY', 'CROPDURATION'] if c in df.columns]

    # simple imputation: fill numeric with median
    df[num_cols] = df[num_cols].fillna(df[num_cols].median())

    ct = ColumnTransformer([
        ('ohe', OneHotEncoder(handle_unknown='ignore'), cat_cols),
        ('num', StandardScaler(), num_cols)
    ], remainder='drop')

    pipeline = Pipeline([('ct', ct)])
    X = pipeline.fit_transform(df)

    # convert X back to DataFrame for convenience (feature names best-effort)
    try:
        ohe = pipeline.named_steps['ct'].named_transformers_['ohe']
        ohe_cols = list(ohe.get_feature_names_out(cat_cols))
    except Exception:
        ohe_cols = []
    feature_names = ohe_cols + num_cols
    X_df = pd.DataFrame(X.toarray() if hasattr(X, 'toarray') else X, columns=feature_names)
    return pipeline, X_df


def create_training_set(df: pd.DataFrame) -> Tuple[object, np.ndarray, np.ndarray]:
    """Prepare X, y and label encoder. For ragi-focused system, use yield prediction as target.

    Since all data is ragi, we'll predict yield based on conditions.
    Returns: (pipeline_dict, X, y)
    pipeline_dict contains: pipeline (transform), label_encoder (not used for regression)
    """
    # For ragi yield prediction, we'll create a synthetic yield target based on conditions
    # This simulates the digital twin approach mentioned in user requirements
    np.random.seed(42)
    base_yield = 15.0  # Base yield in kg/ha

    # Yield modifiers based on conditions
    yield_modifier = (
        (df['SOIL_PH'] - 6.0) * 0.5 +  # Optimal pH around 6.0
        (df['N'] / 40.0) * 2.0 +        # Nitrogen contribution
        (df['P'] / 30.0) * 1.5 +        # Phosphorus contribution
        (df['K'] / 30.0) * 1.0 +        # Potassium contribution
        (df['WATERREQUIRED'] / 1000.0) * 1.0 +  # Water availability
        np.random.normal(0, 2.0, len(df))  # Random variation
    )

    y = np.maximum(base_yield + yield_modifier, 5.0)  # Minimum yield of 5 kg/ha

    pipeline, X_df = encode_and_scale(df)

    # For regression, we don't need label encoder
    pipeline_dict = {'pipeline': pipeline, 'label_encoder': None, 'feature_names': list(X_df.columns)}
    return pipeline_dict, X_df.values, y


def save_pipeline_artifacts(obj: dict, path: str):
    joblib.dump(obj, path)


def load_pipeline_artifacts(path: str) -> dict:
    return joblib.load(path)
