from pathlib import Path
path = Path("src/components/ResumeAnalyzer.tsx")
text = path.read_text(encoding="utf-8-sig")
if "semantic_similarity: number | null;" not in text:
    text = text.replace(
        "  text_similarity: number;",
        """  text_similarity: number;
  semantic_similarity: number | null;
  keyword_similarity: number;"""
    )
old = """                <small>
                  Skill coverage: {job.skill_match}% |
                  Text similarity: {job.text_similarity}%
                </small>"""
new = """                <div className="ai-score-grid">
                  <div className="ai-score-item">
                    <span>Technical Skills</span>
                    <strong>{job.skill_match}%</strong>
                    <div className="ai-score-track">
                      <div
                        style={{ width: `${job.skill_match}%` }}
                      />
                    </div>
                  </div>
                  <div className="ai-score-item semantic">
                    <span>AI Semantic Match</span>
                    <strong>
                      {job.semantic_similarity == null
                        ? "Unavailable"
                        : `${job.semantic_similarity}%`}
                    </strong>
                    <div className="ai-score-track">
                      <div
                        style={{
                          width: `${job.semantic_similarity ?? 0}%`
                        }}
                      />
                    </div>
                  </div>
                  <div className="ai-score-item keyword">
                    <span>Keyword Match</span>
                    <strong>{job.keyword_similarity ?? 0}%</strong>
                    <div className="ai-score-track">
                      <div
                        style={{
                          width: `${job.keyword_similarity ?? 0}%`
                        }}
                      />
                    </div>
                  </div>
                </div>"""
if old in text:
    text = text.replace(old, new)
elif 'className="ai-score-grid"' not in text:
    raise SystemExit(
        "Original score section not found. "
        "Check ResumeAnalyzer.tsx manually."
    )
text = text.replace(
    """            Recommendations use skill matching
            and TF-IDF text similarity.""",
    """            Matching method: {result.matching_method}."""
)
text = text.replace(
    """              Ranked by required skills and
              resume text similarity.""",
    """              {result.matching_method}"""
)
path.write_text(text, encoding="utf-8")
print("Resume Analyzer UI upgraded successfully")
