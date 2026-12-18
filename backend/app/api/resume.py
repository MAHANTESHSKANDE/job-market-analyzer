from pathlib import Path
from typing import Literal
from sqlalchemy import or_
from fastapi import (
    APIRouter,
    Depends,
    UploadFile,
    File,
    HTTPException,
    Query
)
from sqlalchemy.orm import Session, selectinload
from app.database import get_db
from app.models import Job, Skill
from app.ml.resume_parser import (
    extract_resume_text,
    MAX_FILE_SIZE
)
from app.ml.skills_extractor import extract_skills
from app.ml.recommendation import recommend_jobs
from app.ml.embeddings import model_information
router = APIRouter(
    prefix="/api/resume",
    tags=["AI Career Intelligence"]
)
@router.get("/model-status")
def get_model_status():
    try:
        return model_information()
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Semantic AI model is unavailable."
        )
@router.post("/analyze")
def analyze_resume(
    file: UploadFile = File(...),
    limit: int = Query(default=10, ge=1, le=20),
    mode: Literal["fast", "semantic"] = "fast",
    location: str = Query(default="", max_length=255),
    db: Session = Depends(get_db)
):
    filename = file.filename or "resume"
    try:
        content = file.file.read(
            MAX_FILE_SIZE + 1
        )
        resume_text = extract_resume_text(
            filename,
            content
        )
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Unable to read the uploaded resume."
        )
    finally:
        file.file.close()
    database_skills = [
        skill.name
        for skill in db.query(Skill).all()
    ]
    extracted = extract_skills(
        resume_text,
        database_skills
    )
    query = (
        db.query(Job)
        .options(
            selectinload(Job.company),
            selectinload(Job.skills)
        )
        .filter(Job.is_active.is_(True), Job.source != "Demo Data")
    )
    if location.strip():
        value = location.strip()
        if value.casefold() in {"bangalore", "bengaluru"}:
            query = query.filter(or_(Job.location.ilike("%Bangalore%"), Job.location.ilike("%Bengaluru%")))
        else:
            query = query.filter(Job.location.icontains(value, autoescape=True))
    jobs = query.order_by(Job.id.desc()).limit(1000).all()
    result = recommend_jobs(
        resume_text,
        extracted["skills"],
        jobs,
        limit,
        mode=mode
    )
    return {
        "filename": Path(filename).name,
        "analysis_status": "completed",
        "detected_skills": extracted["skills"],
        "total_skills": extracted["total_skills"],
        "skill_categories": extracted["categories"],
        "jobs_analyzed": len(jobs),
        "recommendations": result["recommendations"],
        "recommended_companies": result["recommended_companies"],
        "learning_priorities": result["learning_priorities"],
        "matching_method": result["matching_method"],
        "resume_saved": False
    }
