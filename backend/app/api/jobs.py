from math import ceil
from datetime import datetime, timezone, timedelta
from typing import Literal
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_, func
from sqlalchemy.orm import Session, selectinload
from app.database import get_db
from app.models import Job, Company, Skill
from app.schemas import JobResponse, JobListResponse
router = APIRouter(
    prefix="/api/jobs",
    tags=["Jobs"]
)
@router.get("", response_model=JobListResponse)
def get_jobs(
    search: str | None = None,
    title: str | None = Query(default=None, max_length=255),
    company: str | None = Query(default=None, max_length=255),
    beginner: bool = False,
    salary_disclosed: bool = False,
    posted_days: int | None = Query(default=None, ge=1, le=365),
    live_only: bool = False,
    sort: Literal["recent", "title"] = "recent",
    location: str | None = None,
    skill: str | None = None,
    job_type: str | None = None,
    experience_level: str | None = None,
    min_salary: float | None = Query(default=None, ge=0),
    remote: bool | None = None,
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    query = db.query(Job).filter(
        Job.is_active.is_(True)
    )
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(
                Job.title.ilike(pattern),
                Job.description.ilike(pattern),
                Job.company.has(
                    Company.name.ilike(pattern)
                ),
                Job.skills.any(
                    Skill.name.ilike(pattern)
                )
            )
        )
    if title:
        query = query.filter(Job.title.ilike("%" + title.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%", escape="\\"))
    if company:
        query = query.filter(Job.company.has(func.lower(Company.name).contains(company.lower(), autoescape=True)))
    if live_only:
        query = query.filter(Job.source != "Demo Data")
    if beginner:
        query = query.filter(or_(
            *[Job.experience_level.ilike("%" + term + "%") for term in ("fresher", "entry", "junior", "intern", "graduate", "no experience")],
            *[Job.title.ilike("%" + term + "%") for term in ("junior", "fresher", "internship", "graduate trainee", "entry level", "entry-level")],
            Job.job_type.ilike("%internship%")
        ))
    if salary_disclosed:
        query = query.filter(Job.salary_min.isnot(None), Job.salary_max.isnot(None),
                             Job.currency.isnot(None), Job.salary_period.isnot(None))
    if posted_days is not None:
        query = query.filter(Job.posted_at >= datetime.now(timezone.utc) - timedelta(days=posted_days))
    if location:
        value = location.strip()
        if value.casefold() in {"bangalore", "bengaluru"}:
            query = query.filter(or_(Job.location.ilike("%Bangalore%"), Job.location.ilike("%Bengaluru%")))
        else:
            query = query.filter(Job.location.icontains(value, autoescape=True))
    if skill:
        query = query.filter(
            Job.skills.any(
                func.lower(Skill.name) == skill.lower()
            )
        )
    if job_type:
        query = query.filter(
            Job.job_type.ilike(job_type)
        )
    if experience_level:
        query = query.filter(
            Job.experience_level.ilike(
                experience_level
            )
        )
    if min_salary is not None:
        query = query.filter(
            Job.salary_min >= min_salary,
            Job.currency == "INR",
            Job.salary_period == "year"
        )
    if remote is not None:
        query = query.filter(
            Job.remote.is_(remote)
        )
    total = query.count()
    ordering = (Job.title.asc(), Job.id.asc()) if sort == "title" else (Job.posted_at.desc().nullslast(), Job.id.desc())
    jobs = (
        query.options(
            selectinload(Job.company),
            selectinload(Job.skills)
        )
        .order_by(*ordering)
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )
    return {
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": ceil(total / limit),
        "jobs": jobs
    }
@router.get("/{job_id}", response_model=JobResponse)
def get_job(
    job_id: int,
    db: Session = Depends(get_db)
):
    job = (
        db.query(Job)
        .options(
            selectinload(Job.company),
            selectinload(Job.skills)
        )
        .filter(
            Job.id == job_id,
            Job.is_active.is_(True)
        )
        .first()
    )
    if job is None:
        raise HTTPException(
            status_code=404,
            detail="Job not found"
        )
    return job
