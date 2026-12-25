from pydantic import BaseModel, Field
from typing import Optional
class ServerMetrics(BaseModel):
    timestamp: str
    hostname: str
    platform: str
    cpu_percent: float = Field(ge=0, le=100)
    memory_percent: float = Field(ge=0, le=100)
    memory_used_mb: float = Field(ge=0)
    memory_total_mb: float = Field(gt=0)
    disk_percent: float = Field(ge=0, le=100)
    disk_used_gb: float = Field(ge=0)
    disk_total_gb: float = Field(gt=0)
    network_bytes_sent: float = Field(ge=0)
    network_bytes_received: float = Field(ge=0)
class PredictionResponse(BaseModel):
    hostname: str
    status: str
    anomaly_score: float
    cpu_percent: float
    memory_percent: float
    disk_percent: float
