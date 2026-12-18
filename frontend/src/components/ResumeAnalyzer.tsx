import { useState } from "react";
import axios from "axios";
import {
  FileUp,
  Brain,
  BriefcaseBusiness,
  Building2,
  CheckCircle2,
  AlertCircle,
  BookOpen,
  MapPin,
} from "lucide-react";
import api from "../services/api";
import SmartAutocomplete from "./SmartAutocomplete";
import { listingSalary } from "../services/listing";
import "../styles/ResumeAnalyzer.css";
interface Recommendation {
  job_id: number;
  title: string;
  company: string;
  location: string | null;
  salary_min: number | null;
  salary_max: number | null;
  currency: string | null;
  salary_period: string | null;
  source: string | null;
  source_url?: string | null;
  match_score: number;
  match_level: string;
  skill_match: number;
  text_similarity: number;
  semantic_similarity: number | null;
  keyword_similarity: number;
  matched_skills: string[];
  missing_skills: string[];
}
interface CompanyMatch {
  company: string;
  best_matching_role: string;
  best_match_score: number;
  matching_jobs: number;
}
interface LearningPriority {
  skill: string;
  recommended_jobs_requiring_skill: number;
}
interface AnalysisResult {
  filename: string;
  total_skills: number;
  detected_skills: string[];
  skill_categories: Record<string, string[]>;
  jobs_analyzed: number;
  recommendations: Recommendation[];
  recommended_companies: CompanyMatch[];
  learning_priorities: LearningPriority[];
  matching_method: string;
}
export default function ResumeAnalyzer() {
  const [file, setFile] = useState<File | null>(null);
  const [result, setResult] =
    useState<AnalysisResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [mode, setMode] = useState<"fast" | "semantic">("fast");
  const [location, setLocation] = useState("");

  async function analyzeResume() {
    if (!file) {
      setError("Please select your resume.");
      return;
    }
    if (!/\.(pdf|docx|txt)$/i.test(file.name)) {
      setError("Please upload a PDF, DOCX or TXT file.");
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      setError("Maximum file size is 5 MB.");
      return;
    }
    setError("");
    setLoading(true);
    setResult(null);
    const formData = new FormData();
    formData.append("file", file);
    try {
      const response = await api.post<AnalysisResult>(
        "/api/resume/analyze",
        formData,
        {
          headers: {
            "Content-Type": undefined
          },
          params: { mode, location: location.trim() || undefined },
          timeout: mode === "fast" ? 120000 : 240000
        }
      );
      setResult(response.data);
    } catch (err) {
      if (
        axios.isAxiosError(err) &&
        typeof err.response?.data?.detail === "string"
      ) {
        setError(err.response.data.detail);
      } else if (axios.isAxiosError(err)) {
        if (err.code === "ECONNABORTED" || err.code === "ETIMEDOUT") {
          setError("Analysis timed out. Try Fast mode or a narrower location.");
        } else if (err.response) {
          setError(`Backend returned HTTP ${err.response.status}. Check backend logs.`);
        } else {
          setError("Backend connection failed. Check Docker health and memory.");
        }
      } else {
        setError("Resume analysis failed.");
      }
    } finally {
      setLoading(false);
    }
  }
  return (
    <main className="resume-page">
      <section className="resume-heading">
        <div className="resume-eyebrow">
          <Brain size={18} />
          AI CAREER INTELLIGENCE
        </div>
        <h1>Discover Your Next Opportunity</h1>
        <p>
          Analyze your resume, discover matching jobs
          and identify the skills you need to grow.
        </p>
      </section>
      <section className="resume-panel upload-panel">
        <FileUp size={45} color="#2563eb" />
        <h2>Upload Your Resume</h2>
        <p>
          Supported formats: PDF, DOCX and TXT.
          Maximum size: 5 MB.
        </p>
        <input
          type="file"
          accept=".pdf,.docx,.txt"
          disabled={loading}
          onChange={(event) => {
            setFile(event.target.files?.[0] ?? null);
            setResult(null);
            setError("");
          }}
        />
        {file && (
          <div className="selected-file">
            <CheckCircle2 size={17} />
            {file.name}
          </div>
        )}
        <div style={{width:"100%", maxWidth:520, margin:"12px auto", textAlign:"left"}}>
          <SmartAutocomplete kind="location" label="Preferred job location (optional)" value={location} onChange={setLocation} disabled={loading} placeholder="e.g. Bengaluru"/>
          <label className="tool-field">Analysis mode
            <select disabled={loading} value={mode} onChange={e=>setMode(e.target.value as "fast" | "semantic")} style={{padding:10,border:"1px solid #cbd5e1",borderRadius:8}}>
              <option value="fast">Fast — Skills + TF-IDF (recommended)</option>
              <option value="semantic">Enhanced — MiniLM reranks shortlisted jobs</option>
            </select>
          </label>
          <small>Fast mode avoids loading the large semantic model. Enhanced mode can take longer.</small>
        </div>
        <button
          className="analyze-button"
          disabled={!file || loading}
          onClick={analyzeResume}
        >
          <Brain size={19} />
          {loading
            ? "Analyzing Resume..."
            : "Analyze My Resume"}
        </button>
        <small>
          Your resume is processed temporarily
          and is not intentionally stored.
        </small>
      </section>
      {error && (
        <div className="resume-error" role="alert">
          <AlertCircle size={20} />
          {error}
        </div>
      )}
      {result && (
        <>
          <section className="resume-stats">
            <article className="resume-panel">
              <Brain color="#2563eb" />
              <p>Detected Skills</p>
              <h2>{result.total_skills}</h2>
            </article>
            <article className="resume-panel">
              <BriefcaseBusiness color="#059669" />
              <p>Jobs Analyzed</p>
              <h2>{result.jobs_analyzed}</h2>
            </article>
            <article className="resume-panel">
              <Building2 color="#7c3aed" />
              <p>Matching Companies</p>
              <h2>{result.recommended_companies.length}</h2>
            </article>
          </section>
          <section className="resume-panel">
            <h2>Your Detected Skills</h2>
            {result.total_skills === 0 && (
              <p>No recognized skills were detected.</p>
            )}
            {Object.entries(result.skill_categories)
              .map(([category, skills]) => (
              <div className="skill-category" key={category}>
                <h3>{category}</h3>
                <div className="resume-tags">
                  {skills.map((skill) => (
                    <span key={skill}>{skill}</span>
                  ))}
                </div>
              </div>
            ))}
          </section>
          <section className="recommendation-section">
            <h2>Recommended Jobs</h2>
            <p>
              {result.matching_method}
            </p>
            {result.recommendations.length === 0 && (
              <p>No available jobs were found.</p>
            )}
            {result.recommendations.map((job) => (
              <article
                key={job.job_id}
                className="resume-panel recommended-job"
              >
                <div className="recommendation-header">
                  <div>
                    <h3>{job.title}</h3>
                    <p>
                      {job.company} | {job.source || "Unknown source"}
                    </p>
                    <div className="recommendation-location">
                      <MapPin size={15} />
                      {job.location || "Not specified"}
                    </div>
                  </div>
                  <div className="match-score">
                    <strong>{job.match_score}%</strong>
                    <small>{job.match_level}</small>
                  </div>
                </div>
                <div className="match-track">
                  <div
                    style={{ width: `${job.match_score}%` }}
                  />
                </div>
                <p className="recommended-salary">
                  {listingSalary(job)}
                </p>
                <div className="ai-score-grid">
                  <div className="ai-score-item">
                    <span>Detected skill coverage</span>
                    <strong>{job.matched_skills.length + job.missing_skills.length === 0 ? "Unknown" : job.skill_match + "%"}</strong>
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
                </div>
                <p className="discovery-note">{job.matched_skills.length + job.missing_skills.length === 0 ? "No skills detected in this listing; skill fit cannot be assessed." : `${job.matched_skills.length} of ${job.matched_skills.length + job.missing_skills.length} detected listing skills match your resume.`} Compatibility score is not a hiring probability; check experience and eligibility.</p>
                {job.source_url?.startsWith("https://") && job.source !== "Demo Data" && <a className="original-job-link" href={job.source_url} target="_blank" rel="noopener noreferrer">View original job</a>}
                <h4>Matched Skills</h4>
                <div className="resume-tags matched">
                  {job.matched_skills.length === 0
                    ? <small>No listed skills matched.</small>
                    : job.matched_skills.map((skill) => (
                        <span key={skill}>{skill}</span>
                      ))
                  }
                </div>
                <h4>Skills to Learn</h4>
                <div className="resume-tags missing">
                  {job.missing_skills.length === 0
                    ? <small>No listed skill gaps.</small>
                    : job.missing_skills.map((skill) => (
                        <span key={skill}>{skill}</span>
                      ))
                  }
                </div>
              </article>
            ))}
          </section>
          <section className="resume-panel">
            <h2>Recommended Companies</h2>
            {result.recommended_companies.length === 0 && (
              <p>No companies matched your resume.</p>
            )}
            {result.recommended_companies.map((company) => (
              <div
                className="company-match"
                key={company.company}
              >
                <Building2 color="#2563eb" />
                <div>
                  <strong>{company.company}</strong>
                  <p>
                    Best matching role:
                    {" "}{company.best_matching_role}
                  </p>
                  <small>
                    {company.matching_jobs} matching roles
                  </small>
                </div>
                <strong className="company-score">
                  {company.best_match_score}%
                </strong>
              </div>
            ))}
          </section>
          <section className="resume-panel">
            <h2>
              <BookOpen size={22} />
              Personalized Learning Priorities
            </h2>
            <p>
              Skills missing from your top recommended roles.
            </p>
            {result.learning_priorities.length === 0 && (
              <p>No learning priorities identified yet.</p>
            )}
            {result.learning_priorities.map((item, index) => (
              <div className="learning-item" key={item.skill}>
                <span className="learning-number">
                  {index + 1}
                </span>
                <div>
                  <strong>Learn {item.skill}</strong>
                  <p>
                    Required by
                    {" "}{item.recommended_jobs_requiring_skill}
                    {" "}of your top recommendations.
                  </p>
                </div>
              </div>
            ))}
          </section>
          <footer className="resume-disclaimer">
            Matching method: {result.matching_method}.
            Scores indicate estimated compatibility,
            not hiring probability or verified proficiency.
            Current job records are demonstration data.
          </footer>
        </>
      )}
    </main>
  );
}
