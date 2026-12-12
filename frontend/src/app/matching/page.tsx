"use client";

import { useState, useEffect } from "react";
import api from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Users, Search, RefreshCw, Link as LinkIcon, ShieldAlert } from "lucide-react";

const PROJECTS = [
  { id: "proj-1", title: "Demand Forecasting Dashboard — Nimbus Retail" },
  { id: "proj-2", title: "Customer Churn Prediction" },
  { id: "proj-3", title: "E-commerce Platform Migration" },
];

export default function MatchingPage() {
  const [projects, setProjects] = useState<any[]>(PROJECTS);
  const [projectId, setProjectId] = useState<string>("proj-1");
  const [matches, setMatches] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api.get<any[]>("/projects/").then((r) => {
      if (r.data && r.data.length > 0) {
        setProjects(r.data.map((p: any) => ({ id: p.id, title: p.title })));
        setProjectId(r.data[0].id);
      }
    }).catch(() => { /* keep demo project list */ });
  }, []);

  useEffect(() => {
    // Demo fallback data — showcases Priya as hidden talent
    setMatches([
      {
        id: "m1",
        employee_name: "Rahul Sharma",
        employee_job_title: "Senior Data Engineer",
        employee_department: "Engineering",
        match_score: 92,
        skill_compat: 95,
        evidence_strength: 90,
        availability_score: 100,
        project_exp_score: 80,
        matching_skills: ["Python", "SQL", "Data Engineering", "Amazon Web Services"],
        missing_skills: ["Time-Series Forecasting", "Retail Domain Knowledge"],
        evidence_summary: "Python: Built ETL pipelines; SQL: Designed database schemas",
        is_hidden_talent: false,
      },
      {
        id: "m2",
        employee_name: "Priya Sharma",
        employee_job_title: "Finance Analyst",
        employee_department: "Finance",
        match_score: 88,
        skill_compat: 70,
        evidence_strength: 100,
        availability_score: 100,
        project_exp_score: 95,
        matching_skills: ["Time-Series Forecasting", "Retail Domain Knowledge", "Statistics", "Microsoft Excel"],
        missing_skills: ["Python", "Frontend Development"],
        evidence_summary: "Time-Series Forecasting: Built demand forecasting model for retail project (Nimbus Retail, 2023)",
        is_hidden_talent: true,
      },
      {
        id: "m3",
        employee_name: "Sneha Patel",
        employee_job_title: "Frontend Developer",
        employee_department: "Engineering",
        match_score: 75,
        skill_compat: 60,
        evidence_strength: 85,
        availability_score: 80,
        project_exp_score: 70,
        matching_skills: ["React", "Frontend Development", "TypeScript"],
        missing_skills: ["Data Engineering", "Time-Series Forecasting"],
        evidence_summary: "React: Built 5 production frontend applications",
        is_hidden_talent: false,
      },
    ]);
  }, []);

  const runMatching = async () => {
    setLoading(true);
    try {
      const res = await api.post("/matching/run", { project_id: projectId });
      setMatches(res.data);
    } catch (err: any) {
      // Use demo data
    } finally {
      setLoading(false);
    }
  };

  const requestAssignment = async (emp: any) => {
    if (!emp.employee_id) {
      alert("Demo data: no backend employee record to assign. Start the backend and re-run matching for live assignments.");
      return;
    }
    try {
      const res = await api.post("/assignments/", {
        project_id: projectId,
        employee_id: emp.employee_id,
        assignment_reason: `Match ${emp.match_score}% for ${emp.employee_name}${emp.is_hidden_talent ? " (hidden talent)" : ""}`,
      });
      alert(`Assignment requested for ${emp.employee_name}. Status: ${res.data.status} — pending HR approval.`);
    } catch (err: any) {
      alert(err.response?.data?.detail || "Assignment request failed. Ensure the backend is running and you have Project Lead/HR role.");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-ink">Talent Matching</h1>
          <p className="text-inksoft">
            Rank internal candidates against project requirements. Explainable scoring: 40% skill + 25% evidence + 20% availability + 15% experience.
          </p>
        </div>
        <div className="flex gap-2">
          <select
            value={projectId}
            onChange={(e) => setProjectId(e.target.value)}
            className="w-64 py-2.5 rounded-lg border border-black/10 bg-white focus:ring-2 focus:ring-primary outline-none text-sm"
          >
            {projects.map((p) => (
              <option key={p.id} value={p.id}>
                {p.title}
              </option>
            ))}
          </select>
          <button
            onClick={runMatching}
            disabled={loading}
            className="btn-primary flex-1"
          >
            {loading ? (
              <>
                <RefreshCw className="w-4 h-4 animate-spin mr-2" />
                Matching…
              </>
            ) : (
              <>
                <Search className="w-4 h-4 mr-2" />
                Find Candidates
              </>
            )}
          </button>
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead>
            <tr className="border-b border-black/10 text-inksoft">
              <th className="pb-3 font-medium text-ink w-32">Candidate</th>
              <th className="pb-3 font-medium text-ink w-20">Match</th>
              <th className="pb-3 font-medium text-ink w-24">Title / Dept</th>
              <th className="pb-3 font-medium text-ink">Matching Skills</th>
              <th className="pb-3 font-medium text-ink">Missing Skills</th>
              <th className="pb-3 font-medium text-ink w-16">Availability</th>
              <th className="pb-3 font-medium text-ink w-16">Action</th>
            </tr>
          </thead>
          <tbody>
            {matches.map((m) => (
              <tr key={m.id} className="border-b border-black/5 hover:bg-black/5 transition">
                <td className="py-3">
                  <div className="flex items-center gap-3">
                    <div className="h-8 w-8 rounded-full bg-primary/10 flex items-center justify-center text-primary font-bold">
                      {m.employee_name.charAt(0)}
                    </div>
                    <div>
                      <p className="font-medium text-ink">{m.employee_name}</p>
                      <p className="text-xs text-inksoft">{m.employee_department}</p>
                    </div>
                    {m.is_hidden_talent && (
                      <Badge variant="warning" className="ml-2">
                        <ShieldAlert className="w-3 h-3 mr-1" />
                        Hidden Talent
                      </Badge>
                    )}
                  </div>
                </td>
                <td className="py-3">
                  <div className="w-full bg-black/5 rounded-full h-2">
                    <div className={`bg-primary h-2 rounded-full`} style={{ width: `${m.match_score}%` }}></div>
                  </div>
                  <p className="text-sm font-bold text-ink mt-1">{m.match_score}%</p>
                </td>
                <td className="py-3 text-inksoft">
                  {m.employee_job_title}
                </td>
                <td className="py-3">
                  <div className="flex flex-wrap gap-1">
                    {m.matching_skills.map((s: string) => (
                      <Badge key={s} variant="secondary" className="mr-1 mb-1">
                        {s}
                      </Badge>
                    ))}
                  </div>
                </td>
                <td className="py-3">
                  <div className="flex flex-wrap gap-1">
                    {m.missing_skills.map((s: string) => (
                      <Badge key={s} variant="outline" className="mr-1 mb-1 text-xs">
                        {s}
                      </Badge>
                    ))}
                  </div>
                </td>
                <td className="py-3">
                  <Badge variant="success" className="text-xs">
                    Available
                  </Badge>
                </td>
                <td className="py-3">
                  <button
                    onClick={() => requestAssignment(m)}
                    className="text-primary text-sm font-medium hover:underline flex items-center gap-1"
                  >
                    Request Assignment <LinkIcon className="w-3 h-3" />
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="mt-4 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center gap-2 text-xs text-inksoft">
          <ShieldAlert className="w-3 h-3 text-warning" />
          <span>
            Hidden talent indicator flags employees whose verified skills match requirements but whose job title does not.
          </span>
        </div>
        <p className="text-xs text-inksoft">
          Recommendations require human approval — no automatic assignments.
        </p>
      </div>
    </div>
  );
}