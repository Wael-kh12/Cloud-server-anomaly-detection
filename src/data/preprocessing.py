import pandas as pd
from pathlib import Path
class DataPreprocessor:
    def __init__(self, raw_path="data/raw/server_metrics.csv", processed_path="data/processed/cleaned_metrics.csv"):
        self.raw_path = Path(raw_path)
        self.processed_path = Path(processed_path)
    def load_data(self):
        if not self.raw_path.exists() or self.raw_path.stat().st_size == 0:
            raise FileNotFoundError("Raw metrics file is missing or empty.")
        return pd.read_csv(self.raw_path)
    def clean_data(self, data):
        required_columns = [
            "timestamp", "hostname", "platform", "cpu_percent",
            "memory_percent", "memory_used_mb", "memory_total_mb",
            "disk_percent", "disk_used_gb", "disk_total_gb",
            "network_bytes_sent", "network_bytes_received"
        ]
        missing = [column for column in required_columns if column not in data.columns]
        if missing:
            raise ValueError(f"Missing columns: {missing}")
        data = data[required_columns].copy()
        data["timestamp"] = pd.to_datetime(data["timestamp"], errors="coerce", utc=True)
        numeric_columns = [
            "cpu_percent", "memory_percent", "memory_used_mb",
            "memory_total_mb", "disk_percent", "disk_used_gb",
            "disk_total_gb", "network_bytes_sent", "network_bytes_received"
        ]
        for column in numeric_columns:
            data[column] = pd.to_numeric(data[column], errors="coerce")
            data[column] = data[column].fillna(data[column].median())
        data = data.dropna(subset=["timestamp"])
        data = data.drop_duplicates()
        data = data[
            data["cpu_percent"].between(0, 100) &
            data["memory_percent"].between(0, 100) &
            data["disk_percent"].between(0, 100)
        ]
        return data
    def save_data(self, data):
        self.processed_path.parent.mkdir(parents=True, exist_ok=True)
        data.to_csv(self.processed_path, index=False)
        return self.processed_path
    def run(self):
        data = self.load_data()
        cleaned_data = self.clean_data(data)
        self.save_data(cleaned_data)
        return cleaned_data
if __name__ == "__main__":
    preprocessor = DataPreprocessor()
    result = preprocessor.run()
    print(f"Data preprocessing completed. Rows: {len(result)}")