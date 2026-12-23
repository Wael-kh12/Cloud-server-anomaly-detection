from fastapi import FastAPI
from api.routes import router
app = FastAPI(
    title="Cloud Server Anomaly Detection API",
    description="AI-powered server performance anomaly detection system",
    version="1.0.0"
)
app.include_router(router, prefix="/api/v1")
@app.get("/")
def root():
    return {
        "project": "Cloud Server Anomaly Detection",
        "status": "running",
        "documentation": "/docs"
    }
