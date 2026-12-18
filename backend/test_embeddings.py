from app.ml.embeddings import calculate_semantic_similarities
resume = """
Developed REST APIs using Python.
Experienced with relational databases,
web services and backend systems.
"""
jobs = [
    "Backend developer building Python APIs",
    "Data scientist developing ML models",
    "Frontend engineer building React interfaces",
    "Mechanical engineer designing machines"
]
scores = calculate_semantic_similarities(
    resume,
    jobs
)
for job, score in sorted(
    zip(jobs, scores),
    key=lambda item: item[1],
    reverse=True
):
    print(f"{score * 100:.2f}% | {job}")
