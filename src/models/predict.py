import joblib
import pandas as pd
from pathlib import Path

from src.features.feature_engineering import FeatureEngineer


class AnomalyPredictor:
    def __init__(self, model_path="models/anomaly_model.pkl"):
        self.model_path = Path(model_path)
        self.engineer = FeatureEngineer()

        if not self.model_path.exists():
            raise FileNotFoundError("Model not found. Train the model first.")

        saved = joblib.load(self.model_path)
        self.model = saved["model"]
        self.feature_columns = saved["features"]

    def predict(self, data):
        data = self.engineer.create_features(data)
        X = data[self.feature_columns]

        predictions = self.model.predict(X)
        scores = self.model.decision_function(X)

        results = data.copy()
        results["anomaly_prediction"] = predictions
        results["anomaly_score"] = scores
        results["status"] = results["anomaly_prediction"].map({
            1: "Normal",
            -1: "Anomaly",
        })

        return results


if __name__ == "__main__":
    data = pd.read_csv("data/processed/cleaned_metrics.csv")
    predictor = AnomalyPredictor()
    results = predictor.predict(data)

    print("Anomaly prediction completed.")
    print(f"Total records: {len(results)}")
    print(
        f"Detected anomalies: "
        f"{(results['status'] == 'Anomaly').sum()}"
    )
    print(results[
        ["cpu_percent", "memory_percent", "disk_percent",
         "status", "anomaly_score"]
    ].head())
