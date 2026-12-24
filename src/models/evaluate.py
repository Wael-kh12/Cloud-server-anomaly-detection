import pandas as pd
from pathlib import Path

from src.models.predict import AnomalyPredictor


class ModelEvaluator:
    def __init__(self):
        self.data_path = Path("data/raw/server_metrics.csv")
        self.report_path = Path("reports/evaluation_report.md")
        self.results_path = Path("reports/anomaly_predictions.csv")

    def evaluate(self):
        if not self.data_path.exists():
            raise FileNotFoundError("Dataset not found.")

        data = pd.read_csv(self.data_path)
        predictor = AnomalyPredictor()
        results = predictor.predict(data)

        total = len(results)
        anomalies = int((results["status"] == "Anomaly").sum())
        normal = int((results["status"] == "Normal").sum())

        anomaly_rate = (anomalies / total * 100) if total else 0
        mean_score = results["anomaly_score"].mean()

        self.report_path.parent.mkdir(parents=True, exist_ok=True)

        results.to_csv(self.results_path, index=False)

        report = f"""# Anomaly Detection Evaluation Report

## Dataset Summary
- Total records: {total}
- Normal records: {normal}
- Anomalous records: {anomalies}
- Anomaly rate: {anomaly_rate:.2f}%

## Model Analysis
- Model: Isolation Forest
- Features used: {len(predictor.feature_columns)}
- Mean anomaly score: {mean_score:.6f}

## Output Files
- Predictions: reports/anomaly_predictions.csv
- Evaluation report: reports/evaluation_report.md

## Evaluation Limitations
This is an unsupervised anomaly detection model.
Ground-truth labels are not available, so accuracy,
precision, and recall cannot be reliably calculated.
"""

        self.report_path.write_text(report, encoding="utf-8")

        print("Model evaluation completed.")
        print(f"Total records: {total}")
        print(f"Normal records: {normal}")
        print(f"Anomalies detected: {anomalies}")
        print(f"Anomaly rate: {anomaly_rate:.2f}%")
        print(f"Mean anomaly score: {mean_score:.6f}")
        print(f"Report saved to: {self.report_path}")
        print(f"Predictions saved to: {self.results_path}")

        return results


if __name__ == "__main__":
    evaluator = ModelEvaluator()
    evaluator.evaluate()
