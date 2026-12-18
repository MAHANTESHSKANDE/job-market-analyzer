from statistics import median
from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, or_
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Job, Skill, job_skills
from app.utils.salary import annual_range
router = APIRouter(
    prefix="/api/intelligence",
    tags=["Market Intelligence"]
)
@router.get("/salary-estimate")
def estimate_salary(
    role: str = Query(min_length=2, max_length=255),
    location: str = Query(default="", max_length=255),
    currency: str = Query(default="INR", min_length=3, max_length=3, pattern=r"^[A-Za-z]{3}$"),
    db: Session = Depends(get_db)
):
    query = db.query(Job).filter(
        Job.title.icontains(role.strip(), autoescape=True),
        Job.is_active.is_(True),
        Job.source != "Demo Data"
    )
    if location.strip():
        value = location.strip()
        if value.casefold() in {"bangalore", "bengaluru"}:
            query = query.filter(or_(Job.location.ilike("%Bangalore%"), Job.location.ilike("%Bengaluru%")))
        else:
            query = query.filter(Job.location.icontains(value, autoescape=True))
    total = query.count()
    rows = query.with_entities(Job.salary_min, Job.salary_max, Job.currency, Job.salary_period, Job.source).all()
    ranges = []
    currencies = set()
    sources = set()
    for low, high, code, period, source in rows:
        annual = annual_range(low, high, period)
        if annual and code:
            currencies.add(code.upper())
            if code.upper() == currency.upper():
                ranges.append(annual)
                if source:
                    sources.add(source)
    response = {
        "role": role, "location": location, "currency": currency.upper(),
        "matching_jobs": total, "samples": len(ranges),
        "available_currencies": sorted(currencies), "sources": sorted(sources)
    }
    if len(ranges) < 5:
        response.update(status="insufficient_data", message=(
            "No matching listings found. Try a broader role or location." if total == 0
            else "No usable salary records in this currency. Try a different currency or location." if not ranges
            else "Fewer than five comparable records. These are observed listings, not a market estimate."
        ))
        if ranges:
            response.update(observed_min=round(min(x[0] for x in ranges), 2),
                            observed_max=round(max(x[1] for x in ranges), 2))
        return response
    lo, hi = zip(*ranges)
    response.update(status="available", median_salary=round(median((a+b)/2 for a,b in ranges), 2),
                    estimated_min=round(median(lo), 2), estimated_max=round(median(hi), 2))
    return response

@router.get("/skill-demand")
def skill_demand(
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    total_jobs = db.query(Job).filter(
        Job.is_active.is_(True),
        Job.source != "Demo Data"
    ).count()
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
        .filter(
            Job.is_active.is_(True),
            Job.source != "Demo Data"
        )
        .group_by(Skill.id, Skill.name)
        .order_by(
            func.count(Job.id).desc(),
            Skill.name.asc()
        )
        .limit(limit)
        .all()
    )
    return {
        "total_jobs": total_jobs,
        "skills": [
            {
                "skill": row.name,
                "job_count": row.job_count,
                "demand_percentage": round(
                    row.job_count / max(total_jobs, 1) * 100,
                    2
                )
            }
            for row in results
        ]
    }
