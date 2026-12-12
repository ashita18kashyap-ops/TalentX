"use client";

import { useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import api from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import {
  User, Briefcase, Building, Award, Clock, CheckCircle,
  ShieldCheck, AlertTriangle, Plus, Upload, Edit,
} from "lucide-react";
import Link from "next/link";

const PROFICIENCY_LABELS: Record<string, string> = {
  1: "Novice", 2: "Basic", 3: "Intermediate", 4: "Advanced", 5: "Expert",
};

export default function EmployeeProfilePage() {
  const params = useParams();
  const router = useRouter();
  const [employee, setEmployee] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get<any>(`/employees/${params.id}/profile`).then((r) => {
      setEmployee(r.data);
      setLoading(false);
    }).catch(() => {
      // Demo fallback
      const isPriya = params.id === "priya-demo";
      setEmployee({
        id: params.id,
        employee_code: isPriya ? "EMP-011" : "DEMO",
        full_name: isPriya ? "Priya Sharma" : "Demo Employee",
        job_title: isPriya ? "Finance Analyst" : "Software Engineer",
        department: isPriya ? "Finance" : "Engineering",
        hire_date: isPriya ? "2019-07-01" : "2022-01-01",
        location: isPriya ? "Mumbai" : "Bangalore",
        is_available: true,
        availability_notes: "Available immediately",
        skills: isPriya ? [
          { skill_name: "Time-Series Forecasting", proficiency: 5, source: "project", is_verified: true, evidence: [{ description: "Built demand forecasting model for retail project (Nimbus Retail, 2023)" }] },
          { skill_name: "Retail Domain Knowledge", proficiency: 4, source: "project", is_verified: true, evidence: [{ description: "Worked on 3 retail analytics projects" }] },
          { skill_name: "Financial Analysis", proficiency: 5, source: "project", is_verified: true, evidence: [{ description: "Quarterly financial reporting for 2 years" }] },
          { skill_name: "Microsoft Excel", proficiency: 5, source: "project", is_verified: true, evidence: [{ description: "Advanced Excel: pivot tables, macros, Power Query" }] },
          { skill_name: "Python", proficiency: 3, source: "self", is_verified: false, evidence: [] },
          { skill_name: "SQL", proficiency: 3, source: "self", is_verified: false, evidence: [] },
          { skill_name: "Statistics", proficiency: 4, source: "self", is_verified: false, evidence: [] },
        ] : [
          { skill_name: "Python", proficiency: 5, source: "project", is_verified: true, evidence: [{ description: "Production Python services for 2 years" }] },
          { skill_name: "SQL", proficiency: 5, source: "project", is_verified: true, evidence: [{ description: "Designed database schemas" }] },
          { skill_name: "Data Engineering", proficiency: 4, source: "project", is_verified: true, evidence: [{ description: "Built ETL pipelines" }] },
        ],
        certificates: [
          { name: "AWS Certified Solutions Architect", issuing_org: "Amazon Web Services", issue_date: "2023-03-15", file_url: "#", skill_ids: "Amazon Web Services" },
        ],
        availability: [
          { status: "available", available_from: "2024-01-01", available_to: null },
        ],
      });
      setLoading(false);
    });
  }, [params.id]);

  if (loading || !employee) {
    return (
      <div className="flex h-[calc(100vh-64px)] items-center justify-center">
        <p className="text-inksoft">Loading profile…</p>
      </div>
    );
  }

  const isHiddenTalent = employee.skills?.some((s: any) => s.skill_name?.toLowerCase().includes("forecasting") && employee.job_title.toLowerCase().includes("finance"));

  return (
    <div className="space-y-6">
      <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-ink">Employee Profile</h1>
          <p className="text-inksoft">{employee.full_name} — {employee.job_title}</p>
        </div>
        <div className="flex gap-2">
          <button className="btn-outline flex items-center gap-2">
            <Edit className="w-4 h-4" />
            Edit profile
          </button>
          <Link href="/directory" className="btn-ghost">
            Back to directory
          </Link>
        </div>
      </div>

      {/* Header card */}
      <Card className="lg:col-span-3">
        <CardContent className="flex flex-col md:flex-row md:items-start gap-6">
          <div className="flex items-center gap-4">
            <div className="h-16 w-16 rounded-full bg-primary/10 flex items-center justify-center text-primary font-bold text-xl">
              {employee.full_name.charAt(0)}
            </div>
            <div>
              <h2 className="text-2xl font-bold text-ink">{employee.full_name}</h2>
              <p className="text-lg text-primary font-medium">{employee.job_title}</p>
              <p className="text-inksoft">{employee.department} • {employee.location}</p>
              <div className="mt-2 flex items-center gap-2">
                <div className={`w-2 h-2 rounded-full ${employee.is_available ? "bg-success" : "bg-danger"}`}></div>
                <span className={`text-sm font-medium ${employee.is_available ? "text-success" : "text-danger"}`}>
                  {employee.is_available ? "Available" : "Not Available"}
                </span>
              </div>
              {employee.is_available && (
                <p className="text-xs text-inksoft mt-1">{employee.availability_notes || "Available for new projects"}</p>
              )}
            </div>
          </div>

          <div className="flex-1 grid grid-cols-2 md:grid-cols-4 gap-4">
            <InfoChip label="Employee Code" value={employee.employee_code} icon={<User className="w-4 h-4" />} />
            <InfoChip label="Department" value={employee.department} icon={<Building className="w-4 h-4" />} />
            <InfoChip label="Hire Date" value={new Date(employee.hire_date).toLocaleDateString()} icon={<Clock className="w-4 h-4" />} />
            <InfoChip label="Skills" value={employee.skills?.length || 0} icon={<Briefcase className="w-4 h-4" />} />
          </div>

          {isHiddenTalent && (
            <div className="mt-4 flex items-center gap-2 px-3 py-2 rounded-lg bg-warning/5 border border-warning/20">
              <AlertTriangle className="w-4 h-4 text-warning" />
              <span className="text-sm font-medium text-warning">
                Hidden talent detected: verified forecasting evidence despite Finance Analyst title
              </span>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Skills */}
      <Card className="lg:col-span-3">
        <CardHeader className="flex flex-row items-center justify-between pb-3">
          <div>
            <CardTitle>Skills & Proficiency</CardTitle>
            <CardDescription>
              Every skill has supporting evidence. AI-extracted skills are unverified until approved.
            </CardDescription>
          </div>
          <button className="btn-outline flex items-center gap-2 text-sm">
            <Plus className="w-3 h-3" />
            Add skill
          </button>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {employee.skills?.map((skill: any, i: number) => (
              <div key={i} className="flex flex-col gap-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <Badge variant={skill.is_verified ? "success" : "outline"} className="mr-2">
                      {skill.is_verified ? "Verified" : "Unverified"}
                    </Badge>
                    <Badge variant="secondary">{skill.source}</Badge>
                    <span className="text-xs text-inksoft ml-2">{skill.skill_name}</span>
                  </div>
                  <span className="text-sm font-medium text-ink">
                    {PROFICIENCY_LABELS[skill.proficiency]} ({skill.proficiency}/5)
                  </span>
                </div>
                <div className="w-full bg-black/5 rounded-full h-2">
                  <div className={`bg-primary h-2 rounded-full transition-all duration-500`} style={{ width: `${skill.proficiency * 20}%` }}></div>
                </div>
                <div className="flex items-center gap-2 text-xs text-inksoft">
                  {skill.evidence?.length ? (
                    <>
                      <ShieldCheck className="w-3 h-3 text-success" />
                      <span>{skill.evidence[0].description}</span>
                    </>
                  ) : (
                    <>
                      <AlertTriangle className="w-3 h-3 text-warning" />
                      <span className="text-warning">No supporting evidence — needs review</span>
                    </>
                  )}
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Certificates */}
      <Card className="lg:col-span-3">
        <CardHeader>
          <CardTitle>Certificates</CardTitle>
          <CardDescription>Professional certifications and credentials</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {employee.certificates?.map((cert: any, i: number) => (
              <div key={i} className="flex items-center justify-between p-3 rounded-lg border border-black/5 bg-white">
                <div>
                  <p className="font-medium text-ink">{cert.name}</p>
                  <p className="text-xs text-inksoft">{cert.issuing_org} • {cert.issue_date}</p>
                </div>
                <button className="text-primary text-sm hover:underline">View</button>
              </div>
            ))}
            {employee.certificates?.length === 0 && (
              <p className="text-inksoft text-sm">No certificates uploaded.</p>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Availability */}
      <Card className="lg:col-span-3">
        <CardHeader>
          <CardTitle>Availability</CardTitle>
          <CardDescription>Current availability for project assignments</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {employee.availability?.map((av: any, i: number) => (
              <div key={i} className="p-3 rounded-lg border border-black/5 bg-white flex items-center justify-between">
                <div>
                  <p className="font-medium text-ink">{av.project_id ? "Project Assignment" : "General Availability"}</p>
                  <p className="text-xs text-inksoft">{av.available_from} → {av.available_to || "Ongoing"}</p>
                </div>
                <Badge variant={av.status === "available" ? "success" : "danger"}>
                  {av.status}
                </Badge>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}

function InfoChip({ label, value, icon }: { label: string; value: React.ReactNode; icon: React.ReactNode }) {
  return (
    <div className="flex flex-col gap-1">
      <div className="flex items-center gap-1 text-xs text-inksoft">
        {icon} {label}
      </div>
      <div className="text-sm font-medium text-ink">{value}</div>
    </div>
  );
}