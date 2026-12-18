import re
SKILL_DATABASE = {
    "Programming Languages": [
        "Python", "Java", "JavaScript", "TypeScript",
        "C", "C++", "C#", "Go", "Rust", "Kotlin",
        "Swift", "PHP", "R", "MATLAB"
    ],
    "Frontend Development": [
        "HTML", "CSS", "React", "Angular", "Vue.js",
        "Next.js", "Tailwind CSS", "Bootstrap",
        "Redux", "Vite"
    ],
    "Backend Development": [
        "FastAPI", "Django", "Flask", "Node.js",
        "Express.js", "Spring Boot", "REST API",
        "GraphQL", "Microservices", "Celery"
    ],
    "Databases": [
        "SQL", "PostgreSQL", "MySQL", "MongoDB",
        "Redis", "SQLite", "Oracle", "SQL Server"
    ],
    "AI and Machine Learning": [
        "Machine Learning", "Deep Learning", "NLP",
        "Computer Vision", "PyTorch", "TensorFlow",
        "Scikit-learn", "Keras", "BERT",
        "Transformers", "Hugging Face",
        "Generative AI", "LLM", "RAG",
        "Prompt Engineering", "LangChain"
    ],
    "Data Science and Analytics": [
        "Pandas", "NumPy", "Matplotlib", "Seaborn",
        "Power BI", "Tableau", "Excel",
        "Data Analysis", "Statistics",
        "Data Visualization", "Apache Spark",
        "Hadoop", "ETL"
    ],
    "Cloud and DevOps": [
        "AWS", "Azure", "Google Cloud", "GCP",
        "Docker", "Kubernetes", "Git", "GitHub",
        "Jenkins", "Terraform", "Linux", "CI/CD"
    ],
    "Cybersecurity": [
        "Cybersecurity", "Network Security",
        "Ethical Hacking", "Penetration Testing",
        "SIEM", "OWASP", "Cryptography"
    ],
    "Professional Skills": [
        "Communication", "Leadership", "Teamwork",
        "Problem Solving", "Project Management",
        "Agile", "Scrum"
    ]
}
ALIASES = {
    "js": "JavaScript",
    "ts": "TypeScript",
    "react.js": "React",
    "reactjs": "React",
    "nodejs": "Node.js",
    "postgres": "PostgreSQL",
    "sklearn": "Scikit-learn",
    "natural language processing": "NLP",
    "amazon web services": "AWS",
    "large language models": "LLM",
    "restful api": "REST API",
    "rest apis": "REST API",
    "powerbi": "Power BI",
    "vuejs": "Vue.js"
}
def contains_skill(text: str, skill: str) -> bool:
    pattern = (
        r"(?<![\w+#])"
        + re.escape(skill)
        + r"(?![\w+#])"
    )
    flags = 0 if skill in {"C", "R", "Go"} else re.IGNORECASE
    return bool(re.search(pattern, text, flags))
def extract_skills(text: str, extra_skills=None):
    detected = set()
    categorized = {}
    for category, skills in SKILL_DATABASE.items():
        found = []
        for skill in skills:
            if contains_skill(text, skill):
                detected.add(skill)
                found.append(skill)
        if found:
            categorized[category] = sorted(found)
    for alias, canonical in ALIASES.items():
        if contains_skill(text, alias):
            detected.add(canonical)
    if extra_skills:
        known = {
            skill.casefold()
            for skill in detected
        }
        for skill in extra_skills:
            if (
                skill.casefold() not in known
                and contains_skill(text, skill)
            ):
                detected.add(skill)
                known.add(skill.casefold())
    for category, skills in SKILL_DATABASE.items():
        found = sorted(
            skill for skill in skills
            if skill in detected
        )
        if found:
            categorized[category] = found
    classified = {
        skill
        for skills in categorized.values()
        for skill in skills
    }
    other = sorted(detected - classified)
    if other:
        categorized["Other Skills"] = other
    return {
        "skills": sorted(detected),
        "total_skills": len(detected),
        "categories": categorized
    }
