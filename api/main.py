from contextlib import asynccontextmanager
from fastapi import FastAPI
from api.database import init_db
from api.routes import router
@asynccontextmanager
async def lifespan(app):
    init_db()
    yield


app = FastAPI(lifespan=lifespan,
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
