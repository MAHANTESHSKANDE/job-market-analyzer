from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, case
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Job, Company, Skill, job_skills
from app.schemas import (
    OverviewResponse,
    SkillAnalyticsResponse,
    LocationAnalyticsResponse
)
# Monthly compensation is annualized only where the pay period is explicit.
salary_factor = case((Job.salary_period == "month", 12), else_=1)
valid_inr = (
    Job.is_active.is_(True), Job.source != "Demo Data",
    Job.salary_min > 0, Job.salary_max >= Job.salary_min,
    Job.currency == "INR", Job.salary_period.in_(["year", "month"])
)
router = APIRouter(
    prefix="/api/analytics",
    tags=["Analytics"]
)
@router.get("/overview", response_model=OverviewResponse)
def get_overview(
    db: Session = Depends(get_db)
):
    active_jobs = db.query(Job).filter(
        Job.is_active.is_(True)
    )
    total_jobs = active_jobs.count()
    total_companies = db.query(
        func.count(func.distinct(Job.company_id))
    ).filter(
        Job.is_active.is_(True)
    ).scalar()
    total_skills = (
        db.query(
            func.count(
                func.distinct(job_skills.c.skill_id)
            )
        )
        .join(Job, Job.id == job_skills.c.job_id)
        .filter(Job.is_active.is_(True))
        .scalar()
    )
    total_locations = db.query(
        func.count(func.distinct(Job.location))
    ).filter(
        Job.is_active.is_(True)
    ).scalar()
    remote_jobs = active_jobs.filter(
        Job.remote.is_(True)
    ).count()
    average_salary = db.query(
        func.avg(
            (Job.salary_min + Job.salary_max) * salary_factor / 2.0
        )
    ).filter(
        *valid_inr
    ).scalar()
    return {
        "total_jobs": total_jobs,
        "total_companies": total_companies or 0,
        "total_skills": total_skills or 0,
        "total_locations": total_locations or 0,
        "remote_jobs": remote_jobs,
        "average_salary": round(
            float(average_salary or 0), 2
        )
    }
@router.get(
    "/skills",
    response_model=list[SkillAnalyticsResponse]
)
def get_trending_skills(
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    results = (
        db.query(
            Skill.name,
            func.count(Job.id).label("job_count")
        )
        .join(
            job_skills,
            Skill.id == job_skills.c.skill_id
        )
        .join(
            Job,
            Job.id == job_skills.c.job_id
        )
        .filter(Job.is_active.is_(True))
        .group_by(Skill.id, Skill.name)
        .order_by(
            func.count(Job.id).desc(),
            Skill.name.asc()
        )
        .limit(limit)
        .all()
    )
    return [
        {
            "skill": row.name,
            "job_count": row.job_count
        }
        for row in results
    ]
@router.get(
    "/locations",
    response_model=list[LocationAnalyticsResponse]
)
def get_locations(
    db: Session = Depends(get_db)
):
    results = (
        db.query(
            Job.location,
            func.count(Job.id).label("job_count")
        )
        .filter(
            Job.is_active.is_(True),
            Job.location.isnot(None)
        )
        .group_by(Job.location)
        .order_by(func.count(Job.id).desc())
        .all()
    )
    return [
        {
            "location": row.location,
            "job_count": row.job_count
        }
        for row in results
    ]
@router.get("/salaries")
def get_salary_analytics(
    db: Session = Depends(get_db)
):
    results = (
        db.query(
            Job.title,
            func.avg(Job.salary_min * salary_factor).label("avg_min"),
            func.avg(Job.salary_max * salary_factor).label("avg_max"),
            func.count(Job.id).label("job_count")
        )
        .filter(
            *valid_inr
        )
        .group_by(Job.title)
        .order_by(
            func.avg(Job.salary_max * salary_factor).desc()
        )
        .all()
    )
    return [
        {
            "title": row.title,
            "average_min_salary": round(
                float(row.avg_min), 2
            ),
            "average_max_salary": round(
                float(row.avg_max), 2
            ),
            "job_count": row.job_count,
            "currency": "INR",
            "salary_period": "year"
        }
        for row in results
    ]
