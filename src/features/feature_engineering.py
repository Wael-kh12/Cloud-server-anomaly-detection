import pandas as pd


class FeatureEngineer:
    def __init__(self):
        self.feature_columns = [
            "cpu_percent",
            "memory_percent",
            "disk_percent",
            "memory_used_mb",
            "disk_used_gb",
            "network_bytes_sent",
            "network_bytes_received",
            "network_sent_rate",
            "network_received_rate",
            "cpu_memory_ratio",
        ]

    def create_features(self, data):
        data = data.copy()

        data["timestamp"] = pd.to_datetime(
            data["timestamp"], utc=True
        )
        data = data.sort_values("timestamp").reset_index(drop=True)

        time_diff = data["timestamp"].diff().dt.total_seconds()
        time_diff = time_diff.replace(0, pd.NA)

        data["network_sent_rate"] = (
            data["network_bytes_sent"].diff() / time_diff
        )
        data["network_received_rate"] = (
            data["network_bytes_received"].diff() / time_diff
        )

        rate_columns = [
            "network_sent_rate",
            "network_received_rate",
        ]
        data[rate_columns] = data[rate_columns].fillna(0)

        data["cpu_memory_ratio"] = (
            data["cpu_percent"] / (data["memory_percent"] + 1)
        )

        data[self.feature_columns] = (
            data[self.feature_columns]
            .replace([float("inf"), float("-inf")], 0)
            .fillna(0)
        )

        return data

    def get_feature_columns(self):
        return self.feature_columns


if __name__ == "__main__":
    data = pd.read_csv("data/processed/cleaned_metrics.csv")
    engineer = FeatureEngineer()
    result = engineer.create_features(data)

    print("Feature engineering completed.")
    print(f"Total records: {len(result)}")
    print(f"Total features: {len(engineer.get_feature_columns())}")
    print(result[engineer.get_feature_columns()].head())
