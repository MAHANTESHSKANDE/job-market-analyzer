from datetime import datetime, timezone
from fastapi import APIRouter
from fastapi.responses import JSONResponse
from sqlalchemy import text
from app.database import engine
from app.utils.cache import redis_client
router = APIRouter(tags=["Health"])
@router.get("/health")
def health_check():
    database_status = "disconnected"
    redis_status = "disconnected"
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        database_status = "connected"
    except Exception:
        pass
    try:
        if redis_client.ping():
            redis_status = "connected"
    except Exception:
        pass
    healthy = (
        database_status == "connected"
        and redis_status == "connected"
    )
    return JSONResponse(
        status_code=200 if healthy else 503,
        content={
            "status": "healthy" if healthy else "degraded",
            "database": database_status,
            "redis": redis_status,
            "timestamp": datetime.now(
                timezone.utc
            ).isoformat()
        }
    )
