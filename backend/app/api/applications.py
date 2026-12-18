from typing import Literal
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload
from app.database import get_db
from app.models import Job, JobApplication, User
from app.auth import get_current_user
router = APIRouter(
    prefix="/api/applications",
    tags=["Application Tracker"]
)
Status = Literal[
    "Saved",
    "Applied",
    "Interview",
    "Offer",
    "Rejected"
]
class ApplicationRequest(BaseModel):
    job_id: int
    status: Status = "Saved"
    notes: str = Field(
        default="",
        max_length=3000
    )
class StatusRequest(BaseModel):
    status: Status
@router.post("", status_code=201)
def add_application(
    request: ApplicationRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    job = db.get(Job, request.job_id)
    if job is None or not job.is_active:
        raise HTTPException(404, "Active job not found")
    application = JobApplication(
        user_id=user.id,
        job_id=job.id,
        status=request.status,
        notes=request.notes
    )
    db.add(application)
    try:
        db.commit()
        db.refresh(application)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            409,
            "Job already exists in your tracker"
        )
    return {
        "id": application.id,
        "status": application.status
    }
@router.get("")
def list_applications(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    rows = (
        db.query(JobApplication)
        .options(
            selectinload(JobApplication.job)
            .selectinload(Job.company)
        )
        .filter_by(user_id=user.id)
        .order_by(JobApplication.id.desc())
        .all()
    )
    return [
        {
            "id": row.id,
            "job_id": row.job_id,
            "title": row.job.title,
            "company": row.job.company.name,
            "status": row.status,
            "notes": row.notes,
            "source_url": row.job.source_url,
            "source": row.job.source
        }
        for row in rows
    ]
@router.patch("/{application_id}")
def update_application(
    application_id: int,
    request: StatusRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    row = db.query(JobApplication).filter_by(
        id=application_id,
        user_id=user.id
    ).first()
    if row is None:
        raise HTTPException(404, "Application not found")
    row.status = request.status
    db.commit()
    return {
        "id": row.id,
        "status": row.status
    }
@router.delete("/{application_id}")
def delete_application(
    application_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    row = db.query(JobApplication).filter_by(
        id=application_id,
        user_id=user.id
    ).first()
    if row is None:
        raise HTTPException(404, "Application not found")
    db.delete(row)
    db.commit()
    return {"deleted": True}
