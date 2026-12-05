from fastapi import FastAPI

from app.api.routes.health import router as health_router
from app.core.config import Settings

settings = Settings()
app = FastAPI(title=settings.app_name)
app.include_router(health_router)
app.include_router(health_router, prefix="/api/v1")


@app.get("/")
def welcome() -> dict[str, str]:
    return {"message": f"Welcome to {settings.app_name}"}
