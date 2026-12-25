from src.monitoring.anomaly_detector import AnomalyDetector


def test_normal_metrics():
    detector = AnomalyDetector()
    result = detector.detect({
        "cpu_percent": 40,
        "memory_percent": 50,
        "disk_percent": 60
    })
    assert result["status"] == "Normal"
    assert result["alerts"] == []


def test_high_cpu_usage():
    detector = AnomalyDetector()
    result = detector.detect({
        "cpu_percent": 90,
        "memory_percent": 50,
        "disk_percent": 60
    })
    assert "High CPU Usage" in result["alerts"]


def test_high_memory_usage():
    detector = AnomalyDetector()
    result = detector.detect({
        "cpu_percent": 40,
        "memory_percent": 95,
        "disk_percent": 60
    })
    assert "High Memory Usage" in result["alerts"]


def test_high_disk_usage():
    detector = AnomalyDetector()
    result = detector.detect({
        "cpu_percent": 40,
        "memory_percent": 50,
        "disk_percent": 95
    })
    assert "High Disk Usage" in result["alerts"]


def test_ai_anomaly():
    detector = AnomalyDetector()
    result = detector.detect({
        "cpu_percent": 40,
        "memory_percent": 50,
        "disk_percent": 60
    }, ai_status="Anomaly")
    assert result["status"] == "Anomaly"
    assert "AI Anomaly Detected" in result["alerts"]
