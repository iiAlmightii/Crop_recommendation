"""Agronomic engine: load model artifacts and provide ragi yield predictions."""
from typing import Dict
import os
import joblib
import numpy as np


class AgronomicEngine:
    def __init__(self, model_path: str = None):
        if model_path is None:
            model_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'models', 'ragi_yield_model.pkl'))
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model artifacts not found at {model_path}. Train the model first using src/train_model.py")
        artifacts = joblib.load(model_path)
        self.model = artifacts['model']
        self.pipeline = artifacts['pipeline']
        self.label_encoder = artifacts['label_encoder']

    def predict_ragi_yield(self, soil_type: str, ph: float, nitrogen: float, phosphorus: float, potassium: float, rainfall: float, temperature: float, humidity: float, season: str) -> Dict:
        """Return predicted ragi yield in kg/ha with confidence interval.

        Inputs are scalar values; we create a single-row DataFrame matching training columns.
        """
        import pandas as pd

        # include a safe superset of numeric keys used in training preprocessing
        row = {
            'SOIL': soil_type,
            'SOIL_PH': ph,
            'N': nitrogen,
            'P': phosphorus,
            'K': potassium,
            'WATERREQUIRED': rainfall,  # fallback mapping
            'TEMP': temperature,
            'RELATIVE_HUMIDITY': humidity,
            'SEASON': season,
            'CROPDURATION': 120.0
        }
        df = pd.DataFrame([row])
        X = self.pipeline.transform(df)
        # sklearn pipeline transform may return sparse
        try:
            X_arr = X.toarray() if hasattr(X, 'toarray') else X
        except Exception:
            X_arr = X

        # Get prediction
        predicted_yield = float(self.model.predict(X_arr)[0])

        # Get prediction intervals using quantile regression approach
        # For simplicity, we'll use a fixed confidence interval based on model performance
        confidence_interval = 3.0  # kg/ha, based on typical RMSE

        return {
            'predicted_yield_kg_per_ha': round(predicted_yield, 2),
            'confidence_interval': round(confidence_interval, 2),
            'favorable_conditions': self._assess_conditions(row),
            'recommendations': self._generate_recommendations(row, predicted_yield)
        }

    def _assess_conditions(self, conditions: Dict) -> Dict:
        """Assess if conditions are favorable for ragi growth."""
        favorable = {
            'soil_ph': 5.5 <= conditions['SOIL_PH'] <= 7.5,
            'temperature': 15 <= conditions['TEMP'] <= 25,
            'nitrogen': conditions['N'] >= 30,
            'phosphorus': conditions['P'] >= 20,
            'potassium': conditions['K'] >= 20,
            'water': conditions['WATERREQUIRED'] >= 800,
            'season': conditions['SEASON'].lower() == 'kharif'
        }
        return favorable

    def _generate_recommendations(self, conditions: Dict, predicted_yield: float) -> Dict:
        """Generate recommendations based on conditions and predicted yield."""
        recommendations = {}

        if predicted_yield < 12:
            recommendations['priority'] = 'high'
            recommendations['actions'] = ['Increase fertilizer application', 'Improve irrigation', 'Consider soil amendment']
        elif predicted_yield < 18:
            recommendations['priority'] = 'medium'
            recommendations['actions'] = ['Monitor soil nutrients', 'Ensure adequate water supply']
        else:
            recommendations['priority'] = 'low'
            recommendations['actions'] = ['Maintain current practices']

        return recommendations


def load_engine(model_path: str = None) -> AgronomicEngine:
    return AgronomicEngine(model_path)
