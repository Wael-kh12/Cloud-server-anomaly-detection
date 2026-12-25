from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_predict_endpoint():
    data = {
        "timestamp": "2026-12-25T18:00:00Z",
        "hostname": "test-server",
        "platform": "Linux",
        "cpu_percent": 45,
        "memory_percent": 60,
        "memory_used_mb": 6000,
        "memory_total_mb": 10000,
        "disk_percent": 50,
        "disk_used_gb": 50,
        "disk_total_gb": 100,
        "network_bytes_sent": 1000000,
        "network_bytes_received": 2000000,
    }
    response = client.post("/api/v1/predict", json=data)
    assert response.status_code == 200
    result = response.json()
    assert result["hostname"] == "test-server"
    assert "anomaly_score" in result


def test_predict_rejects_empty_data():
    response = client.post("/api/v1/predict", json={})
    assert response.status_code == 422
