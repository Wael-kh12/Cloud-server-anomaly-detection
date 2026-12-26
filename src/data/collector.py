
import csv
import os
import time
import platform
import psutil
import requests

from pathlib import Path
from datetime import datetime, timezone

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


class ServerMetricsCollector:
    def __init__(self, interval=10, output_path="data/raw/server_metrics.csv",
                 api_url=None, request_timeout=10, retries=3):
        self.interval = interval
        self.output_path = Path(output_path)
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self.api_url = api_url or os.getenv("API_URL", "").strip()
        self.request_timeout = request_timeout
        self.retries = retries
        self.columns = [
            "timestamp", "hostname", "platform",
            "cpu_percent", "memory_percent",
            "memory_used_mb", "memory_total_mb",
            "disk_percent", "disk_used_gb",
            "disk_total_gb", "network_bytes_sent",
            "network_bytes_received"
        ]

    def collect_metrics(self):
        cpu = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage("/")
        network = psutil.net_io_counters()

        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "hostname": platform.node(),
            "platform": platform.system(),
            "cpu_percent": cpu,
            "memory_percent": memory.percent,
            "memory_used_mb": round(memory.used / (1024 ** 2), 2),
            "memory_total_mb": round(memory.total / (1024 ** 2), 2),
            "disk_percent": disk.percent,
            "disk_used_gb": round(disk.used / (1024 ** 3), 2),
            "disk_total_gb": round(disk.total / (1024 ** 3), 2),
            "network_bytes_sent": network.bytes_sent,
            "network_bytes_received": network.bytes_recv
        }

    def save_metrics(self, metrics):
        file_exists = (
            self.output_path.exists()
            and self.output_path.stat().st_size > 0
        )
        with self.output_path.open("a", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=self.columns)
            if not file_exists:
                writer.writeheader()
            writer.writerow(metrics)

    def send_metrics(self, metrics):
        if not self.api_url:
            return False

        url = self.api_url.rstrip("/")
        if not url.endswith("/api/v1/metrics"):
            url += "/api/v1/metrics"

        for attempt in range(self.retries):
            try:
                response = requests.post(
                    url,
                    json=metrics,
                    timeout=self.request_timeout
                )
                response.raise_for_status()
                return True
            except requests.RequestException as error:
                print(f"API attempt {attempt + 1} failed: {error}")
                if attempt + 1 < self.retries:
                    time.sleep(min(2 ** attempt, 4))

        return False

    def collect_continuously(self):
        print("Live server monitoring started.")
        print("CSV backup:", self.output_path)
        print("Cloud API:", self.api_url or "NOT CONFIGURED")

        while True:
            metrics = self.collect_metrics()
            self.save_metrics(metrics)
            sent = self.send_metrics(metrics)

            print(
                f"CPU={metrics['cpu_percent']}% | "
                f"Memory={metrics['memory_percent']}% | "
                f"Disk={metrics['disk_percent']}% | "
                f"Cloud={'SENT' if sent else 'NOT SENT'}"
            )
            time.sleep(self.interval)


if __name__ == "__main__":
    collector = ServerMetricsCollector(interval=10)
    collector.collect_continuously()
