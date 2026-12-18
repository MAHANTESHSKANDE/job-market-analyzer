type Salary = {salary_min: number | null; salary_max: number | null; currency: string | null; salary_period: string | null};
export function listingSalary(job: Salary): string {
  if (job.salary_min == null || job.salary_max == null || !job.currency || !job.salary_period) return "Not disclosed";
  if (job.currency === "INR" && job.salary_period === "year") return `₹${(job.salary_min/100000).toFixed(2)}–${(job.salary_max/100000).toFixed(2)} LPA`;
  return `${job.currency} ${job.salary_min.toLocaleString()}–${job.salary_max.toLocaleString()} / ${job.salary_period}`;
}
