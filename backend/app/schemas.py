from datetime import datetime
from pydantic import BaseModel, ConfigDict
class CompanyResponse(BaseModel):
    id: int
    name: str
    industry: str | None = None
    location: str | None = None
    website: str | None = None
    model_config = ConfigDict(from_attributes=True)
class SkillResponse(BaseModel):
    id: int
    name: str
    category: str | None = None
    model_config = ConfigDict(from_attributes=True)
class JobResponse(BaseModel):
    id: int
    title: str
    description: str
    location: str | None = None
    job_type: str | None = None
    experience_level: str | None = None
    salary_min: float | None = None
    salary_max: float | None = None
    currency: str | None = None
    salary_period: str | None = None
    remote: bool | None = None
    is_active: bool | None = None
    source: str | None = None
    source_url: str | None = None
    sentiment_score: float | None = None
    posted_at: datetime | None = None
    created_at: datetime | None = None
    company: CompanyResponse
    skills: list[SkillResponse]
    model_config = ConfigDict(from_attributes=True)
class JobListResponse(BaseModel):
    total: int
    page: int
    limit: int
    total_pages: int
    jobs: list[JobResponse]
class OverviewResponse(BaseModel):
    total_jobs: int
    total_companies: int
    total_skills: int
    total_locations: int
    remote_jobs: int
    average_salary: float
class SkillAnalyticsResponse(BaseModel):
    skill: str
    job_count: int
class LocationAnalyticsResponse(BaseModel):
    location: str
    job_count: int
