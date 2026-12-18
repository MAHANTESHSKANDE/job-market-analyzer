import asyncio
from fastapi import (
    APIRouter,
    WebSocket,
    WebSocketDisconnect
)
from app.config import settings
from app.database import SessionLocal
from app.models import Job
router = APIRouter()
def active_job_count():
    db = SessionLocal()
    try:
        return db.query(Job).filter_by(
            is_active=True
        ).count()
    finally:
        db.close()
@router.websocket("/ws/jobs")
async def job_updates(websocket: WebSocket):
    allowed_origins = [
        origin.strip()
        for origin in settings.ALLOWED_ORIGINS.split(",")
        if origin.strip()
    ]
    origin = websocket.headers.get("origin")
    if origin and origin not in allowed_origins:
        await websocket.close(code=1008)
        return
    await websocket.accept()
    try:
        while True:
            count = await asyncio.to_thread(
                active_job_count
            )
            await websocket.send_json({
                "event": "job_count",
                "total_jobs": count
            })
            try:
                await asyncio.wait_for(
                    websocket.receive_text(),
                    timeout=30
                )
            except asyncio.TimeoutError:
                pass
    except WebSocketDisconnect:
        pass
