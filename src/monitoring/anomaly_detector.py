class AnomalyDetector:
    def __init__(self, cpu_threshold=85, memory_threshold=90, disk_threshold=90):
        self.cpu_threshold = cpu_threshold
        self.memory_threshold = memory_threshold
        self.disk_threshold = disk_threshold

    def detect(self, metrics, ai_status=None):
        alerts = []

        if metrics["cpu_percent"] >= self.cpu_threshold:
            alerts.append("High CPU Usage")

        if metrics["memory_percent"] >= self.memory_threshold:
            alerts.append("High Memory Usage")

        if metrics["disk_percent"] >= self.disk_threshold:
            alerts.append("High Disk Usage")

        if ai_status == "Anomaly":
            alerts.append("AI Anomaly Detected")

        status = "Anomaly" if alerts else "Normal"

        return {
            "status": status,
            "alerts": alerts,
            "ai_status": ai_status or "Not Checked"
        }