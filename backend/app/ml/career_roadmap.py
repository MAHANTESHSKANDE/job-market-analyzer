from app.ml.skill_gap import analyze_skill_gap
LEARNING_RESOURCES = {
    "Python": "https://docs.python.org/3/tutorial/",
    "React": "https://react.dev/learn",
    "FastAPI": "https://fastapi.tiangolo.com/tutorial/",
    "PostgreSQL": "https://www.postgresql.org/docs/",
    "Git": "https://git-scm.com/book/en/v2",
    "Docker": "https://docs.docker.com/get-started/",
    "Machine Learning": "https://scikit-learn.org/stable/",
    "PyTorch": "https://pytorch.org/tutorials/",
    "TypeScript": "https://www.typescriptlang.org/docs/",
    "Kubernetes": "https://kubernetes.io/docs/tutorials/"
}
def generate_roadmap(current_skills, target_skills):
    gap = analyze_skill_gap(
        current_skills,
        target_skills
    )
    roadmap = []
    for index, skill in enumerate(
        gap["missing_skills"],
        start=1
    ):
        roadmap.append({
            "phase": index,
            "skill": skill,
            "estimated_weeks": 2,
            "learning_resource": LEARNING_RESOURCES.get(skill),
            "practice_task": (
                f"Build a small project using {skill}"
            ),
            "milestone": (
                f"Demonstrate practical knowledge of {skill}"
            )
        })
    return {
        "readiness_score": gap["skill_match"],
        "existing_skills": gap["matched_skills"],
        "missing_skills": gap["missing_skills"],
        "roadmap": roadmap,
        "estimated_total_weeks": len(roadmap) * 2
    }
