# Ragi Yield Prediction and Digital Twin System

This project is a specialized Smart Crop Decision System focused on **Ragi (Finger Millet)** cultivation in Karnataka, India. It combines:

- **Agronomic yield prediction** (ML model trained on ragi-specific data)
- **Digital twin simulation** for Karnataka districts
- **Favorable condition analysis** for optimal ragi growth
- **Seasonal yield insights** and factor analysis
- **Economic viability** assessment
- **Environmental impact** evaluation
- **FastAPI endpoints** for predictions and recommendations

## Key Features

### Ragi-Specific Analysis
- **Yield Prediction**: Predicts ragi yield (kg/ha) based on soil, climate, and nutrient conditions
- **Favorable Conditions**: Analyzes optimal pH (5.5-7.5), temperature (15-25°C), and nutrient requirements
- **Seasonal Insights**: Kharif season optimization with detailed crop duration analysis
- **Factor Analysis**: Comprehensive breakdown of primary and secondary yield-affecting factors

### Digital Twin for Karnataka
- **District-specific modeling** with real weather data integration
- **Scenario simulation** for what-if analysis (nutrient changes, irrigation adjustments)
- **Real-time weather updates** via Open-Meteo API
- **Location-aware recommendations** for Karnataka districts

## Project Structure
```
smart_crop_decision_system/
  data/                 # market_price.csv, input_costs.csv (samples)
  models/               # trained ragi_yield_model.pkl saved here
  src/                  # source modules
    ├── agronomic_engine.py    # Ragi yield prediction
    ├── farm_twin.py          # Digital twin for Karnataka
    ├── ranking_engine.py     # Integrated scoring system
    ├── preprocessing.py      # Data processing for ragi
    ├── train_model.py        # Model training pipeline
    ├── utils.py             # Ragi analysis utilities
    └── api.py               # FastAPI endpoints
  notebooks/            # exploratory analysis notebooks
  main.py               # CLI entrypoint with ragi analysis
  requirements.txt
```

## Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Train Ragi Yield Model
```bash
python -m src.train_model --data-path "..\Crop recommendation dataset.csv"
```

### 3. Run Ragi Analysis CLI
```bash
python main.py
```
This will show:
- Ragi favorable conditions analysis
- Seasonal yield patterns
- Interactive yield prediction with recommendations

### 4. Start API Server
```bash
python main.py --serve
# or directly
uvicorn src.api:app --reload --host 0.0.0.0 --port 8000
```

## API Endpoints

- `POST /predict-live`: Live ragi yield prediction for Karnataka districts
  - Input: `{"district": "Bengaluru Urban", "season": "Kharif"}`
  - Returns: Weather data, economic analysis, yield predictions, and recommendations

## Ragi Farming Insights

### Optimal Conditions
- **Soil pH**: 5.5-7.5 (average from dataset: ~6.6)
- **Temperature**: 15-25°C (optimal range: 18-22°C)
- **Water Requirements**: 800-1200 mm (seasonal variation)
- **Nutrients**: N:30-40, P:20-30, K:20-30 kg/ha

### Seasonal Performance
- **Kharif Season**: Preferred season with optimal conditions
- **Crop Duration**: ~110-120 days depending on variety
- **Yield Range**: 5-25 kg/ha based on conditions

### Key Factors Affecting Yield
1. Soil pH and nutrient availability
2. Water management and irrigation
3. Temperature and humidity control
4. Timely sowing and pest management
5. Variety selection and soil type

## Digital Twin Features

The system includes a digital twin that:
- Fetches real-time weather data for Karnataka districts
- Simulates different farming scenarios
- Provides what-if analysis for nutrient optimization
- Integrates with yield prediction models

## Data Requirements

The system uses the `Crop recommendation dataset.csv` which contains:
- 1000 ragi-specific records
- Soil parameters (pH, nutrients, type)
- Climate data (temperature, humidity, rainfall)
- Seasonal information
- Crop duration and water requirements

## Notes

- Model trained specifically for ragi yield prediction using RandomForest regression
- Digital twin supports major Karnataka districts with accurate coordinates
- Economic analysis uses MSP rates and input cost calculations
- Environmental scoring considers sustainable farming practices

Ready to optimize your ragi farming! 🌾
