from fastapi import FastAPI
from app.core.config import settings

app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered retail operations copilot",
    version=settings.APP_VERSION,
)


@app.get("/")
def root():
    return {
        "message": "Welcome to RetailPilot AI"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }