import csv
import time
import platform
import psutil
from pathlib import Path
from datetime import datetime, timezone

class ServerMetricsCollector:
    def __init__(self, interval=10, output_path="data/raw/server_metrics.csv"):
        self.interval = interval
        self.output_path = Path(output_path)
        self.output_path.parent.mkdir(parents=True, exist_ok=True)

    def collect_metrics(self):
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage("/")
        network = psutil.net_io_counters()
        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "hostname": platform.node(),
            "platform": platform.system(),
            "cpu_percent": cpu_percent,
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
        file_exists = self.output_path.exists() and self.output_path.stat().st_size > 0
        with self.output_path.open("a", newline="") as file:
            writer = csv.DictWriter(file, fieldnames=metrics.keys())
            if not file_exists:
                writer.writeheader()
            writer.writerow(metrics)

    def collect_continuously(self):
        print("Live server monitoring started.")
        while True:
            metrics = self.collect_metrics()
            self.save_metrics(metrics)
            print(f"Saved metrics: CPU={metrics['cpu_percent']}% | Memory={metrics['memory_percent']}% | Disk={metrics['disk_percent']}%")
            time.sleep(self.interval)

if __name__ == "__main__":
    collector = ServerMetricsCollector(interval=10)
    collector.collect_continuously()
