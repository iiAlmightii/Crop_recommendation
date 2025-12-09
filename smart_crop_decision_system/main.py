"""Entry point for Smart Crop Decision System.

Provides CLI to enter soil/climate inputs or start API server.
"""
import argparse
import json
import sys
import os


def _ensure_pkg_path():
    # ensure package root on sys.path for imports when run as script
    root = os.path.abspath(os.path.join(os.path.dirname(__file__), '.'))
    if root not in sys.path:
        sys.path.insert(0, root)


def run_cli():
    _ensure_pkg_path()
    from src.ranking_engine import load_engine
    engine = load_engine()
    print('Enter inputs (or press enter to use defaults)')
    state = input('State [Karnataka]: ') or 'Karnataka'
    soil_type = input('Soil type [Loamy]: ') or 'Loamy'
    ph = float(input('Soil pH [6.8]: ') or 6.8)
    nitrogen = float(input('Nitrogen [90]: ') or 90)
    phosphorus = float(input('Phosphorus [40]: ') or 40)
    potassium = float(input('Potassium [42]: ') or 42)
    rainfall = float(input('Rainfall mm [1200]: ') or 1200)
    temperature = float(input('Temperature C [28]: ') or 28)
    humidity = float(input('Humidity % [75]: ') or 75)
    season = input('Season [Kharif]: ') or 'Kharif'

    user_inputs = {
        'state': state,
        'soil_type': soil_type,
        'ph': ph,
        'nitrogen': nitrogen,
        'phosphorus': phosphorus,
        'potassium': potassium,
        'rainfall': rainfall,
        'temperature': temperature,
        'humidity': humidity,
        'season': season,
    }
    ranked = engine.get_ranked_crops(user_inputs, top_n=10)
    print('\nTop crop recommendations:')
    for r in ranked:
        print(f"{r['crop']}: final_score={r['final_score']:.2f}, agr={r['agronomic_score']:.1f}, econ={r['economic_score']:.1f}, env={r['environmental_score']:.1f}, profit={r['profit_per_ha']}")


def serve_api():
    print('Starting API using uvicorn...')
    os.system('uvicorn src.api:app --reload --host 0.0.0.0 --port 8000')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--serve', action='store_true', help='Start FastAPI server')
    args = parser.parse_args()
    if args.serve:
        serve_api()
    else:
        run_cli()


if __name__ == '__main__':
    main()
