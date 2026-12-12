"use client";

import { useState, useEffect } from "react";
import api from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import {
  BarChart3, AlertTriangle, Users, Clock, DollarSign, RefreshCw,
} from "lucide-react";
import { useRouter } from "next/navigation";

const PROJECTS = [
  { id: "proj-1", title: "Demand Forecasting Dashboard — Nimbus Retail" },
];

export default function GapAnalysisPage() {
  const [projects, setProjects] = useState<any[]>(PROJECTS);
  const [projectId, setProjectId] = useState<string>("proj-1");
  const [recommendations, setRecommendations] = useState<any>({ train: [], move: [], hire: [] });
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api.get<any[]>("/projects/").then((r) => {
      if (r.data && r.data.length > 0) {
        setProjects(r.data.map((p: any) => ({ id: p.id, title: p.title })));
        setProjectId(r.data[0].id);
      }
    }).catch(() => { /* keep demo project list */ });
  }, []);

  const reanalyze = async () => {
    setLoading(true);
    try {
      const res = await api.post(`/gaps/analyze?project_id=${projectId}`);
      setRecommendations(res.data);
    } catch (err: any) {
      alert(err.response?.data?.detail || "Gap analysis failed. Ensure the backend is running and the selected project has requirements.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    // Demo data for Nimbus Retail Demand Forecasting Dashboard
    setRecommendations({
      train: [
        {
          required_skill: "Time-Series Forecasting",
          available_count: 1,
          gap_count: 1,
          recommendation: "train",
          justification: "1 employee has partial forecasting skill; upskilling to Advanced recommended.",
          estimated_cost: 2500,
          estimated_duration: "4-6 weeks",
          is_illustrative: true,
        },
      ],
      move: [
        {
          required_skill: "Data Engineering",
          available_count: 3,
          gap_count: 0,
          recommendation: "move",
          justification: "3 internal employees available with Advanced proficiency.",
          estimated_cost: 0,
          estimated_duration: "0 weeks",
          is_illustrative: true,
        },
        {
          required_skill: "Frontend Development",
          available_count: 2,
          gap_count: 0,
          recommendation: "move",
          justification: "2 internal frontend developers available.",
          estimated_cost: 0,
          estimated_duration: "0 weeks",
          is_illustrative: true,
        },
        {
          required_skill: "Retail Domain Knowledge",
          available_count: 2,
          gap_count: 0,
          recommendation: "move",
          justification: "2 employees with retail domain experience.",
          estimated_cost: 0,
          estimated_duration: "0 weeks",
          is_illustrative: true,
        },
      ],
      hire: [
        {
          required_skill: "Time-Series Forecasting",
          available_count: 0,
          gap_count: 1,
          recommendation: "hire",
          justification: "No internal employee with Advanced Time-Series Forecasting (except via training path).",
          estimated_cost: 15000,
          estimated_duration: "6-8 weeks",
          is_illustrative: true,
        },
      ],
    });
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-ink">Skill Gap Analysis</h1>
          <p className="text-inksoft">
            Compare project requirements against available internal skills. Recommendations: Train, Move, or Hire.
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
          <button className="btn-primary" onClick={reanalyze} disabled={loading}>
            <RefreshCw className={`w-4 h-4 mr-2 ${loading ? "animate-spin" : ""}`} />
            {loading ? "Analyzing…" : "Re-analyze"}
          </button>
        </div>
      </div>

      {/* Summary cards */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <CardContent className="p-5">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-inksoft uppercase tracking-wider">TRAIN</p>
                <p className="text-2xl font-bold text-warning">{recommendations.train.length}</p>
              </div>
              <BarChart3 className="w-8 h-8 text-warning" />
            </div>
            <p className="text-xs text-inksoft mt-2">Upskill existing employees</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-5">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-inksoft uppercase tracking-wider">MOVE</p>
                <p className="text-2xl font-bold text-success">{recommendations.move.length}</p>
              </div>
              <Users className="w-8 h-8 text-success" />
            </div>
            <p className="text-xs text-inksoft mt-2">Internal transfers</p>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-5">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-xs text-inksoft uppercase tracking-wider">HIRE</p>
                <p className="text-2xl font-bold text-danger">{recommendations.hire.length}</p>
              </div>
              <DollarSign className="w-8 h-8 text-danger" />
            </div>
            <p className="text-xs text-inksoft mt-2">External recruitment</p>
          </CardContent>
        </Card>
      </div>

      {/* TRAIN recommendations */}
      <GapSection
        title="TRAIN — Upskill Internal Talent"
        icon={<AlertTriangle className="w-4 h-4" />}
        colorClass="border-warning/20 bg-warning/5"
        items={recommendations.train}
        badgeVariant="warning"
      />

      {/* MOVE recommendations */}
      <GapSection
        title="MOVE — Internal Transfers"
        icon={<Users className="w-4 h-4" />}
        colorClass="border-success/20 bg-success/5"
        items={recommendations.move}
        badgeVariant="success"
      />

      {/* HIRE recommendations */}
      <GapSection
        title="HIRE — External Recruitment"
        icon={<DollarSign className="w-4 h-4" />}
        colorClass="border-danger/20 bg-danger/5"
        items={recommendations.hire}
        badgeVariant="danger"
      />

      <p className="text-xs text-inksoft">
        Cost and duration estimates are illustrative (demo data). Actual values depend on real market rates and internal training resources.
      </p>
    </div>
  );
}

function GapSection({
  title,
  icon,
  colorClass,
  items,
  badgeVariant,
}: {
  title: string;
  icon: React.ReactNode;
  colorClass: string;
  items: any[];
  badgeVariant: "warning" | "success" | "danger";
}) {
  return (
    <Card className={colorClass}>
      <CardHeader className="pb-3">
        <div className="flex items-center gap-2">
          {icon}
          <CardTitle className="text-lg">{title}</CardTitle>
        </div>
      </CardHeader>
      <CardContent>
        <div className="space-y-3">
          {items.length === 0 ? (
            <p className="text-xs text-inksoft text-center py-4">No recommendations.</p>
          ) : (
            items.map((item, i) => (
              <div key={i} className="p-3 rounded-lg border border-black/5 bg-white">
                <div className="flex items-center justify-between mb-2">
                  <p className="font-medium text-ink">{item.required_skill}</p>
                  <Badge variant={badgeVariant} className="text-xs">
                    {item.recommendation.toUpperCase()}
                  </Badge>
                </div>
                <p className="text-xs text-inksoft mb-2">{item.justification}</p>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs text-inksoft">
                  <div>
                    <span className="block">Available</span>
                    <span className="font-medium text-ink">{item.available_count}</span>
                  </div>
                  <div>
                    <span className="block">Gap</span>
                    <span className="font-medium text-ink">{item.gap_count}</span>
                  </div>
                  <div>
                    <span className="block">Cost</span>
                    <span className="font-medium text-ink">${item.estimated_cost || 0}</span>
                  </div>
                  <div>
                    <span className="block">Duration</span>
                    <span className="font-medium text-ink">{item.estimated_duration}</span>
                  </div>
                </div>
                {item.is_illustrative && (
                  <p className="text-xs text-inksoft mt-1">Illustrative estimate</p>
                )}
              </div>
            ))
          )}
        </div>
      </CardContent>
    </Card>
  );
}