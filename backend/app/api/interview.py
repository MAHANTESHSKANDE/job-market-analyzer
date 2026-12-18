from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Job
router = APIRouter(
    prefix="/api/interview",
    tags=["Interview Preparation"]
)
class InterviewRequest(BaseModel):
    current_skills: list[str] = Field(
        default_factory=list,
        max_length=100
    )
QUESTION_BANK = {
    "Python": [
        "Explain the difference between lists and tuples.",
        "How does exception handling work in Python?",
        "Explain generators and decorators."
    ],
    "SQL": [
        "Explain INNER JOIN and LEFT JOIN.",
        "What is database normalization?",
        "How would you optimize a slow SQL query?"
    ],
    "React": [
        "What is the purpose of React hooks?",
        "Explain props and state.",
        "How does useEffect work?"
    ],
    "FastAPI": [
        "How does dependency injection work?",
        "How do you validate API request data?",
        "Explain synchronous and asynchronous endpoints."
    ],
    "Docker": [
        "What is the difference between an image and a container?",
        "Explain Docker volumes.",
        "How would you containerize a web application?"
    ],
    "Machine Learning": [
        "Explain overfitting and underfitting.",
        "What is cross-validation?",
        "Explain supervised and unsupervised learning."
    ]
}
def build_questions(job, current_skills):
    questions = []
    known = {
        skill.casefold()
        for skill in current_skills
    }
    for skill in job.skills[:10]:
        category = (
            "Revision"
            if skill.name.casefold() in known
            else "Skill Development"
        )
        technical_questions = QUESTION_BANK.get(
            skill.name,
            [
                f"Explain the fundamentals of {skill.name}.",
                f"Describe a practical use case for {skill.name}."
            ]
        )
        for question in technical_questions:
            questions.append({
                "category": category,
                "skill": skill.name,
                "question": question
            })
    questions.extend([
        {
            "category": "HR",
            "question": "Tell me about yourself."
        },
        {
            "category": "Behavioral",
            "question": "Describe a challenging problem you solved."
        },
        {
            "category": "Project",
            "question": "Explain your most important project."
        },
        {
            "category": "Career",
            "question": f"Why are you interested in the {job.title} role?"
        }
    ])
    return {
        "role": job.title,
        "company": job.company.name,
        "questions": questions,
        "total_questions": len(questions),
        "method": "Personalized skill-based question bank"
    }
def find_job(db, job_id):
    job = db.get(Job, job_id)
    if job is None or not job.is_active:
        raise HTTPException(404, "Active job not found")
    return job
@router.get("/{job_id}")
def prepare_interview(
    job_id: int,
    db: Session = Depends(get_db)
):
    return build_questions(
        find_job(db, job_id),
        []
    )
@router.post("/{job_id}")
def personalized_interview(
    job_id: int,
    request: InterviewRequest,
    db: Session = Depends(get_db)
):
    return build_questions(
        find_job(db, job_id),
        request.current_skills
    )
