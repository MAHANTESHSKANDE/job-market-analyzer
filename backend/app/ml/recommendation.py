from collections import defaultdict, Counter
import logging
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from app.ml.skill_gap import analyze_skill_gap
from app.ml.embeddings import calculate_semantic_similarities
logger = logging.getLogger(__name__)
def calculate_keyword_similarities(
    resume_text,
    job_documents
):
    corpus = [resume_text] + job_documents
    try:
        vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            max_features=10000,
            sublinear_tf=True
        )
        vectors = vectorizer.fit_transform(corpus)
        return cosine_similarity(
            vectors[0:1],
            vectors[1:]
        ).flatten().tolist()
    except ValueError:
        return [0.0] * len(job_documents)
def recommend_jobs(
    resume_text,
    resume_skills,
    jobs,
    limit=10,
    mode="fast"
):
    if not jobs:
        return {
            "recommendations": [],
            "recommended_companies": [],
            "learning_priorities": [],
            "matching_method": "No jobs available"
        }
    job_documents = []
    for job in jobs:
        skill_text = " ".join(
            skill.name
            for skill in job.skills
        )
        document = " ".join([
            job.title or "",
            (job.description or "")[:4000],
            skill_text
        ])
        job_documents.append(document)
    keyword_scores = calculate_keyword_similarities(
        resume_text,
        job_documents
    )
    # Fast ranking is the default: no torch/model initialization is required.
    gaps = [analyze_skill_gap(resume_skills, [skill.name for skill in job.skills]) for job in jobs]
    fast_scores = [0.70 * gap["skill_match"] + 0.30 * max(0.0, min(100.0, score * 100))
                   for gap, score in zip(gaps, keyword_scores)]
    indices = list(range(len(jobs)))
    semantic_available = False
    semantic_scores = {}
    matching_method = "Fast: skill matching + TF-IDF"
    if mode == "semantic":
        shortlist = sorted(indices, key=lambda i: (-fast_scores[i], jobs[i].id))[:max(24, limit)]
        try:
            scores = calculate_semantic_similarities(resume_text[:20000], [job_documents[i][:1800] for i in shortlist])
            semantic_scores = dict(zip(shortlist, scores))
            semantic_available = True
            indices = shortlist
            matching_method = f"Hybrid AI: MiniLM reranking of {len(shortlist)} shortlisted jobs + skill matching + TF-IDF"
        except Exception as error:
            logger.warning("Semantic model unavailable: %s", type(error).__name__)
            matching_method = "Fallback: skill matching + TF-IDF"
    recommendations = []
    for index in indices:
        job = jobs[index]
        gap = gaps[index]
        skill_score = gap["skill_match"]
        keyword_score = max(
            0.0,
            min(100.0, keyword_scores[index] * 100)
        )
        semantic_score = max(
            0.0,
            min(100.0, semantic_scores.get(index, 0.0) * 100)
        )
        if semantic_available:
            match_score = (
                0.55 * skill_score
                + 0.35 * semantic_score
                + 0.10 * keyword_score
            )
            text_score = semantic_score
        else:
            match_score = (
                0.70 * skill_score
                + 0.30 * keyword_score
            )
            text_score = keyword_score
        match_score = round(match_score, 2)
        if match_score >= 75:
            match_level = "Strong Match"
        elif match_score >= 45:
            match_level = "Moderate Match"
        else:
            match_level = "Low Match"
        recommendations.append({
            "job_id": job.id,
            "title": job.title,
            "company": job.company.name,
            "location": job.location,
            "description": job.description,
            "experience_level": job.experience_level,
            "salary_min": job.salary_min,
            "salary_max": job.salary_max,
            "currency": job.currency,
            "salary_period": job.salary_period,
            "source": job.source,
            "source_url": job.source_url,
            "match_score": match_score,
            "match_level": match_level,
            "skill_match": round(skill_score, 2),
            "text_similarity": round(text_score, 2),
            "keyword_similarity": round(keyword_score, 2),
            "semantic_similarity": (
                round(semantic_score, 2)
                if semantic_available
                else None
            ),
            "matched_skills": gap["matched_skills"],
            "missing_skills": gap["missing_skills"]
        })
    recommendations.sort(
        key=lambda item: (
            -item["match_score"],
            item["job_id"]
        )
    )
    top_jobs = recommendations[:limit]
    company_matches = defaultdict(list)
    for job in recommendations:
        if job["match_score"] >= 45:
            company_matches[
                job["company"]
            ].append(job)
    companies = []
    for company, matches in company_matches.items():
        best = max(
            matches,
            key=lambda item: item["match_score"]
        )
        companies.append({
            "company": company,
            "best_matching_role": best["title"],
            "best_match_score": best["match_score"],
            "matching_jobs": len(matches)
        })
    companies.sort(
        key=lambda item: -item["best_match_score"]
    )
    missing_counter = Counter()
    for job in top_jobs[:5]:
        if job["match_score"] >= 45:
            missing_counter.update(
                job["missing_skills"]
            )
    learning_priorities = [
        {
            "skill": skill,
            "recommended_jobs_requiring_skill": count
        }
        for skill, count
        in missing_counter.most_common(10)
    ]
    return {
        "recommendations": top_jobs,
        "recommended_companies": companies[:5],
        "learning_priorities": learning_priorities,
        "matching_method": matching_method
    }
