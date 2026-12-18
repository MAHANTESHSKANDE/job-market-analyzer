import { useEffect, useState } from "react";
import SmartAutocomplete from "./SmartAutocomplete";
import api from "../services/api";
import type { DiscoveryFilters } from "./Dashboard";
import type { JobList } from "../types";
const paths = [
  {interest:"Programming", roles:[["Software Developer","Build and maintain applications."],["Backend Developer","Build APIs and data services."],["QA Engineer","Test software and improve reliability."]]},
  {interest:"Data & numbers",roles:[["Data Analyst","Interpret data and communicate findings."],["Data Engineer","Build reliable data pipelines."],["Business Analyst","Translate business needs into requirements."]]},
  {interest:"Design",roles:[["UI/UX Designer","Design usable digital experiences."],["Product Designer","Research user needs and design products."]]},
  {interest:"Security",roles:[["Security Analyst","Monitor and investigate security risks."],["Security Engineer","Build and maintain security controls."]]},
  {interest:"AI & automation",roles:[["Machine Learning Engineer","Build and evaluate ML systems."],["AI Engineer","Integrate AI into applications."]]},
  {interest:"People & business",roles:[["Customer Success","Help customers achieve their goals."],["Marketing","Plan and evaluate campaigns."],["Operations","Improve processes and service delivery."]]},
];
type CompanyInfo = {name:string;total:number;remote:number;locations:{name:string;count:number}[];skills:{name:string;count:number}[];roles:{name:string;count:number}[];note:string};
function RoleCard({role, description, beginner, onBrowse}: {role:string;description:string;beginner:boolean;onBrowse:(filters:DiscoveryFilters)=>void}) {
  const [count,setCount] = useState<number|null>(null);
  const [error,setError] = useState(false);
  useEffect(()=>{
    const controller = new AbortController();
    setCount(null);setError(false);
    api.get<JobList>("/api/jobs",{params:{title:role,beginner,live_only:true,limit:1},signal:controller.signal})
      .then(r=>{if(!controller.signal.aborted)setCount(r.data.total);})
      .catch(()=>{if(!controller.signal.aborted)setError(true);});
    return ()=>controller.abort();
  },[role,beginner]);
  return <article className="discovery-role"><h3>{role}</h3><p>{description}</p>
    <p><strong>{error?"Count unavailable":count===null?"Checking listings…":count+" matching listings"}</strong></p>
    <button onClick={()=>onBrowse({title:role,beginner})}>Explore listings</button>
  </article>;
}
export default function CareerDiscovery({onBrowse}: {onBrowse:(filters:DiscoveryFilters)=>void}) {
  const [interests,setInterests]=useState<string[]>([]);
  const [beginner,setBeginner]=useState(false);
  const [skill,setSkill]=useState("");
  const [company,setCompany]=useState("");
  const [info,setInfo]=useState<CompanyInfo|null>(null);
  const [loading,setLoading]=useState(false);
  const [error,setError]=useState("");
  const [selectedCompany,setSelectedCompany]=useState("");
  useEffect(()=>{
    if(!selectedCompany) return;
    const controller=new AbortController();
    setLoading(true);setError("");setInfo(null);
    api.get<CompanyInfo>("/api/discovery/company",{params:{name:selectedCompany},signal:controller.signal})
      .then(r=>{if(!controller.signal.aborted)setInfo(r.data);})
      .catch(()=>{if(!controller.signal.aborted)setError("No company data available. Select a company from suggestions.");})
      .finally(()=>{if(!controller.signal.aborted)setLoading(false);});
    return ()=>controller.abort();
  },[selectedCompany]);
  return <main className="career-tools">
    <div className="tool-heading"><h1>Discover your career</h1><p className="discovery-note">Start with your interests or a skill instead of an exact job title.</p></div>
    <section className="tool-card">
      <h2>What do you enjoy doing?</h2>
      <div className="discovery-chips">{paths.map(path=><button key={path.interest} aria-pressed={interests.includes(path.interest)}
        onClick={()=>setInterests(old=>old.includes(path.interest)?old.filter(x=>x!==path.interest):[...old,path.interest])}>{path.interest}</button>)}</div>
      <label className="discovery-actions"><input type="checkbox" checked={beginner} onChange={e=>setBeginner(e.target.checked)}/> Show fresher and internship signals only</label>
      {interests.length===0?<p>Choose an interest to see possible career paths.</p>:<div className="compare-grid">
        {paths.filter(path=>interests.includes(path.interest)).flatMap(path=>path.roles.map(([role,description])=><RoleCard key={role} role={role} description={description} beginner={beginner} onBrowse={onBrowse}/>))}
      </div>}
      <p>Career paths are illustrative guidance. Counts use title matches in the current imported listings, not a complete labour-market census.</p>
    </section>
    <section className="tool-card"><h2>Search by what you already know</h2>
      <SmartAutocomplete kind="skill" label="Your skill" value={skill} onChange={setSkill} placeholder="e.g. SQL"/>
      <button disabled={!skill.trim()} onClick={()=>onBrowse({skill,beginner})}>Find jobs using this skill</button>
    </section>
    <section className="tool-card"><h2>Company intelligence</h2>
      <SmartAutocomplete kind="company" label="Company" value={company} onChange={v=>{setCompany(v);setInfo(null);setSelectedCompany("");setLoading(false);setError("");}}
        onSelect={item=>setSelectedCompany(item.value)} placeholder="Choose a company from current listings"/>
      {loading&&<p role="status">Loading company data…</p>}{error&&<p role="alert">{error}</p>}
      {info&&<><h3>{info.name}</h3><div className="tool-metrics"><div><small>Imported active listings</small><strong>{info.total}</strong></div><div><small>Marked remote</small><strong>{info.remote}</strong></div></div>
        <div className="compare-grid">{([["Job roles",info.roles],["Locations",info.locations],["Detected skills",info.skills]] as const).map(([label,items])=><article key={label}><h3>{label}</h3>{items.length?items.map(x=><p key={x.name}>{x.name} · {x.count}</p>):<p>Not available</p>}</article>)}</div>
        <p>{info.note}</p><button onClick={()=>onBrowse({company:info.name})}>Browse company jobs</button></>}
    </section>
  </main>;
}
