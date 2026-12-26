from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session
import pandas as pd

from api.schemas import ServerMetrics, PredictionResponse
from api.database import (
    get_db, init_db, check_database,
    ServerMetric, PredictionRecord
)
from src.models.predict import AnomalyPredictor

router = APIRouter()
predictor = None


def get_predictor():
    global predictor
    if predictor is None:
        try:
            predictor = AnomalyPredictor()
        except FileNotFoundError:
            raise HTTPException(
                status_code=503,
                detail="AI model is not trained."
            )
    return predictor


@router.on_event("startup")
def startup():
    init_db()


@router.get("/health")
def health():
    try:
        check_database()
        return {
            "status": "healthy",
            "service": "Anomaly Detection API"
        }
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed."
        )


def process_metrics(metrics: ServerMetrics, db: Session):
    payload = metrics.model_dump()

    try:
        model = get_predictor()
        data = pd.DataFrame([payload])
        result = model.predict(data).iloc[0]

        metric = ServerMetric(**payload)
        db.add(metric)
        db.flush()

        prediction = PredictionRecord(
            metric_id=metric.id,
            hostname=str(result["hostname"]),
            status=str(result["status"]),
            anomaly_score=float(result["anomaly_score"])
        )
        db.add(prediction)
        db.commit()

        return PredictionResponse(
            hostname=str(result["hostname"]),
            status=str(result["status"]),
            anomaly_score=float(result["anomaly_score"]),
            cpu_percent=float(result["cpu_percent"]),
            memory_percent=float(result["memory_percent"]),
            disk_percent=float(result["disk_percent"])
        )

    except HTTPException:
        db.rollback()
        raise
    except Exception as error:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(error))


@router.post("/predict", response_model=PredictionResponse)
def predict(metrics: ServerMetrics, db: Session = Depends(get_db)):
    return process_metrics(metrics, db)


@router.post("/metrics", response_model=PredictionResponse)
def receive_metrics(metrics: ServerMetrics, db: Session = Depends(get_db)):
    return process_metrics(metrics, db)


@router.get("/metrics")
def latest_metrics(
    limit: int = Query(default=100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    statement = (
        select(ServerMetric, PredictionRecord)
        .outerjoin(
            PredictionRecord,
            PredictionRecord.metric_id == ServerMetric.id
        )
        .order_by(ServerMetric.id.desc())
        .limit(limit)
    )

    rows = db.execute(statement).all()

    return [
        {
            "id": metric.id,
            "timestamp": metric.timestamp,
            "hostname": metric.hostname,
            "platform": metric.platform,
            "cpu_percent": metric.cpu_percent,
            "memory_percent": metric.memory_percent,
            "memory_used_mb": metric.memory_used_mb,
            "memory_total_mb": metric.memory_total_mb,
            "disk_percent": metric.disk_percent,
            "disk_used_gb": metric.disk_used_gb,
            "disk_total_gb": metric.disk_total_gb,
            "network_bytes_sent": metric.network_bytes_sent,
            "network_bytes_received": metric.network_bytes_received,
            "status": prediction.status if prediction else None,
            "anomaly_score": prediction.anomaly_score if prediction else None
        }
        for metric, prediction in rows
    ]
