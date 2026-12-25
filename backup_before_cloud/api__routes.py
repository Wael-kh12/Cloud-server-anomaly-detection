from fastapi import APIRouter, HTTPException
import pandas as pd
from api.schemas import ServerMetrics, PredictionResponse
from src.models.predict import AnomalyPredictor
router = APIRouter()
predictor = None
def get_predictor():
    global predictor
    if predictor is None:
        try:
            predictor = AnomalyPredictor()
        except FileNotFoundError:
            raise HTTPException(status_code=503, detail="AI model is not trained.")
    return predictor
@router.get("/health")
def health():
    return {"status": "healthy", "service": "Anomaly Detection API"}
@router.post("/predict", response_model=PredictionResponse)
def predict(metrics: ServerMetrics):
    model = get_predictor()
    try:
        data = pd.DataFrame([metrics.model_dump()])
        result = model.predict(data).iloc[0]
        return PredictionResponse(
            hostname=str(result["hostname"]),
            status=str(result["status"]),
            anomaly_score=float(result["anomaly_score"]),
            cpu_percent=float(result["cpu_percent"]),
            memory_percent=float(result["memory_percent"]),
            disk_percent=float(result["disk_percent"])
        )
    except Exception as error:
        raise HTTPException(status_code=400, detail=str(error))
