from app.database import SessionLocal
from app.models import Job
db = SessionLocal()
try:
    count = db.query(Job).filter_by(
        source="Arbeitnow",
        is_active=True
    ).count()
    if count == 0:
        raise RuntimeError("No live jobs available")
    updated = db.query(Job).filter_by(
        source="Demo Data"
    ).update({"is_active": False})
    db.commit()
    print("Demo jobs deactivated:", updated)
finally:
    db.close()
