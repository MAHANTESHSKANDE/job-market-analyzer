import re
from fastapi import APIRouter
from pydantic import BaseModel, Field
router = APIRouter(
    prefix="/api/safety",
    tags=["Job Safety"]
)
class JobSafetyRequest(BaseModel):
    description: str = Field(
        min_length=10,
        max_length=30000
    )
WARNING_PATTERNS = [
    (
        r"registration fee|processing fee|security deposit",
        "Possible upfront payment request",
        30
    ),
    (
        r"pay before|advance payment|payment required",
        "Possible advance payment demand",
        30
    ),
    (
        r"share your otp|bank password|upi pin",
        "Request for sensitive financial credentials",
        50
    ),
    (
        r"guaranteed job|100% job guarantee",
        "Unverified employment guarantee",
        20
    ),
    (
        r"no interview required|instant selection",
        "Potentially suspicious selection process",
        15
    )
]
@router.post("/check")
def check_job_safety(request: JobSafetyRequest):
    warnings = []
    score = 0
    for pattern, message, weight in WARNING_PATTERNS:
        if re.search(
            pattern,
            request.description,
            re.IGNORECASE
        ):
            warnings.append(message)
            score += weight
    score = min(score, 100)
    if score >= 50:
        risk = "High warning level"
    elif score >= 20:
        risk = "Moderate warning level"
    else:
        risk = "Few detected warning signs"
    return {
        "warning_score": score,
        "risk_level": risk,
        "warnings": warnings,
        "advice": [
            "Verify the employer's official website.",
            "Never share passwords, OTPs or UPI PINs.",
            "Independently verify recruitment payment requests.",
            "Confirm vacancies through official company channels.",
            "Avoid sharing sensitive identity documents prematurely."
        ],
        "disclaimer": (
            "Rule-based screening only. "
            "This does not prove whether a job is genuine."
        )
    }
