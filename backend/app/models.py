from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Float,
    Boolean,
    DateTime,
    ForeignKey,
    Table,
    CheckConstraint,
    UniqueConstraint
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
job_skills = Table(
    "job_skills",
    Base.metadata,
    Column(
        "job_id",
        Integer,
        ForeignKey("jobs.id", ondelete="CASCADE"),
        primary_key=True
    ),
    Column(
        "skill_id",
        Integer,
        ForeignKey("skills.id", ondelete="CASCADE"),
        primary_key=True
    )
)
class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(
        String(100),
        unique=True,
        nullable=False
    )
    email = Column(
        String(255),
        unique=True,
        nullable=False,
        index=True
    )
    hashed_password = Column(
        String(255),
        nullable=False
    )
    is_active = Column(
        Boolean,
        default=True,
        nullable=False
    )
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
class Company(Base):
    __tablename__ = "companies"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(
        String(255),
        nullable=False,
        unique=True,
        index=True
    )
    industry = Column(String(150))
    website = Column(String(500))
    location = Column(String(255))
    description = Column(Text)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    jobs = relationship(
        "Job",
        back_populates="company"
    )
class Job(Base):
    __tablename__ = "jobs"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(
        String(255),
        nullable=False,
        index=True
    )
    description = Column(Text, nullable=False)
    company_id = Column(
        Integer,
        ForeignKey("companies.id"),
        nullable=False
    )
    location = Column(String(255), index=True)
    job_type = Column(String(100))
    experience_level = Column(String(100))
    salary_min = Column(Float)
    salary_max = Column(Float)
    currency = Column(String(10), default="INR")
    salary_period = Column(String(30), default="year")
    remote = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)
    source = Column(String(100))
    source_url = Column(String(1000), unique=True)
    sentiment_score = Column(Float)
    posted_at = Column(DateTime(timezone=True))
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )
    company = relationship(
        "Company",
        back_populates="jobs"
    )
    skills = relationship(
        "Skill",
        secondary=job_skills,
        back_populates="jobs"
    )
    __table_args__ = (
        CheckConstraint(
            "salary_min >= 0",
            name="check_salary_min"
        ),
        CheckConstraint(
            "salary_max >= salary_min",
            name="check_salary_range"
        ),
        CheckConstraint(
            "salary_max >= 0",
            name="check_salary_max"
        ),
    )
class Skill(Base):
    __tablename__ = "skills"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(
        String(150),
        nullable=False,
        unique=True,
        index=True
    )
    category = Column(String(100))
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    jobs = relationship(
        "Job",
        secondary=job_skills,
        back_populates="skills"
    )
class JobApplication(Base):
    __tablename__ = "job_applications"
    id = Column(Integer, primary_key=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )
    job_id = Column(
        Integer,
        ForeignKey("jobs.id", ondelete="CASCADE"),
        nullable=False
    )
    status = Column(
        String(50),
        nullable=False,
        default="Saved"
    )
    notes = Column(Text)
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "job_id",
            name="uq_application_user_job"
        ),
    )
    job = relationship("Job")
