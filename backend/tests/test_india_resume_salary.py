"""Offline test fixtures only: no live provider calls and no real database writes."""
import unittest
from unittest.mock import patch
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from app.database import Base, get_db
from app.models import Company, Job, Skill
from app.api.resume import router as resume_router
from app.api.intelligence import router as salary_router
from app.api.analytics import router as analytics_router
from app.api.jobs import router as jobs_router
from app.scrapers.india_jobs import normalize_listing, save_records
from app.utils.salary import parse_inr_salary, annual_range


class UpgradeTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
        Base.metadata.create_all(self.engine)
        self.factory = sessionmaker(bind=self.engine)
        with self.factory() as db:
            company = Company(name="Fixture Labs")
            skill = Skill(name="Python")
            for i in range(5):
                db.add(Job(title="Python Developer", company=company, skills=[skill],
                           location="Bangalore" if i % 2 else "Bengaluru",
                           description="Python SQL development", source="Fixture feed", is_active=True,
                           salary_min=40000, salary_max=50000, currency="INR", salary_period="month"))
            db.add(Job(title="Python Developer", company=company, location="Bengaluru", description="Unknown salary",
                       source="Fixture feed", is_active=True))
            db.add(Job(title="Python Developer", company=company, location="Berlin", description="Foreign location",
                       source="Fixture feed", currency="EUR", salary_period="year", salary_min=50000, salary_max=60000, is_active=True))
            db.commit()
        app = FastAPI()
        for router in (resume_router, salary_router, analytics_router, jobs_router):
            app.include_router(router)
        def database():
            with self.factory() as db:
                yield db
        app.dependency_overrides[get_db] = database
        self.client = TestClient(app)

    def tearDown(self):
        self.client.close()
        self.engine.dispose()

    def test_parse_explicit_annual_salary(self):
        data = parse_inr_salary("₹5 - 8 LPA")
        self.assertEqual(data["salary_min"], 500000)
        self.assertEqual(data["salary_max"], 800000)
        self.assertEqual(data["salary_period"], "year")

    def test_parse_explicit_monthly_salary(self):
        data = parse_inr_salary("50,000 - 60,000 INR per month")
        self.assertEqual(annual_range(data["salary_min"], data["salary_max"], data["salary_period"]), (600000, 720000))

    def test_ambiguous_salary_rejected(self):
        for text in ("50,000 - 60,000 INR", "USD 50,000 per year", "up to ₹10 LPA", "₹8 - 5 LPA", "₹5-8 LPA + bonus"):
            self.assertIsNone(parse_inr_salary(text), text)

    def test_salary_estimate_and_bengaluru_alias(self):
        response = self.client.get("/api/intelligence/salary-estimate", params={"role":"Python Developer","location":"Bengaluru"})
        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertEqual(result["matching_jobs"], 6)
        self.assertEqual(result["samples"], 5)
        self.assertEqual(result["median_salary"], 540000)
        self.assertEqual(result["status"], "available")

    def test_insufficient_salary_not_zero(self):
        result = self.client.get("/api/intelligence/salary-estimate", params={"role":"Python","location":"Bengaluru","currency":"CHF"}).json()
        self.assertEqual(result["samples"], 0)
        self.assertEqual(result["status"], "insufficient_data")
        self.assertNotIn("median_salary", result)
        self.assertEqual(result["available_currencies"], ["INR"])

    def test_small_sample(self):
        result = self.client.get("/api/intelligence/salary-estimate", params={"role":"Python","location":"Berlin","currency":"EUR"}).json()
        self.assertEqual(result["status"], "insufficient_data")
        self.assertEqual(result["observed_min"], 50000)
        self.assertNotIn("median_salary", result)

    def test_valid_resume_fast_without_model(self):
        with patch("app.ml.recommendation.calculate_semantic_similarities", side_effect=AssertionError("model should not load")) as model:
            response = self.client.post("/api/resume/analyze?location=Bengaluru", files={"file":("test.txt", b"Computer science graduate proficient in Python and SQL.", "text/plain")})
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.json()["jobs_analyzed"], 6)
            self.assertTrue(response.json()["recommendations"])
            self.assertIsNone(response.json()["recommendations"][0]["semantic_similarity"])
            model.assert_not_called()

    def test_semantic_error_falls_back(self):
        with patch("app.ml.recommendation.calculate_semantic_similarities", side_effect=RuntimeError("test")):
            response = self.client.post("/api/resume/analyze?mode=semantic", files={"file":("test.txt", b"Computer science graduate proficient in Python and SQL.", "text/plain")})
            self.assertEqual(response.status_code, 200)
            self.assertIn("Fallback", response.json()["matching_method"])

    def test_provider_normalization_and_dedup(self):
        record = {"title":"Junior Python Developer","company":"Fixture India","location":"Bengaluru, India","link":"https://example.invalid/job/1",
                  "salary":"₹5 - 8 LPA","snippet":"<p>Python and SQL</p>","updated":"2026-12-18"}
        with patch("app.scrapers.india_jobs.SessionLocal", self.factory):
            self.assertEqual(save_records([record])["added"], 1)
            self.assertEqual(save_records([record])["updated"], 1)
        with self.factory() as db:
            job = db.query(Job).filter_by(source_url=record["link"]).one()
            self.assertEqual(job.salary_min, 500000)
            self.assertIsNone(job.posted_at)
        self.assertIsNone(normalize_listing({**record,"link":"javascript:alert(1)"}))

    def test_analytics_annualizes_and_jobs_alias(self):
        overview = self.client.get("/api/analytics/overview").json()
        self.assertEqual(overview["average_salary"], 540000)
        self.assertEqual(self.client.get("/api/jobs?location=Bengaluru").json()["total"], 6)


if __name__ == "__main__":
    unittest.main()
