from fastapi.testclient import TestClient
from app.main import app
client = TestClient(app)
def test_root():
    response = client.get("/")
    assert response.status_code == 200
def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["database"] == "connected"
    assert response.json()["redis"] == "connected"
def test_jobs():
    response = client.get("/api/jobs")
    assert response.status_code == 200
    assert "jobs" in response.json()
    assert "total" in response.json()
def test_analytics():
    response = client.get(
        "/api/analytics/overview"
    )
    assert response.status_code == 200
    assert "total_jobs" in response.json()
def test_skill_demand():
    response = client.get(
        "/api/intelligence/skill-demand"
    )
    assert response.status_code == 200
    assert "skills" in response.json()
def test_salary_estimate():
    response = client.get(
        "/api/intelligence/salary-estimate",
        params={"role": "Developer"}
    )
    assert response.status_code == 200
    assert response.json()["status"] in [
        "available",
        "insufficient_data"
    ]
def test_safety_checker():
    response = client.post(
        "/api/safety/check",
        json={
            "description":
                "Guaranteed job. Pay a registration fee."
        }
    )
    assert response.status_code == 200
    assert response.json()["warning_score"] == 50
def test_invalid_resume_file():
    response = client.post(
        "/api/resume/analyze",
        files={
            "file": (
                "invalid.exe",
                b"invalid file",
                "application/octet-stream"
            )
        }
    )
    assert response.status_code == 400
def test_empty_resume():
    response = client.post(
        "/api/resume/analyze",
        files={
            "file": (
                "empty.txt",
                b"",
                "text/plain"
            )
        }
    )
    assert response.status_code == 400
def test_application_requires_authentication():
    response = client.get("/api/applications")
    assert response.status_code == 401
def test_profile_requires_authentication():
    response = client.get("/api/auth/me")
    assert response.status_code == 401
def test_invalid_token():
    response = client.get(
        "/api/auth/me",
        headers={
            "Authorization": "Bearer invalid-token"
        }
    )
    assert response.status_code == 401
def test_invalid_registration():
    response = client.post(
        "/api/auth/register",
        json={
            "username": "ab",
            "email": "invalid-email",
            "password": "123"
        }
    )
    assert response.status_code == 422
def test_missing_interview_job():
    response = client.get(
        "/api/interview/-1"
    )
    assert response.status_code == 404
def test_missing_roadmap_job():
    response = client.post(
        "/api/career/roadmap",
        json={
            "job_id": -1,
            "current_skills": ["Python"]
        }
    )
    assert response.status_code == 404
