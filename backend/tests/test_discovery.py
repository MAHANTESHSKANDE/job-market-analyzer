"""Isolated fixtures: no changes to the running PostgreSQL database."""
from datetime import datetime, timezone, timedelta
import unittest

from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.models import Company, Job, Skill
from app.api.discovery import router as discovery_router, relevance, role_relevance
from app.api.jobs import router as jobs_router


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
        Base.metadata.create_all(self.engine)
        factory = sessionmaker(bind=self.engine)
        with factory() as db:
            company = Company(name="Example Labs")
            other = Company(name="Other Company")
            skill = Skill(name="Python")
            db.add_all([company, other, skill])
            now = datetime.now(timezone.utc)
            db.add_all([
                Job(id=1, title="Junior Python Developer", description="Python", company=company, skills=[skill], source="Test feed", location="Bengaluru", remote=True, is_active=True, posted_at=now),
                Job(id=2, title="Software Engineer", description="Developer", company=company, source="Test feed", location="Delhi", remote=False, is_active=True, posted_at=now-timedelta(days=60), salary_min=50000, salary_max=60000, currency="EUR", salary_period="year"),
                Job(id=3, title="Hidden Developer", description="Inactive", company=other, source="Test feed", is_active=False),
                Job(id=4, title="Demo Developer", description="Demo", company=other, source="Demo Data", is_active=True),
            ])
            db.commit()
        app = FastAPI()
        app.include_router(discovery_router)
        app.include_router(jobs_router)
        def database():
            with factory() as db:
                yield db
        app.dependency_overrides[get_db] = database
        self.client = TestClient(app)

    def tearDown(self):
        self.client.close()
        self.engine.dispose()

    def suggestions(self, kind, q=""):
        response = self.client.get("/api/discovery/suggestions", params={"kind": kind, "q": q})
        self.assertEqual(response.status_code, 200)
        return response.json()["suggestions"]

    def test_rank_prefix_and_typo(self):
        self.assertGreater(relevance("py", "Python"), relevance("py", "copy"))
        self.assertGreater(relevance("pyton", "Python"), 0)
        self.assertGreater(role_relevance("software developer", "Software Engineer"), 0)

    def test_default_roles_exclude_demo_and_inactive(self):
        self.assertEqual({row["value"] for row in self.suggestions("role")}, {"Junior Python Developer", "Software Engineer"})

    def test_company_and_skill_counts(self):
        self.assertEqual(self.suggestions("company", "Exam")[0]["count"], 2)
        self.assertEqual(self.suggestions("skill", "pyton")[0]["value"], "Python")
        self.assertEqual(self.suggestions("location", "Beng")[0]["value"], "Bengaluru")

    def test_job_picker_returns_ids(self):
        self.assertEqual({row["job_id"] for row in self.suggestions("job", "Example")}, {1, 2})

    def test_combined_filters(self):
        response = self.client.get("/api/jobs", params={"company":"example","skill":"Python","beginner":"true","remote":"true","posted_days":7,"live_only":"true"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual([job["id"] for job in response.json()["jobs"]], [1])

    def test_salary_disclosed_and_old_listing(self):
        response = self.client.get("/api/jobs", params={"salary_disclosed":"true","live_only":"true"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual([job["id"] for job in response.json()["jobs"]], [2])
        self.assertEqual(self.client.get("/api/jobs", params={"posted_days":7,"salary_disclosed":"true"}).json()["total"], 0)

    def test_company_summary(self):
        response = self.client.get("/api/discovery/company", params={"name":"Example Labs"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total"], 2)
        self.assertEqual(response.json()["remote"], 1)
        self.assertEqual(self.client.get("/api/discovery/company", params={"name":"Other Company"}).status_code, 404)

    def test_invalid_parameters(self):
        self.assertEqual(self.client.get("/api/discovery/suggestions", params={"kind":"invalid"}).status_code, 422)
        self.assertEqual(self.client.get("/api/discovery/suggestions", params={"limit":1000}).status_code, 422)

    def test_existing_jobs_route(self):
        response = self.client.get("/api/jobs", params={"search":"Python"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total"], 1)
        self.assertEqual(self.client.get("/api/jobs/1").status_code, 200)
        self.assertEqual(self.client.get("/api/jobs/3").status_code, 404)


if __name__ == "__main__":
    unittest.main()
