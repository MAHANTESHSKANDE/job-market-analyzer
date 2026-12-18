from datetime import datetime, timezone
import requests
from bs4 import BeautifulSoup
from app.database import SessionLocal
from app.models import Company, Job, Skill
from app.ml.skills_extractor import extract_skills
API_URL = "https://www.arbeitnow.com/api/job-board-api"
def collect_live_jobs():
    response = requests.get(
        API_URL,
        timeout=30
    )
    response.raise_for_status()
    records = response.json().get("data", [])
    db = SessionLocal()
    added = 0
    updated = 0
    skipped = 0
    try:
        for item in records:
            title = str(item.get("title") or "").strip()
            company_name = str(
                item.get("company_name") or ""
            ).strip()
            url = str(item.get("url") or "")
            description = BeautifulSoup(
                item.get("description") or "",
                "html.parser"
            ).get_text(" ", strip=True)
            if (
                not title
                or not company_name
                or not description
                or not url.startswith("https://")
                or len(url) > 1000
            ):
                skipped += 1
                continue
            title = title[:255]
            company_name = company_name[:255]
            company = db.query(Company).filter_by(
                name=company_name
            ).first()
            if company is None:
                company = Company(name=company_name)
                db.add(company)
                db.flush()
            job = db.query(Job).filter_by(
                source_url=url
            ).first()
            if job is None:
                job = Job(
                    title=title,
                    company_id=company.id,
                    description=description,
                    source_url=url,
                    source="Arbeitnow"
                )
                db.add(job)
                added += 1
            else:
                updated += 1
            job.title = title
            job.description = description
            job.company_id = company.id
            job.location = str(
                item.get("location") or "Not specified"
            )[:255]
            job.remote = bool(item.get("remote", False))
            job.job_type = ", ".join(
                item.get("job_types") or []
            )[:100] or None
            job.is_active = True
            job.salary_min = None
            job.salary_max = None
            job.currency = None
            job.salary_period = None
            timestamp = item.get("created_at")
            if isinstance(timestamp, (int, float)):
                job.posted_at = datetime.fromtimestamp(
                    timestamp,
                    tz=timezone.utc
                )
            detected = extract_skills(description)["skills"]
            skill_records = []
            for name in detected:
                skill = db.query(Skill).filter_by(
                    name=name
                ).first()
                if skill is None:
                    skill = Skill(
                        name=name,
                        category="Technical"
                    )
                    db.add(skill)
                    db.flush()
                skill_records.append(skill)
            job.skills = skill_records
            db.flush()
        db.commit()
        return {
            "source": "Arbeitnow",
            "received": len(records),
            "added": added,
            "updated": updated,
            "skipped": skipped
        }
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
if __name__ == "__main__":
    print(collect_live_jobs())
