import joblib
import pandas as pd
from pathlib import Path
from sklearn.ensemble import IsolationForest

from src.features.feature_engineering import FeatureEngineer


class AnomalyModelTrainer:
    def __init__(
        self,
        data_path="data/processed/cleaned_metrics.csv",
        model_path="models/anomaly_model.pkl",
    ):
        self.data_path = Path(data_path)
        self.model_path = Path(model_path)
        self.engineer = FeatureEngineer()

    def train(self):
        if not self.data_path.exists():
            raise FileNotFoundError(
                f"Dataset not found: {self.data_path}"
            )

        data = pd.read_csv(self.data_path)
        data = self.engineer.create_features(data)

        columns = self.engineer.get_feature_columns()
        X = data[columns].copy()

        if len(X) < 10:
            raise ValueError("At least 10 records are required.")

        model = IsolationForest(
            n_estimators=200,
            contamination=0.05,
            random_state=42,
        )

        model.fit(X)

        self.model_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        joblib.dump(
            {"model": model, "features": columns},
            self.model_path,
        )

        print("Model training completed successfully.")
        print(f"Training records: {len(X)}")
        print(f"Features: {len(columns)}")
        print(f"Model saved to: {self.model_path}")

        return model


if __name__ == "__main__":
    trainer = AnomalyModelTrainer()
    trainer.train()
