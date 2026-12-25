from pathlib import Path
from src.data.collector import ServerMetricsCollector


def test_collector_initialization():
    collector = ServerMetricsCollector()
    assert collector.interval == 10
    assert collector.output_path is not None


def test_collect_metrics():
    collector = ServerMetricsCollector()
    metrics = collector.collect_metrics()

    assert isinstance(metrics, dict)

    required_fields = [
        "timestamp",
        "cpu_percent",
        "memory_percent",
        "disk_percent",
        "network_bytes_sent",
        "network_bytes_received",
    ]

    for field in required_fields:
        assert field in metrics


def test_save_metrics(tmp_path):
    collector = ServerMetricsCollector()
    collector.output_path = tmp_path / "test.csv"

    metrics = collector.collect_metrics()
    collector.save_metrics(metrics)

    assert collector.output_path.exists()
    assert collector.output_path.stat().st_size > 0
