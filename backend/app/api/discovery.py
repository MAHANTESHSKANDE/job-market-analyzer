"""Read-only discovery over active, non-demo job records."""
from collections import Counter
from difflib import SequenceMatcher
import re
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func
from sqlalchemy.orm import Session, selectinload
from app.database import get_db
from app.models import Company, Job, Skill, job_skills

router = APIRouter(prefix="/api/discovery", tags=["Career Discovery"])


def normalized(value: str) -> str:
    return " ".join(value.casefold().split())


def relevance(query: str, label: str) -> float:
    q, s = normalized(query), normalized(label)
    if not q:
        return 1
    if q == s:
        return 100
    if s.startswith(q):
        return 90
    if any(word.startswith(q) for word in s.split()):
        return 80
    if q in s:
        return 70
    if len(q) < 3:
        return 0
    candidates = [s, *re.findall(r"[\w+#.]+", s)]
    ratio = max(SequenceMatcher(None, q, word).ratio() for word in candidates)
    return ratio * 50 if ratio >= 0.75 else 0


ROLE_ALIASES = (
    ("software developer", "software engineer", "programmer"),
    ("frontend developer", "front end developer", "frontend engineer"),
    ("backend developer", "back end developer", "backend engineer"),
    ("qa engineer", "software tester", "quality assurance"),
    ("data analyst", "business intelligence analyst", "bi analyst"),
    ("security analyst", "cybersecurity analyst", "soc analyst"),
)


def role_relevance(query: str, label: str) -> float:
    rank = relevance(query, label)
    if rank or not query.strip():
        return rank
    q, s = normalized(query), normalized(label)
    for group in ROLE_ALIASES:
        if q in group and any(alias in s for alias in group):
            return 35
    return 0


def real_jobs(db):
    return db.query(Job).filter(Job.is_active.is_(True), Job.source != "Demo Data")


@router.get("/suggestions")
def suggestions(
    kind: Literal["role", "company", "location", "skill", "job", "all"] = "all",
    q: str = Query(default="", max_length=255),
    limit: int = Query(default=10, ge=1, le=25),
    db: Session = Depends(get_db),
):
    rows = []
    for category in (["role", "company", "skill"] if kind == "all" else [kind]):
        if category == "job":
            records = (
                real_jobs(db).join(Company, Job.company_id == Company.id)
                .with_entities(Job.id, Job.title, Company.name, Job.location).all()
            )
            for job_id, title, company, location in records:
                label = f"{title} — {company}"
                rank = max(role_relevance(q, title), relevance(q, company), relevance(q, label))
                if rank:
                    rows.append((rank, {"kind": category, "value": label, "label": label,
                                        "job_id": job_id, "detail": location or "Location not specified"}))
            continue
        field = {"role": Job.title, "company": Company.name, "location": Job.location, "skill": Skill.name}[category]
        base = real_jobs(db)
        if category == "company":
            base = base.join(Company, Job.company_id == Company.id)
        elif category == "skill":
            base = base.join(job_skills, job_skills.c.job_id == Job.id).join(Skill, Skill.id == job_skills.c.skill_id)
        data = base.with_entities(field, func.count(Job.id)).filter(field.isnot(None)).group_by(field).all()
        for label, count in data:
            if not label.strip() or normalized(label) == "not specified":
                continue
            rank = role_relevance(q, label) if category == "role" else relevance(q, label)
            if rank:
                rows.append((rank, {"kind": category, "value": label, "label": label, "count": count}))
    rows.sort(key=lambda row: (-row[0], -row[1].get("count", 0), row[1]["label"].casefold(), row[1].get("job_id", 0)))
    return {"suggestions": [item for _, item in rows[:limit]]}


@router.get("/company")
def company_intelligence(name: str = Query(min_length=1, max_length=255), db: Session = Depends(get_db)):
    jobs = real_jobs(db).filter(Job.company.has(func.lower(Company.name) == name.lower())).options(
        selectinload(Job.skills), selectinload(Job.company)
    ).all()
    if not jobs:
        raise HTTPException(404, "No active non-demo listings for this company")
    return {
        "name": jobs[0].company.name,
        "total": len(jobs),
        "remote": sum(job.remote is True for job in jobs),
        "locations": [{"name": k, "count": v} for k, v in Counter(j.location for j in jobs if j.location and normalized(j.location) != "not specified").most_common(10)],
        "skills": [{"name": k, "count": v} for k, v in Counter(s.name for j in jobs for s in j.skills).most_common(10)],
        "roles": [{"name": k, "count": v} for k, v in Counter(j.title for j in jobs).most_common(15)],
        "note": "Counts describe imported listings, not verified vacancies or company ratings."
    }
