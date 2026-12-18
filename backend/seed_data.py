from datetime import datetime, timezone
from app.database import SessionLocal
from app.models import Company, Job, Skill
companies = [
    ("Demo Infosystems", "Information Technology", "Bengaluru"),
    ("Demo Analytics", "Data Analytics", "Hyderabad"),
    ("Demo AI Labs", "Artificial Intelligence", "Bengaluru"),
    ("Demo Digital", "Software Development", "Pune"),
    ("Demo Consulting", "Consulting", "Mumbai"),
]
jobs = [
    (
        "Python Developer", 0, "Bengaluru",
        600000, 1200000, "Entry Level",
        ["Python", "FastAPI", "PostgreSQL", "Git"]
    ),
    (
        "Data Scientist", 1, "Hyderabad",
        1000000, 1800000, "Mid Level",
        ["Python", "Machine Learning", "Pandas", "SQL"]
    ),
    (
        "AI Engineer", 2, "Bengaluru",
        1200000, 2400000, "Mid Level",
        ["Python", "PyTorch", "NLP", "Machine Learning"]
    ),
    (
        "Full Stack Developer", 3, "Pune",
        800000, 1600000, "Mid Level",
        ["React", "TypeScript", "Node.js", "PostgreSQL"]
    ),
    (
        "Data Analyst", 4, "Mumbai",
        500000, 1000000, "Entry Level",
        ["Python", "SQL", "Excel", "Power BI"]
    ),
    (
        "Backend Developer", 0, "Bengaluru",
        700000, 1500000, "Mid Level",
        ["Python", "FastAPI", "Redis", "Docker"]
    ),
    (
        "Frontend Developer", 3, "Pune",
        600000, 1400000, "Entry Level",
        ["React", "TypeScript", "JavaScript", "Tailwind CSS"]
    ),
    (
        "Machine Learning Engineer", 2, "Bengaluru",
        1500000, 2800000, "Senior Level",
        ["Python", "PyTorch", "Docker", "Machine Learning"]
    ),
    (
        "Business Analyst", 4, "Mumbai",
        600000, 1200000, "Entry Level",
        ["SQL", "Excel", "Power BI"]
    ),
    (
        "Data Engineer", 1, "Hyderabad",
        1000000, 2000000, "Mid Level",
        ["Python", "SQL", "PostgreSQL", "Docker"]
    ),
]
def seed_database():
    db = SessionLocal()
    try:
        company_records = []
        created_jobs = 0
        for name, industry, location in companies:
            company = db.query(Company).filter_by(
                name=name
            ).first()
            if company is None:
                company = Company(
                    name=name,
                    industry=industry,
                    location=location
                )
                db.add(company)
                db.flush()
            company_records.append(company)
        for index, data in enumerate(jobs, start=1):
            title, company_index, location, salary_min, salary_max, level, skills = data
            source_url = f"https://example.com/demo/jobs/{index}"
            existing = db.query(Job).filter_by(
                source_url=source_url
            ).first()
            if existing:
                continue
            job = Job(
                title=title,
                company_id=company_records[company_index].id,
                description=(
                    f"Sample {title} position requiring "
                    + ", ".join(skills)
                ),
                location=location,
                job_type="Full Time",
                experience_level=level,
                salary_min=salary_min,
                salary_max=salary_max,
                currency="INR",
                salary_period="year",
                remote=False,
                is_active=True,
                source="Demo Data",
                source_url=source_url,
                posted_at=datetime.now(timezone.utc)
            )
            for skill_name in skills:
                skill = db.query(Skill).filter_by(
                    name=skill_name
                ).first()
                if skill is None:
                    skill = Skill(
                        name=skill_name,
                        category="Technical"
                    )
                    db.add(skill)
                    db.flush()
                job.skills.append(skill)
            db.add(job)
            db.flush()
            created_jobs += 1
        db.commit()
        print("=" * 50)
        print("SAMPLE DATA INSERTED SUCCESSFULLY")
        print("=" * 50)
        print("New jobs:", created_jobs)
        print("Total companies:", db.query(Company).count())
        print("Total jobs:", db.query(Job).count())
        print("Total skills:", db.query(Skill).count())
        print("=" * 50)
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
if __name__ == "__main__":
    seed_database()
