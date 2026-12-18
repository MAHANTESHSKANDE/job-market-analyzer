from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Job
from app.ml.career_roadmap import generate_roadmap
router = APIRouter(
    prefix="/api/career",
    tags=["Career Roadmap"]
)
class RoadmapRequest(BaseModel):
    job_id: int
    current_skills: list[str] = Field(
        max_length=200
    )
@router.post("/roadmap")
def career_roadmap(
    request: RoadmapRequest,
    db: Session = Depends(get_db)
):
    job = db.get(Job, request.job_id)
    if job is None or not job.is_active:
        raise HTTPException(
            status_code=404,
            detail="Active job not found"
        )
    required = [
        skill.name
        for skill in job.skills
    ]
    result = generate_roadmap(
        request.current_skills,
        required
    )
    return {
        "target_role": job.title,
        "company": job.company.name,
        **result
    }
