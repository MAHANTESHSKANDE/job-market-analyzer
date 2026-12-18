import { useEffect, useRef, useState } from "react";
import {
  BriefcaseBusiness,
  Building2,
  Layers,
  IndianRupee,
  MapPin,
  Activity,
  RefreshCw,
  ChartNoAxesCombined,
  AlertCircle,
  ExternalLink,
} from "lucide-react";
import {
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import api from "../services/api";
import SmartAutocomplete from "./SmartAutocomplete";
import { listingSalary } from "../services/listing";
import type {
  Overview,
  JobList,
  Job,
  SkillAnalytics,
  LocationAnalytics,
  SalaryAnalytics,
} from "../types";
const COLORS = [
  "#2563eb",
  "#14b8a6",
  "#8b5cf6",
  "#f59e0b",
  "#ec4899",
  "#06b6d4",
  "#6366f1",
  "#10b981",
  "#94a3b8",
];
export type DiscoveryFilters = {title?: string; company?: string; skill?: string; beginner?: boolean};
export default function Dashboard({initial = {}, onDiscover}: {initial?: DiscoveryFilters; onDiscover?: () => void}) {
  const [overview, setOverview] =
    useState<Overview | null>(null);
  const [jobs, setJobs] =
    useState<JobList | null>(null);
  const [skills, setSkills] =
    useState<SkillAnalytics[]>([]);
  const [locations, setLocations] =
    useState<LocationAnalytics[]>([]);
  const [salaries, setSalaries] =
    useState<SalaryAnalytics[]>([]);
  const [search, setSearch] = useState("");
  const [location, setLocation] = useState("");
  const [skill, setSkill] = useState(initial.skill || "");
  const [title, setTitle] = useState(initial.title || "");
  const [company, setCompany] = useState(initial.company || "");
  const [beginner, setBeginner] = useState(initial.beginner || false);
  const [remote, setRemote] = useState(false);
  const [salaryOnly, setSalaryOnly] = useState(false);
  const [days, setDays] = useState("");
  const [sort, setSort] = useState("recent");
  const [compare, setCompare] = useState<Job[]>([]);
  const [saved, setSaved] = useState<DiscoveryFilters & {search?: string; location?: string; remote?: boolean; salaryOnly?: boolean; days?: string; sort?: string} | null>(() => {
    try { return JSON.parse(localStorage.getItem("jma-discovery-search-v1") || "null"); } catch { return null; }
  });
  const [savedMessage, setSavedMessage] = useState("");
  const [page, setPage] = useState(1);
  const [loading, setLoading] = useState(true);
  const [jobsLoading, setJobsLoading] = useState(true);
  const [error, setError] = useState("");
  const [jobsError, setJobsError] = useState("");
  const [refresh, setRefresh] = useState(0);
  const scrollToResults = useRef(Boolean(initial.title || initial.company || initial.skill || initial.beginner));
  useEffect(()=>{
    if (!loading && scrollToResults.current) {
      scrollToResults.current = false;
      document.getElementById("explore-jobs")?.scrollIntoView({block:"start"});
    }
  },[loading]);
  useEffect(() => {
    const controller = new AbortController();
    setLoading(true);
    setError("");
    const config = {
      signal: controller.signal,
    };
    Promise.all([
      api.get<Overview>(
        "/api/analytics/overview",
        config
      ),
      api.get<SkillAnalytics[]>(
        "/api/analytics/skills",
        config
      ),
      api.get<LocationAnalytics[]>(
        "/api/analytics/locations",
        config
      ),
      api.get<SalaryAnalytics[]>(
        "/api/analytics/salaries",
        config
      ),
    ])
      .then(([overviewRes, skillsRes, locationsRes, salariesRes]) => {
        if (controller.signal.aborted) return;
        setOverview(overviewRes.data);
        setSkills(skillsRes.data);
        setLocations(locationsRes.data);
        setSalaries(salariesRes.data);
      })
      .catch(() => {
        if (!controller.signal.aborted) {
          setError(
            "Unable to load analytics. Check your backend connection."
          );
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      });
    return () => controller.abort();
  }, [refresh]);
  useEffect(() => {
    const controller = new AbortController();
    setJobsLoading(true);
    setJobsError("");
    const timer = window.setTimeout(() => {
      api.get<JobList>("/api/jobs", {
        params: {
          search: search || undefined,
          title: title || undefined,
          company: company || undefined,
          beginner,
          remote: remote || undefined,
          salary_disclosed: salaryOnly,
          posted_days: days || undefined,
          sort,
          live_only: true,
          location: location || undefined,
          skill: skill || undefined,
          page,
          limit: 10,
        },
        signal: controller.signal,
      })
        .then((response) => {
          if (!controller.signal.aborted) {
            setJobs(response.data);
          }
        })
        .catch(() => {
          if (!controller.signal.aborted) {
            setJobsError("Unable to load job listings.");
          }
        })
        .finally(() => {
          if (!controller.signal.aborted) {
            setJobsLoading(false);
          }
        });
    }, 250);
    return () => {
      window.clearTimeout(timer);
      controller.abort();
    };
  }, [search, title, company, location, skill, beginner, remote, salaryOnly, days, sort, page, refresh]);
  function formatSalary(value: number) {
    return (value / 100000).toFixed(2);
  }
  const sortedLocations = [...locations].sort(
    (a, b) => b.job_count - a.job_count
  );
  const locationChartData = sortedLocations.slice(0, 8);
  const otherLocationsCount = sortedLocations
    .slice(8)
    .reduce(
      (total, item) => total + item.job_count,
      0
    );
  if (otherLocationsCount > 0) {
    locationChartData.push({
      location: "Other Locations",
      job_count: otherLocationsCount,
    });
  }
  const locationTotal = locations.reduce(
    (total, item) => total + item.job_count,
    0
  );
  const topSkills = [...skills]
    .sort((a, b) => b.job_count - a.job_count)
    .slice(0, 10);
  const salaryChartData = salaries
    .filter((item) =>
      Number.isFinite(item.average_min_salary) &&
      Number.isFinite(item.average_max_salary)
    )
    .slice(0, 10)
    .map((item) => ({
      title: item.title,
      minimum: item.average_min_salary / 100000,
      maximum: item.average_max_salary / 100000,
    }));
  const cards = [
    {
      label: "Total Jobs",
      value: overview?.total_jobs ?? 0,
      icon: BriefcaseBusiness,
      color: "blue",
    },
    {
      label: "Companies",
      value: overview?.total_companies ?? 0,
      icon: Building2,
      color: "purple",
    },
    {
      label: "Unique Skills",
      value: overview?.total_skills ?? 0,
      icon: Layers,
      color: "green",
    },
    {
      label: "Average Annual Salary",
      value:
        overview &&
        overview.average_salary != null &&
        salaryChartData.length > 0
          ? `INR ${formatSalary(overview.average_salary)} LPA`
          : "Not available",
      icon: IndianRupee,
      color: "orange",
    },
  ];
  return (
    <div className="market-app">
      <header className="market-header">
        <div className="brand">
          <div className="brand-icon">
            <ChartNoAxesCombined size={25} />
          </div>
          <div>
            <h1>Job Market Analyzer</h1>
            <p>AI-Powered Career Intelligence Platform</p>
          </div>
        </div>
        <div className="header-actions">
          <span className="connection-status">
            <Activity size={16} />
            {loading
              ? "Checking..."
              : error
              ? "Analytics unavailable"
              : "API Connected"}
          </span>
          <button
            className="refresh-button"
            onClick={() => {
              setPage(1);
              setRefresh((value) => value + 1);
            }}
          >
            <RefreshCw size={17} />
            Refresh
          </button>
        </div>
      </header>
      <main className="market-container">
        <section className="page-heading">
          <div>
            <span className="eyebrow">
              MARKET INTELLIGENCE
            </span>
            <h2>Market Overview</h2>
            <p>
              Explore job opportunities, in-demand skills,
              locations and salary insights.
            </p>
          </div>
          <span className="demo-label">
            Job Market Listings
          </span>
        </section>
        {error && (
          <div className="error-message">
            <AlertCircle size={20} />
            {error}
          </div>
        )}
        {loading ? (
          <div className="loading-panel">
            Loading market analytics...
          </div>
        ) : overview && !error ? (
          <>
            <section className="stats-grid">
              {cards.map((card) => {
                const Icon = card.icon;
                return (
                  <article
                    className="stat-card"
                    key={card.label}
                  >
                    <div className={`stat-icon ${card.color}`}>
                      <Icon size={23} />
                    </div>
                    <p>{card.label}</p>
                    <h3>{card.value}</h3>
                    <span>Current dataset</span>
                  </article>
                );
              })}
            </section>
            <section className="charts-grid">
              <article className="chart-card safe-chart-card">
                <h3>Most Demanded Skills</h3>
                <p>Top 10 skills across available jobs</p>
                {topSkills.length === 0 ? (
                  <div className="loading-panel">
                    No skill data available.
                  </div>
                ) : (
                  <ResponsiveContainer
                    width="100%"
                    height={350}
                    minWidth={0}
                  >
                    <BarChart
                      data={topSkills}
                      layout="vertical"
                      margin={{
                        left: 10,
                        right: 20,
                        top: 10,
                        bottom: 10,
                      }}
                    >
                      <CartesianGrid
                        strokeDasharray="3 3"
                        horizontal={false}
                        stroke="#e2e8f0"
                      />
                      <XAxis
                        type="number"
                        allowDecimals={false}
                      />
                      <YAxis
                        type="category"
                        dataKey="skill"
                        width={125}
                        tick={{ fontSize: 11 }}
                      />
                      <Tooltip />
                      <Bar
                        dataKey="job_count"
                        name="Jobs"
                        fill="#6366f1"
                        radius={[0, 5, 5, 0]}
                      />
                    </BarChart>
                  </ResponsiveContainer>
                )}
              </article>
              <article className="chart-card safe-chart-card">
                <h3>Jobs by Location</h3>
                <p>Top 8 locations and remaining reported locations</p>
                {locationChartData.length === 0 ? (
                  <div className="loading-panel">
                    No location data available.
                  </div>
                ) : (
                  <>
                    <ResponsiveContainer
                      width="100%"
                      height={255}
                      minWidth={0}
                    >
                      <PieChart>
                        <Pie
                          data={locationChartData}
                          dataKey="job_count"
                          nameKey="location"
                          innerRadius={60}
                          outerRadius={100}
                          paddingAngle={2}
                        >
                          {locationChartData.map(
                            (item, index) => (
                              <Cell
                                key={`${item.location}-${index}`}
                                fill={
                                  COLORS[index % COLORS.length]
                                }
                              />
                            )
                          )}
                        </Pie>
                        <Tooltip />
                      </PieChart>
                    </ResponsiveContainer>
                    <div className="location-legend">
                      {locationChartData.map(
                        (item, index) => (
                          <div
                            key={`${item.location}-${index}`}
                            className="location-legend-item"
                          >
                            <span
                              className="location-legend-dot"
                              style={{
                                backgroundColor:
                                  COLORS[index % COLORS.length],
                              }}
                            />
                            <span
                              className="location-legend-name"
                              title={item.location}
                            >
                              {item.location}
                            </span>
                            <strong>
                              {item.job_count}
                            </strong>
                          </div>
                        )
                      )}
                    </div>
                    <div className="location-chart-summary">
                      {locations.length} reported locations
                      {" | "}
                      {locationTotal} jobs represented
                    </div>
                  </>
                )}
              </article>
            </section>
            <section className="chart-card salary-chart safe-chart-card">
              <h3>Salary Comparison</h3>
              <p>Average annual salary ranges in INR lakh</p>
              {salaryChartData.length === 0 ? (
                <div className="salary-empty-state">
                  <IndianRupee size={35} />
                  <h3>Salary information unavailable</h3>
                  <p>
                    Current listings do not contain enough usable
                    annual salary information.
                  </p>
                </div>
              ) : (
                <ResponsiveContainer
                  width="100%"
                  height={350}
                  minWidth={0}
                >
                  <BarChart
                    data={salaryChartData}
                    margin={{
                      bottom: 75,
                      right: 20,
                    }}
                  >
                    <CartesianGrid
                      strokeDasharray="3 3"
                      stroke="#e2e8f0"
                    />
                    <XAxis
                      dataKey="title"
                      angle={-30}
                      textAnchor="end"
                      interval={0}
                      tick={{ fontSize: 10 }}
                    />
                    <YAxis
                      unit=" L"
                      width={55}
                    />
                    <Tooltip />
                    <Legend verticalAlign="top" />
                    <Bar
                      dataKey="minimum"
                      name="Minimum Salary (LPA)"
                      fill="#93c5fd"
                      radius={[4, 4, 0, 0]}
                    />
                    <Bar
                      dataKey="maximum"
                      name="Maximum Salary (LPA)"
                      fill="#2563eb"
                      radius={[4, 4, 0, 0]}
                    />
                  </BarChart>
                </ResponsiveContainer>
              )}
            </section>
          </>
        ) : null}
        <section className="jobs-section" id="explore-jobs">
          <div className="section-heading">
            <div>
              <h3>Explore Jobs</h3>
              <p>
                Search and filter available job records
              </p>
            </div>
            <span className="result-count">
              {jobs?.total ?? 0} results
            </span>
          </div>
          <div className="discovery-filters">
            <SmartAutocomplete kind="all" label="Keywords" value={search} placeholder="Job title, company or skill"
              onChange={v => {setSearch(v); setPage(1);}}
              onSelect={item => {
                setSearch("");
                if (item.kind === "role") setTitle(item.value);
                else if (item.kind === "company") setCompany(item.value);
                else if (item.kind === "skill") setSkill(item.value);
                setPage(1);
              }}/>
            <SmartAutocomplete kind="role" label="Job role" value={title} placeholder="e.g. Developer"
              onChange={v => {setTitle(v); setPage(1);}}/>
            <SmartAutocomplete kind="company" label="Company" value={company} placeholder="Start typing a company"
              onChange={v => {setCompany(v); setPage(1);}}/>
            <SmartAutocomplete kind="location" label="Location" value={location} placeholder="Any location"
              onChange={v => {setLocation(v); setPage(1);}}/>
            <SmartAutocomplete kind="skill" label="Skill" value={skill} placeholder="e.g. Python"
              onChange={v => {setSkill(v); setPage(1);}}/>
            <label className="discovery-filter-label">Date posted
              <select value={days} onChange={e=>{setDays(e.target.value);setPage(1);}}>
                <option value="">Any time</option><option value="7">Last 7 days</option><option value="30">Last 30 days</option>
              </select>
            </label>
            <label className="discovery-filter-label">Sort by
              <select value={sort} onChange={e=>{setSort(e.target.value);setPage(1);}}>
                <option value="recent">Newest first</option><option value="title">Job title A–Z</option>
              </select>
            </label>
          </div>
          <div className="discovery-actions">
            <label><input type="checkbox" checked={beginner} onChange={e=>{setBeginner(e.target.checked);setPage(1);}}/> Fresher / internship signals</label>
            <label><input type="checkbox" checked={remote} onChange={e=>{setRemote(e.target.checked);setPage(1);}}/> Remote</label>
            <label><input type="checkbox" checked={salaryOnly} onChange={e=>{setSalaryOnly(e.target.checked);setPage(1);}}/> Salary disclosed</label>
            <button onClick={()=>{setSearch("");setTitle("");setCompany("");setLocation("");setSkill("");setBeginner(false);setRemote(false);setSalaryOnly(false);setDays("");setSort("recent");setPage(1);}}>Clear filters</button>
            {onDiscover && <button onClick={onDiscover}>Not sure what role? Discover careers</button>}
            <button onClick={()=>{
              const current = {search,title,company,location,skill,beginner,remote,salaryOnly,days,sort};
              try {localStorage.setItem("jma-discovery-search-v1",JSON.stringify(current));setSaved(current);setSavedMessage("Search saved on this browser.");} catch {setSavedMessage("Could not save search.");}
            }}>Save search</button>
            {saved && <><button onClick={()=>{setSearch(saved.search||"");setTitle(saved.title||"");setCompany(saved.company||"");setLocation(saved.location||"");setSkill(saved.skill||"");setBeginner(!!saved.beginner);setRemote(!!saved.remote);setSalaryOnly(!!saved.salaryOnly);setDays(saved.days||"");setSort(saved.sort||"recent");setPage(1);}}>Restore saved search</button>
            <button onClick={()=>{try {localStorage.removeItem("jma-discovery-search-v1");setSaved(null);setSavedMessage("Saved search removed.");} catch {setSavedMessage("Could not remove saved search.");}}}>Remove saved search</button></>}
          </div>
          {savedMessage && <p role="status" className="discovery-note">{savedMessage}</p>}
          <p className="discovery-note">Fresher filter uses explicit listing signals, not guaranteed eligibility. Remote may be location-restricted. Searches show imported non-demo records; verify availability at the source.</p>
          {compare.length > 0 && <section className="compare-panel">
            <div className="section-heading"><h3>Compare jobs ({compare.length}/3)</h3><button className="compare-button" onClick={()=>setCompare([])}>Clear comparison</button></div>
            <div className="compare-grid">{compare.map(job=><article key={job.id}>
              <h4>{job.title}</h4><p>{job.company.name}</p><p><strong>Location:</strong> {job.location||"Not specified"}</p>
              <p><strong>Work mode:</strong> {job.remote?"Remote (check eligibility)":"Remote not confirmed"}</p>
              <p><strong>Experience:</strong> {job.experience_level||"Not specified"}</p>
              <p><strong>Salary:</strong> {listingSalary(job)}</p>
              <p><strong>Skills:</strong> {job.skills.map(s=>s.name).join(", ")||"Not detected"}</p>
              <button className="compare-button" onClick={()=>setCompare(old=>old.filter(j=>j.id!==job.id))}>Remove</button>
            </article>)}</div>
          </section>}
          {jobsLoading ? (
            <div className="loading-panel">
              Loading jobs...
            </div>
          ) : jobsError ? (
            <div className="error-message">
              {jobsError}
            </div>
          ) : (
            <div className="table-wrapper">
              <table className="jobs-table">
                <thead>
                  <tr>
                    <th>Job Title</th>
                    <th>Company</th>
                    <th>Location</th>
                    <th>Listed Salary</th>
                    <th>Required Skills</th>
                    <th>Experience</th>
                  </tr>
                </thead>
                <tbody>
                  {jobs?.jobs.map((job) => (
                    <tr key={job.id}>
                      <td>
                        <strong>{job.title}</strong>
                        <small>Posted: {job.posted_at ? new Date(job.posted_at).toLocaleDateString() : "Not provided"}</small>
                        <button type="button" className="compare-button" aria-pressed={compare.some(j=>j.id===job.id)}
                          disabled={compare.length>=3 && !compare.some(j=>j.id===job.id)}
                          onClick={()=>setCompare(old=>old.some(j=>j.id===job.id)?old.filter(j=>j.id!==job.id):[...old,job])}>
                          {compare.some(j=>j.id===job.id)?"Added to compare":"Compare"}
                        </button>
                        <small>
                          {job.job_type || "Not specified"}
                        </small>
                        {job.source && (
                          <small className="job-source-label">
                            Source: {job.source}
                          </small>
                        )}
                        {job.source_url &&
                          job.source_url.startsWith("https://") &&
                          job.source !== "Demo Data" && (
                            <a
                              className="original-job-link"
                              href={job.source_url}
                              target="_blank"
                              rel="noopener noreferrer"
                            >
                              View Original Job
                              <ExternalLink size={13} />
                            </a>
                          )}
                      </td>
                      <td>
                        {job.company.name}
                      </td>
                      <td>
                        <span className="location-cell">
                          <MapPin size={15} />
                          {job.location || "Not specified"}
                        </span>
                        {job.remote && (
                          <small className="remote-job-label">
                            Remote
                          </small>
                        )}
                      </td>
                      <td>
                        <strong className="salary-text">
                          {listingSalary(job)}
                        </strong>
                      </td>
                      <td>
                        <div className="skill-tags">
                          {job.skills.length > 0 ? (
                            job.skills.map((item) => (
                              <span key={item.id}>
                                {item.name}
                              </span>
                            ))
                          ) : (
                            <small>No skills detected</small>
                          )}
                        </div>
                      </td>
                      <td>
                        <span className="experience-badge">
                          {job.experience_level || "Not specified"}
                        </span>
                      </td>
                    </tr>
                  ))}
                  {jobs?.jobs.length === 0 && (
                    <tr>
                      <td
                        colSpan={6}
                        className="empty-message"
                      >
                        No jobs match your filters. Try removing a filter or choosing a suggestion.
                      </td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          )}
          <div className="pagination">
            <button
              disabled={page <= 1 || jobsLoading}
              onClick={() => setPage((value) => value - 1)}
            >
              Previous
            </button>
            <span>
              Page {page} of{" "}
              {Math.max(jobs?.total_pages ?? 1, 1)}
            </span>
            <button
              disabled={
                jobsLoading ||
                page >= (jobs?.total_pages ?? 1)
              }
              onClick={() => setPage((value) => value + 1)}
            >
              Next
            </button>
          </div>
        </section>
        <footer className="market-footer">
          AI-Powered Job Market Analyzer
          <br />
          React + FastAPI + PostgreSQL + Machine Learning
          <br />
          Verify vacancy availability and eligibility
          on the original job listing before applying.
          Demo records, if present, are fictional.
        </footer>
      </main>
    </div>
  );
}
