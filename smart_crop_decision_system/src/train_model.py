"""Train RandomForestRegressor for ragi yield prediction and save artifacts."""
import os
import argparse
import joblib
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, r2_score
import numpy as np

from .preprocessing import load_crop_recommendation, create_training_set


def train(data_path: str, save_path: str = None, random_state: int = 42):
    df = load_crop_recommendation(data_path)
    pipeline_dict, X, y = create_training_set(df)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=random_state)
    regressor = RandomForestRegressor(n_estimators=200, random_state=random_state)
    regressor.fit(X_train, y_train)

    y_pred = regressor.predict(X_test)
    mse = mean_squared_error(y_test, y_pred)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_test, y_pred)
    print(f"Train complete. Test RMSE: {rmse:.4f} kg/ha, R²: {r2:.4f}")

    artifacts = {
        'model': regressor,
        'pipeline': pipeline_dict['pipeline'],
        'label_encoder': pipeline_dict['label_encoder'],
        'feature_names': pipeline_dict['feature_names']
    }

    if save_path is None:
        save_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'models', 'crop_suitability_model.pkl'))
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    joblib.dump(artifacts, save_path)
    print(f"Artifacts saved to: {save_path}")
    return artifacts


def cli():
    parser = argparse.ArgumentParser(description='Train ragi yield prediction model')
    parser.add_argument('--data-path', default='', help='Path to crop recommendation CSV (default: workspace attached file)')
    parser.add_argument('--save-path', default='', help='Where to save model artifacts')
    args = parser.parse_args()
    # resolve defaults relative to this file
    data_path = args.data_path or os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', 'Crop recommendation dataset.csv'))
    save_path = args.save_path or os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'models', 'ragi_yield_model.pkl'))
    train(data_path, save_path)


if __name__ == '__main__':
    cli()
