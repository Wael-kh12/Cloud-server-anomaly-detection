
import os
import requests
import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv
from streamlit_autorefresh import st_autorefresh

load_dotenv()

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")

st.set_page_config(
    page_title="Cloud Server Anomaly Detection",
    page_icon="📊",
    layout="wide"
)

st_autorefresh(interval=10000, key="cloud_refresh")

st.title("Cloud Server Anomaly Detection")
st.caption("AI-Powered Live Server Monitoring Dashboard")

try:
    health = requests.get(f"{API_BASE_URL}/api/v1/health", timeout=10)
    health.raise_for_status()

    response = requests.get(
        f"{API_BASE_URL}/api/v1/metrics?limit=100",
        timeout=15
    )
    response.raise_for_status()
    records = response.json()

except requests.RequestException as error:
    st.error("Cannot connect to the monitoring API.")
    st.code(str(error))
    st.info("Check API_BASE_URL and make sure FastAPI is running.")
    st.stop()

if not records:
    st.warning("No server metrics have been received yet.")
    st.stop()

data = pd.DataFrame(records)
latest = data.iloc[0]

c1, c2, c3, c4 = st.columns(4)
c1.metric("CPU Usage", f"{latest['cpu_percent']:.1f}%")
c2.metric("Memory Usage", f"{latest['memory_percent']:.1f}%")
c3.metric("Disk Usage", f"{latest['disk_percent']:.1f}%")
c4.metric("AI Status", str(latest.get("status") or "Pending"))

st.subheader("System Information")
st.write(f"**Hostname:** {latest['hostname']}")
st.write(f"**Platform:** {latest['platform']}")
st.write(f"**Last Measurement:** {latest['timestamp']}")

status = str(latest.get("status") or "Pending").lower()
if status == "anomaly":
    st.error("AI detected an anomaly in server performance.")
elif status == "normal":
    st.success("Server performance is normal.")
else:
    st.info("AI prediction is not available for this measurement.")

st.subheader("Live Performance History")
chart_data = data.sort_values("timestamp")

for column, label in [
    ("cpu_percent", "CPU"),
    ("memory_percent", "Memory"),
    ("disk_percent", "Disk")
]:
    if column in chart_data:
        fig = px.line(
            chart_data,
            x="timestamp",
            y=column,
            title=f"{label} Usage Over Time",
            markers=True
        )
        st.plotly_chart(fig, use_container_width=True)

st.subheader("Recent Server Measurements")
st.dataframe(data, use_container_width=True, hide_index=True)
st.caption(f"Records displayed: {len(data)} | Auto-refresh: 10 seconds")
