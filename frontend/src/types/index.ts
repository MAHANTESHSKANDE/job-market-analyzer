export interface Overview {
  total_jobs: number;
  total_companies: number;
  total_skills: number;
  total_locations: number;
  remote_jobs: number;
  average_salary: number;
}

export interface Skill {
  id: number;
  name: string;
  category: string | null;
}

export interface Company {
  id: number;
  name: string;
  industry: string | null;
  location: string | null;
  website?: string | null;
}

export interface Job {
  id: number;
  title: string;
  description: string;
  location: string | null;
  job_type: string | null;
  experience_level: string | null;
  salary_min: number | null;
  salary_max: number | null;
  currency: string | null;
  salary_period: string | null;
  source: string | null;
  source_url: string | null;
  remote: boolean | null;
  is_active?: boolean | null;
  sentiment_score?: number | null;
  posted_at?: string | null;
  created_at?: string | null;
  company: Company;
  skills: Skill[];
}

export interface JobList {
  total: number;
  page: number;
  limit: number;
  total_pages: number;
  jobs: Job[];
}

export interface SkillAnalytics {
  skill: string;
  job_count: number;
}

export interface LocationAnalytics {
  location: string;
  job_count: number;
}

export interface SalaryAnalytics {
  title: string;
  average_min_salary: number;
  average_max_salary: number;
  job_count: number;
  currency: string;
  salary_period?: string;
}