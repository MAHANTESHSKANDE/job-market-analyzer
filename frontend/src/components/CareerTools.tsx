import { useEffect, useState } from "react";
import axios from "axios";
import api from "../services/api";
import SmartAutocomplete from "./SmartAutocomplete";
export type ToolPage =
  | "roadmap"
  | "salary"
  | "interview"
  | "safety"
  | "account"
  | "applications";
interface Props {
  page: ToolPage;
  token: string;
  setToken: (token: string) => void;
}
interface RoadmapResult {
  target_role: string;
  company: string;
  readiness_score: number;
  existing_skills: string[];
  missing_skills: string[];
  estimated_total_weeks: number;
  roadmap: {
    phase: number;
    skill: string;
    estimated_weeks: number;
    learning_resource: string | null;
    practice_task: string;
    milestone: string;
  }[];
}
interface SalaryResult {
  status: string;
  samples: number;
  matching_jobs?: number;
  available_currencies?: string[];
  sources?: string[];
  observed_min?: number;
  observed_max?: number;
  message?: string;
  currency?: string;
  median_salary?: number;
  estimated_min?: number;
  estimated_max?: number;
}
interface DemandResult {
  total_jobs: number;
  skills: {
    skill: string;
    job_count: number;
    demand_percentage: number;
  }[];
}
interface InterviewResult {
  role: string;
  company: string;
  questions: {
    category: string;
    question: string;
    skill?: string;
  }[];
}
interface SafetyResult {
  warning_score: number;
  risk_level: string;
  warnings: string[];
  advice: string[];
  disclaimer: string;
}
interface Profile {
  id: number;
  username: string;
  email: string;
}
interface Application {
  id: number;
  job_id: number;
  title: string;
  company: string;
  status: string;
  notes: string;
  source_url: string | null;
  source: string | null;
}
const TITLES: Record<ToolPage, string> = {
  roadmap: "Personalized Career Roadmap",
  salary: "Salary and Skill Intelligence",
  interview: "Interview Preparation",
  safety: "Job Safety Checker",
  account: "My Account",
  applications: "My Job Applications",
};
function errorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail;
    if (typeof detail === "string") {
      return detail;
    }
    if (Array.isArray(detail)) {
      return detail.map((item) => item.msg).join(", ");
    }
  }
  return "Request failed. Check your backend connection.";
}
function money(value: number, currency = "INR") {
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency,
    maximumFractionDigits: 0,
  }).format(value);
}
export default function CareerTools({
  page,
  token,
  setToken,
}: Props) {
  const [jobId, setJobId] = useState("");
  const [skills, setSkills] = useState("");
  const [skillDraft, setSkillDraft] = useState("");
  const [jobSearch, setJobSearch] = useState("");
  const [role, setRole] = useState("");
  const [location, setLocation] = useState("");
  const [currency, setCurrency] = useState("INR");
  const [description, setDescription] = useState("");
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [registerMode, setRegisterMode] = useState(false);
  const [notes, setNotes] = useState("");
  const [roadmap, setRoadmap] =
    useState<RoadmapResult | null>(null);
  const [salary, setSalary] =
    useState<SalaryResult | null>(null);
  const [demand, setDemand] =
    useState<DemandResult | null>(null);
  const [interview, setInterview] =
    useState<InterviewResult | null>(null);
  const [safety, setSafety] =
    useState<SafetyResult | null>(null);
  const [profile, setProfile] =
    useState<Profile | null>(null);
  const [applications, setApplications] =
    useState<Application[]>([]);
  const [questionIndex, setQuestionIndex] = useState(0);
  const [answers, setAnswers] =
    useState<Record<number, string>>({});
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const authorization = {
    headers: {
      Authorization: `Bearer ${token}`,
    },
  };
  useEffect(() => {
    if (!token) {
      setProfile(null);
      setApplications([]);
      return;
    }
    const controller = new AbortController();
    const config = {
      headers: {
        Authorization: `Bearer ${token}`,
      },
      signal: controller.signal,
    };
    if (page === "account") {
      api.get<Profile>("/api/auth/me", config)
        .then((response) => setProfile(response.data))
        .catch((err) => {
          if (controller.signal.aborted) return;
          if (axios.isAxiosError(err) &&
              err.response?.status === 401) {
            setToken("");
          }
          setError(errorMessage(err));
        });
    }
    if (page === "applications") {
      api.get<Application[]>("/api/applications", config)
        .then((response) => setApplications(response.data))
        .catch((err) => {
          if (controller.signal.aborted) return;
          if (axios.isAxiosError(err) &&
              err.response?.status === 401) {
            setToken("");
          }
          setError(errorMessage(err));
        });
    }
    return () => controller.abort();
  }, [page, token, setToken]);
  useEffect(() => {
    if (page !== "salary") return;
    const controller = new AbortController();
    api.get<DemandResult>(
      "/api/intelligence/skill-demand",
      { signal: controller.signal }
    )
      .then((response) => setDemand(response.data))
      .catch((err) => {
        if (!controller.signal.aborted) {
          setError(errorMessage(err));
        }
      });
    return () => controller.abort();
  }, [page]);
  function selectedSkills() {
    return skills
      .split(",")
      .map((skill) => skill.trim())
      .filter(Boolean);
  }
  async function run(action: () => Promise<void>) {
    setLoading(true);
    setError("");
    setMessage("");
    try {
      await action();
    } catch (err) {
      if (
        axios.isAxiosError(err) &&
        err.response?.status === 401 &&
        token
      ) {
        setToken("");
        setError("Session expired. Please log in again.");
      } else {
        setError(errorMessage(err));
      }
    } finally {
      setLoading(false);
    }
  }
  async function reloadApplications() {
    const response = await api.get<Application[]>(
      "/api/applications",
      authorization
    );
    setApplications(response.data);
  }
  async function generateRoadmap() {
    setRoadmap(null);
    await run(async () => {
      const response = await api.post<RoadmapResult>(
        "/api/career/roadmap",
        {
          job_id: Number(jobId),
          current_skills: selectedSkills(),
        }
      );
      setRoadmap(response.data);
    });
  }
  async function estimateSalary() {
    setSalary(null);
    await run(async () => {
      const response = await api.get<SalaryResult>(
        "/api/intelligence/salary-estimate",
        {
          params: {
            role,
            location,
            currency,
          },
        }
      );
      setSalary(response.data);
    });
  }
  async function prepareInterview() {
    setInterview(null);
    await run(async () => {
      const response = await api.post<InterviewResult>(
        `/api/interview/${jobId}`,
        { current_skills: selectedSkills() }
      );
      setInterview(response.data);
      setQuestionIndex(0);
      setAnswers({});
    });
  }
  async function checkSafety() {
    setSafety(null);
    await run(async () => {
      const response = await api.post<SafetyResult>(
        "/api/safety/check",
        { description }
      );
      setSafety(response.data);
    });
  }
  async function authenticate() {
    await run(async () => {
      if (registerMode) {
        await api.post("/api/auth/register", {
          username,
          email,
          password,
        });
        setRegisterMode(false);
        setPassword("");
        setMessage("Registration successful. Please log in.");
        return;
      }
      const form = new URLSearchParams();
      form.set("username", username);
      form.set("password", password);
      form.set("grant_type", "password");
      const response = await api.post<{
        access_token: string;
      }>("/api/auth/login", form, {
        headers: {
          "Content-Type": "application/x-www-form-urlencoded",
        },
      });
      setToken(response.data.access_token);
      setPassword("");
      setMessage("Login successful.");
    });
  }
  async function saveApplication() {
    await run(async () => {
      await api.post(
        "/api/applications",
        {
          job_id: Number(jobId),
          status: "Saved",
          notes,
        },
        authorization
      );
      await reloadApplications();
      setNotes("");
      setMessage("Job saved successfully.");
    });
  }
  async function updateApplication(
    id: number,
    status: string
  ) {
    await run(async () => {
      await api.patch(
        `/api/applications/${id}`,
        { status },
        authorization
      );
      await reloadApplications();
      setMessage("Application status updated.");
    });
  }
  async function removeApplication(id: number) {
    if (!window.confirm("Remove this saved application?")) {
      return;
    }
    await run(async () => {
      await api.delete(
        `/api/applications/${id}`,
        authorization
      );
      await reloadApplications();
      setMessage("Application removed.");
    });
  }
  function jobSelector() {
    return <>
      <SmartAutocomplete kind="job" label="Find and select a job" value={jobSearch}
        placeholder="Type a job title or company name" disabled={loading}
        onChange={value=>{setJobSearch(value);setJobId("");}}
        onSelect={item=>setJobId(String(item.job_id ?? ""))}/>
      <small role="status">{jobId ? "Job selected. You can continue." : "Select a listing from the suggestions to continue."}</small>
    </>;
  }
  function skillInput() {
    return <>
      <label className="tool-field">
        Your current skills
        <input placeholder="Python, React, SQL, Git" value={skills} onChange={e=>setSkills(e.target.value)}/>
        <small>Separate each skill with a comma, or add a suggested skill below.</small>
      </label>
      <SmartAutocomplete kind="skill" label="Add a skill" value={skillDraft} onChange={setSkillDraft} disabled={loading}
        placeholder="Start typing a skill" onSelect={item=>{
          setSkills(old=>{const values=old.split(",").map(s=>s.trim()).filter(Boolean);return values.some(s=>s.toLowerCase()===item.value.toLowerCase())?old:[...values,item.value].join(", ");});
          setSkillDraft("");
        }}/>
    </>;
  }
  return (
    <main className="career-tools">
      <div className="tool-heading">
        <span>AI CAREER INTELLIGENCE</span>
        <h1>{TITLES[page]}</h1>
      </div>
      {error && (
        <div className="tool-error" role="alert">
          {error}
        </div>
      )}
      {message && (
        <div className="tool-success" role="status">
          {message}
        </div>
      )}
      {page === "roadmap" && (
        <>
          <section className="tool-card">
            <h2>Build your learning plan</h2>
            {jobSelector()}
            {skillInput()}
            <button
              disabled={loading || !jobId}
              onClick={generateRoadmap}
            >
              {loading ? "Generating..." : "Generate Roadmap"}
            </button>
          </section>
          {roadmap && (
            <section className="tool-card">
              <h2>{roadmap.target_role}</h2>
              <p>{roadmap.company}</p>
              <div className="tool-metrics">
                <div>
                  <small>Skill coverage</small>
                  <strong>{roadmap.readiness_score}%</strong>
                </div>
                <div>
                  <small>Missing skills</small>
                  <strong>{roadmap.missing_skills.length}</strong>
                </div>
                <div>
                  <small>Estimated weeks</small>
                  <strong>{roadmap.estimated_total_weeks}</strong>
                </div>
              </div>
              <h3>Matched Skills</h3>
              <p>{roadmap.existing_skills.join(", ") || "None detected"}</p>
              {roadmap.roadmap.length === 0 && (
                <p>No listed skill gaps were identified.</p>
              )}
              {roadmap.roadmap.map((step) => (
                <article
                  className="tool-result-row"
                  key={step.phase}
                >
                  <h3>Phase {step.phase}: {step.skill}</h3>
                  <p>Estimated duration: {step.estimated_weeks} weeks</p>
                  <p>{step.practice_task}</p>
                  <p>{step.milestone}</p>
                  {step.learning_resource?.startsWith("https://") && (
                    <a
                      href={step.learning_resource}
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      Open Learning Resource
                    </a>
                  )}
                </article>
              ))}
              <small>
                Learning durations are approximate planning estimates.
              </small>
            </section>
          )}
        </>
      )}
      {page === "salary" && (
        <>
          <section className="tool-card">
            <h2>Explore salary estimates</h2>
            <SmartAutocomplete kind="role" label="Job role" value={role} onChange={setRole} placeholder="Start typing a job role"/>
            <SmartAutocomplete kind="location" label="Preferred location" value={location} onChange={setLocation} placeholder="Optional"/>
            <label className="tool-field">Salary currency
              <select value={currency} onChange={e=>setCurrency(e.target.value)}>
                {["INR","EUR","USD","GBP","CAD","AUD","CHF"].map(code=><option key={code}>{code}</option>)}
              </select>
              <small>Explicit monthly salaries are annualized. No currency conversions or guessed salary periods.</small>
            </label>
            <button
              disabled={loading || role.trim().length < 2}
              onClick={estimateSalary}
            >
              {loading ? "Calculating..." : "Estimate Salary"}
            </button>
          </section>
          {salary && (
            <section className="tool-card">
              <h2>Salary Results</h2>
              <p>Matching listings: {salary.matching_jobs ?? salary.samples}</p>
              <p>Comparable salary records: {salary.samples}</p>
              {salary.available_currencies && <p>Available salary currencies: {salary.available_currencies.join(", ") || "None"}</p>}
              {salary.sources && salary.sources.length > 0 && <p>Sources: {salary.sources.join(", ")}</p>}
              {salary.status === "available" ? (
                <>
                  <h3>
                    Median annual salary:
                    {" "}{money(
                      salary.median_salary ?? 0,
                      salary.currency
                    )}
                  </h3>
                  <p>
                    Estimated range:
                    {" "}{money(
                      salary.estimated_min ?? 0,
                      salary.currency
                    )}
                    {" - "}{money(
                      salary.estimated_max ?? 0,
                      salary.currency
                    )}
                  </p>
                </>
              ) : (
                <>
                  <p>{salary.message}</p>
                  {salary.observed_min != null && salary.observed_max != null && <p>Observed annual range (small sample): {money(salary.observed_min,salary.currency)} – {money(salary.observed_max,salary.currency)}</p>}
                  {salary.samples === 0 && <p>Salary unavailable does not mean zero pay.</p>}
                </>
              )}
              <small>
                Estimates use available comparable job records.
                They are not guaranteed salary offers.
              </small>
            </section>
          )}
          {demand && (
            <section className="tool-card">
              <h2>Current Skill Demand</h2>
              <p>Live records analyzed: {demand.total_jobs}</p>
              {demand.skills.map((item) => (
                <div
                  className="demand-row"
                  key={item.skill}
                >
                  <div className="demand-label">
                    <strong>{item.skill}</strong>
                    <span>{item.job_count} jobs</span>
                  </div>
                  <div className="tool-progress">
                    <div
                      style={{
                        width: `${item.demand_percentage}%`,
                      }}
                    />
                  </div>
                  <small>{item.demand_percentage}% of listings</small>
                </div>
              ))}
            </section>
          )}
        </>
      )}
      {page === "interview" && (
        <>
          <section className="tool-card">
            <h2>Prepare for your target role</h2>
            {jobSelector()}
            {skillInput()}
            <button
              disabled={loading || !jobId}
              onClick={prepareInterview}
            >
              {loading ? "Preparing..." : "Generate Questions"}
            </button>
          </section>
          {interview && interview.questions.length > 0 && (
            <section className="tool-card">
              <h2>{interview.role}</h2>
              <p>{interview.company}</p>
              <p>
                Question {questionIndex + 1} of
                {" "}{interview.questions.length}
              </p>
              <div className="tool-progress">
                <div
                  style={{
                    width: `${
                      (questionIndex + 1) /
                      interview.questions.length * 100
                    }%`,
                  }}
                />
              </div>
              <h3>
                {interview.questions[questionIndex].category}
              </h3>
              <h2>
                {interview.questions[questionIndex].question}
              </h2>
              <textarea
                rows={7}
                placeholder="Practice your answer here..."
                value={answers[questionIndex] || ""}
                onChange={(e) => setAnswers({
                  ...answers,
                  [questionIndex]: e.target.value,
                })}
              />
              <div className="tool-actions">
                <button
                  disabled={questionIndex === 0}
                  onClick={() => setQuestionIndex(
                    (value) => value - 1
                  )}
                >
                  Previous
                </button>
                <button
                  disabled={
                    questionIndex >=
                    interview.questions.length - 1
                  }
                  onClick={() => setQuestionIndex(
                    (value) => value + 1
                  )}
                >
                  Next Question
                </button>
              </div>
              <small>
                Practice answers stay in this page session.
                Automatic answer grading is not enabled.
              </small>
            </section>
          )}
        </>
      )}
      {page === "safety" && (
        <>
          <section className="tool-card">
            <h2>Analyze a suspicious job advertisement</h2>
            <textarea
              rows={8}
              maxLength={30000}
              placeholder="Paste the job advertisement..."
              value={description}
              onChange={(e) => setDescription(e.target.value)}
            />
            <button
              disabled={loading || description.length < 10}
              onClick={checkSafety}
            >
              {loading ? "Checking..." : "Check Job Safety"}
            </button>
          </section>
          {safety && (
            <section className="tool-card">
              <h2>{safety.risk_level}</h2>
              <div className="safety-score">
                {safety.warning_score}/100
              </div>
              <div className="tool-progress">
                <div
                  style={{
                    width: `${safety.warning_score}%`,
                    background: "#dc2626",
                  }}
                />
              </div>
              <h3>Detected Warning Signs</h3>
              {safety.warnings.length === 0 && (
                <p>No configured warning patterns detected.</p>
              )}
              {safety.warnings.map((warning) => (
                <p key={warning}>{warning}</p>
              ))}
              <h3>Safety Advice</h3>
              {safety.advice.map((advice) => (
                <p key={advice}>{advice}</p>
              ))}
              <small>{safety.disclaimer}</small>
            </section>
          )}
        </>
      )}
      {page === "account" && (
        <section className="tool-card">
          {token ? (
            <>
              <h2>Your Profile</h2>
              {profile ? (
                <>
                  <p>Username: {profile.username}</p>
                  <p>Email: {profile.email}</p>
                </>
              ) : (
                <p>Loading profile...</p>
              )}
              <button onClick={() => {
                setToken("");
                setProfile(null);
                setMessage("Logged out.");
              }}>
                Logout
              </button>
            </>
          ) : (
            <>
              <h2>
                {registerMode ? "Create Account" : "Login"}
              </h2>
              <form onSubmit={(e) => {
                e.preventDefault();
                void authenticate();
              }}>
                <label className="tool-field">
                  Username
                  <input
                    required
                    minLength={3}
                    maxLength={100}
                    autoComplete="username"
                    value={username}
                    onChange={(e) => setUsername(e.target.value)}
                  />
                </label>
                {registerMode && (
                  <label className="tool-field">
                    Email
                    <input
                      type="email"
                      required
                      autoComplete="email"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                    />
                  </label>
                )}
                <label className="tool-field">
                  Password
                  <input
                    type="password"
                    required
                    minLength={registerMode ? 12 : 1}
                    maxLength={128}
                    autoComplete={
                      registerMode
                        ? "new-password"
                        : "current-password"
                    }
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                  />
                </label>
                <div className="tool-actions">
                  <button type="submit" disabled={loading}>
                    {loading
                      ? "Processing..."
                      : registerMode
                        ? "Register"
                        : "Login"}
                  </button>
                  <button
                    type="button"
                    className="secondary-button"
                    onClick={() => {
                      setRegisterMode(!registerMode);
                      setError("");
                      setMessage("");
                    }}
                  >
                    {registerMode
                      ? "Back to Login"
                      : "Create Account"}
                  </button>
                </div>
              </form>
            </>
          )}
        </section>
      )}
      {page === "applications" && (
        !token ? (
          <section className="tool-card">
            <h2>Login Required</h2>
            <p>
              Open My Account and log in to manage your applications.
            </p>
          </section>
        ) : (
          <>
            <section className="tool-card">
              <h2>Save a Job</h2>
              {jobSelector()}
              <label className="tool-field">
                Personal notes
                <textarea
                  rows={3}
                  maxLength={3000}
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                />
              </label>
              <button
                disabled={loading || !jobId}
                onClick={saveApplication}
              >
                Save Job
              </button>
            </section>
            <section className="tool-card">
              <h2>Application Status Overview</h2>
              <div className="tool-metrics">
                {["Saved", "Applied", "Interview", "Offer", "Rejected"]
                  .map((status) => (
                    <div key={status}>
                      <small>{status}</small>
                      <strong>
                        {applications.filter(
                          (item) => item.status === status
                        ).length}
                      </strong>
                    </div>
                  ))}
              </div>
              {applications.length === 0 && (
                <p>No saved applications yet.</p>
              )}
              {applications.map((item) => (
                <article
                  key={item.id}
                  className="tool-result-row"
                >
                  <h3>{item.title}</h3>
                  <p>{item.company}</p>
                  <p>{item.notes}</p>
                  <div className="tool-actions">
                    <select
                      disabled={loading}
                      value={item.status}
                      onChange={(e) => {
                        void updateApplication(
                          item.id,
                          e.target.value
                        );
                      }}
                    >
                      {["Saved", "Applied", "Interview", "Offer", "Rejected"]
                        .map((status) => (
                          <option key={status} value={status}>
                            {status}
                          </option>
                        ))}
                    </select>
                    <button
                      className="danger-button"
                      disabled={loading}
                      onClick={() => removeApplication(item.id)}
                    >
                      Remove
                    </button>
                    {item.source !== "Demo Data" &&
                     item.source_url?.startsWith("https://") && (
                      <a
                        href={item.source_url}
                        target="_blank"
                        rel="noopener noreferrer"
                      >
                        View Original Job
                      </a>
                    )}
                  </div>
                </article>
              ))}
            </section>
          </>
        )
      )}
    </main>
  );
}
