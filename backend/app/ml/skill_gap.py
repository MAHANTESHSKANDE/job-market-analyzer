def analyze_skill_gap(resume_skills, required_skills):
    resume_lookup = {
        skill.strip().casefold()
        for skill in resume_skills
    }
    required_lookup = {
        skill.strip().casefold(): skill
        for skill in required_skills
        if skill.strip()
    }
    matched = sorted(
        original
        for normalized, original in required_lookup.items()
        if normalized in resume_lookup
    )
    missing = sorted(
        original
        for normalized, original in required_lookup.items()
        if normalized not in resume_lookup
    )
    total_required = len(required_lookup)
    score = (
        len(matched) / total_required * 100
        if total_required
        else 0
    )
    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "required_skills": total_required,
        "skill_match": round(score, 2)
    }
