import { useState } from "react";
import {
  LayoutDashboard,
  Compass,
  Brain,
  Route,
  IndianRupee,
  MessageCircle,
  ShieldCheck,
  BriefcaseBusiness,
  UserCircle,
} from "lucide-react";
import Dashboard from "./components/Dashboard";
import type { DiscoveryFilters } from "./components/Dashboard";
import CareerDiscovery from "./components/CareerDiscovery";
import ResumeAnalyzer from "./components/ResumeAnalyzer";
import CareerTools from "./components/CareerTools";
import type {
  ToolPage
} from "./components/CareerTools";
import useWebSocket from "./hooks/useWebSocket";
import "./styles/Dashboard.css";
import "./styles/ResumeAnalyzer.css";
import "./styles/CareerTools.css";
import "./styles/DashboardFix.css";
import "./styles/Discovery.css";
type Page = "dashboard" | "resume" | "discover" | ToolPage;
const MENU = [
  {
    id: "dashboard",
    label: "Market Dashboard",
    icon: LayoutDashboard,
  },
  {
    id: "discover",
    label: "Career Discovery",
    icon: Compass,
  },
  {
    id: "resume",
    label: "AI Resume Analyzer",
    icon: Brain,
  },
  {
    id: "roadmap",
    label: "Career Roadmap",
    icon: Route,
  },
  {
    id: "salary",
    label: "Salary Intelligence",
    icon: IndianRupee,
  },
  {
    id: "interview",
    label: "Interview Preparation",
    icon: MessageCircle,
  },
  {
    id: "safety",
    label: "Job Safety Checker",
    icon: ShieldCheck,
  },
  {
    id: "applications",
    label: "My Applications",
    icon: BriefcaseBusiness,
  },
  {
    id: "account",
    label: "My Account",
    icon: UserCircle,
  },
] as const;
function App() {
  const [page, setPage] =
    useState<Page>("dashboard");
  const [filters, setFilters] = useState<DiscoveryFilters>({});
  const [token, setToken] =
    useState("");
  const { connected, totalJobs } =
    useWebSocket();
  return (
    <div className="platform-shell">
      <aside className="platform-sidebar">
        <div className="platform-sidebar-brand">
          <Brain
            size={32}
            color="#60a5fa"
          />
          <h2>Job Market Analyzer</h2>
          <p>AI Career Intelligence Platform</p>
        </div>
        <nav
          className="platform-menu"
          aria-label="Main navigation"
        >
          {MENU.map((item) => {
            const Icon = item.icon;
            return (
              <button
                key={item.id}
                className={
                  page === item.id
                    ? "active"
                    : ""
                }
                aria-pressed={page === item.id}
                onClick={() => {if (item.id === "dashboard") setFilters({});setPage(item.id);}}
              >
                <Icon size={19} />
                {item.label}
              </button>
            );
          })}
        </nav>
      </aside>
      <div className="platform-content">
        <div className="platform-live-status">
          <span
            style={{
              color: connected
                ? "#059669"
                : "#d97706",
              fontWeight: 600,
            }}
          >
            {connected
              ? "Live Updates Connected"
              : "Connecting to live updates..."}
          </span>
          <span>
            Active jobs: {totalJobs ?? "Loading..."}
          </span>
          <span>
            {token
              ? "Logged In"
              : "Guest Mode"}
          </span>
        </div>
        {page === "dashboard" ? (
          <Dashboard initial={filters} onDiscover={()=>setPage("discover")}/>
        ) : page === "discover" ? (
          <CareerDiscovery onBrowse={value=>{setFilters(value);setPage("dashboard");}}/>
        ) : page === "resume" ? (
          <ResumeAnalyzer />
        ) : (
          <CareerTools
            key={page}
            page={page}
            token={token}
            setToken={setToken}
          />
        )}
      </div>
    </div>
  );
}
export default App;
