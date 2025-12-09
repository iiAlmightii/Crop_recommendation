"""Ranking engine that composes agronomic, economic and environmental engines."""
from typing import Dict, List
from .agronomic_engine import AgronomicEngine
from .economic_engine import EconomicEngine
from .environmental_engine import EnvironmentalEngine
from .utils import robust_minmax_scale
import pandas as pd
import os


class RankingEngine:
    def __init__(self, model_path: str = None):
        # engines
        from .data_loader import load_upag_karnataka
        base = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
        upag_path = os.path.join(base, 'Crop-Profile_-State-wise-Area,-Production-&-Yield-of-All-Crops,-(2020-21-to-2024-25).csv')
        upag_df = load_upag_karnataka(upag_path)
        self.agronomic = AgronomicEngine(model_path)
        self.economic = EconomicEngine(upag_df)
        self.environmental = EnvironmentalEngine()
        # crop list from crop recommendation dataset if available
        crop_csv = os.path.join(base, 'Crop recommendation dataset.csv')
        if os.path.exists(crop_csv):
            df = pd.read_csv(crop_csv)
            # try to find crop column
            if 'CROPS' in df.columns:
                self.crops = sorted(df['CROPS'].astype(str).unique())
            elif 'crop_name' in df.columns:
                self.crops = sorted(df['crop_name'].astype(str).unique())
            else:
                self.crops = []
        else:
            self.crops = []

    def _scale_scores(self, scores: List[float]) -> List[float]:
        s = pd.Series(scores)
        return list(robust_minmax_scale(s, feature_range=(0, 100)))

    def get_ranked_crops(self, user_inputs: Dict, top_n: int = 2) -> List[Dict]:
        # Predict ragi yield using agronomic engine
        yield_result = self.agronomic.predict_ragi_yield(
            soil_type=user_inputs.get('soil_type'),
            ph=user_inputs.get('ph'),
            nitrogen=user_inputs.get('nitrogen'),
            phosphorus=user_inputs.get('phosphorus'),
            potassium=user_inputs.get('potassium'),
            rainfall=user_inputs.get('rainfall'),
            temperature=user_inputs.get('temperature'),
            humidity=user_inputs.get('humidity'),
            season=user_inputs.get('season')
        )

        # Create scenarios for ragi cultivation
        scenarios = [
            {
                'name': 'Standard Ragi Cultivation',
                'yield': yield_result['predicted_yield_kg_per_ha'],
                'recommendations': yield_result.get('recommendations', [])
            },
            {
                'name': 'Optimized Ragi Cultivation',
                'yield': min(yield_result['predicted_yield_kg_per_ha'] * 1.15, 25.0),  # 15% improvement cap
                'recommendations': ['Increase fertilizer application', 'Improve irrigation', 'Consider soil amendment']
            }
        ]

        results = []
        for scenario in scenarios:
            # Convert yield to agronomic score (0-100)
            agr_score = min(100, max(0, (scenario['yield'] - 5) / 20 * 100))

            # Get economic viability for ragi
            econ = self.economic.calculate_economic_viability('ragi', user_inputs.get('state', 'Karnataka'))
            profit = econ.get('profit_per_ha') or 0.0
            econ_score = min(100, max(0, profit / 100))  # Scale profit to 0-100

            # Environmental impact
            env = self.environmental.calculate_environmental_impact('ragi', user_inputs.get('ph'))
            env_score = float(env.get('sustainability_rating', 80.0))

            final_score = 0.5 * agr_score + 0.3 * econ_score + 0.2 * env_score

            results.append({
                'crop': 'ragi',
                'scenario': scenario['name'],
                'predicted_yield_kg_per_ha': scenario['yield'],
                'agronomic_score': agr_score,
                'economic_score': econ_score,
                'environmental_score': env_score,
                'final_score': final_score,
                'recommendations': scenario['recommendations'],
                'profit_per_ha': profit
            })

        results = sorted(results, key=lambda x: x['final_score'], reverse=True)
        return results[:top_n]


def load_engine(model_path: str = None) -> RankingEngine:
    return RankingEngine(model_path)
