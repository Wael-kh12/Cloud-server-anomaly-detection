import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from streamlit_autorefresh import st_autorefresh
from src.models.predict import AnomalyPredictor
from src.monitoring.anomaly_detector import AnomalyDetector

st.set_page_config(page_title="Cloud AI Monitor", page_icon="📊", layout="wide")
st.title("Cloud Server Anomaly Detection")
st.caption("AI-Powered Live Server Monitoring Dashboard")
st_autorefresh(interval=10000, key="live_refresh")

data_path = Path("data/raw/server_metrics.csv")

if not data_path.exists():
    st.error("No live server metrics found.")
    st.stop()

try:
    data = pd.read_csv(data_path)

    if len(data) < 2:
        st.warning("Collecting server metrics. Please wait.")
        st.stop()

    predictor = AnomalyPredictor()
    results = predictor.predict(data)

    detector = AnomalyDetector()

    results["ai_status"] = results["status"]
    results["alerts"] = ""
    results["status"] = "Normal"

    for index, row in results.iterrows():
        detection = detector.detect(
            row.to_dict(),
            ai_status=row["ai_status"]
        )
        results.at[index, "status"] = detection["status"]
        results.at[index, "alerts"] = ", ".join(detection["alerts"])

except Exception as error:
    st.error(f"Dashboard error: {error}")
    st.stop()

latest = results.iloc[-1]
anomalies = results[results["status"] == "Anomaly"]

c1, c2, c3, c4 = st.columns(4)
c1.metric("CPU Usage", f"{latest['cpu_percent']:.1f}%")
c2.metric("Memory Usage", f"{latest['memory_percent']:.1f}%")
c3.metric("Disk Usage", f"{latest['disk_percent']:.1f}%")
c4.metric("AI Status", latest["ai_status"])

st.subheader("System Detection Status")
st.metric("Combined System Status", latest["status"])

if latest["alerts"]:
    st.warning(f"Active Alerts: {latest['alerts']}")
else:
    st.success("All monitoring checks are normal.")

st.subheader("AI Detection Summary")
m1, m2, m3 = st.columns(3)
m1.metric("Total Records", len(results))
m2.metric("Anomalies Detected", len(anomalies))
m3.metric("Latest Anomaly Score", f"{latest['anomaly_score']:.5f}")

st.subheader("Live Server Performance")

for column, label in [
    ("cpu_percent", "CPU Usage"),
    ("memory_percent", "Memory Usage"),
    ("disk_percent", "Disk Usage")
]:
    fig = px.line(results, x="timestamp", y=column, title=label)
    fig.update_layout(xaxis_title="Time", yaxis_title="Usage (%)")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("AI Anomaly Detection Results")
st.dataframe(
    results[[
        "timestamp", "cpu_percent", "memory_percent",
        "disk_percent", "ai_status", "status",
        "alerts", "anomaly_score"
    ]],
    use_container_width=True
)

if not anomalies.empty:
    st.warning(f"System detected {len(anomalies)} anomalous records.")
    st.subheader("Detected Anomalies")
    st.dataframe(anomalies, use_container_width=True)
else:
    st.success("No anomalies detected.")

st.caption(
    "Monitoring combines Isolation Forest AI detection "
    "with resource threshold alerts."
)
