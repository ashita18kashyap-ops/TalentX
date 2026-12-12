"use client";

import { useState, useEffect } from "react";
import api from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import {
  User, Plus, Upload, FileText, Clock, AlertTriangle, CheckCircle,
} from "lucide-react";
import { getUser } from "@/lib/auth";

export default function SelfServicePage() {
  const user = getUser();
  const [showAddSkill, setShowAddSkill] = useState(false);
  const [newSkill, setNewSkill] = useState("");
  const [newProficiency, setNewProficiency] = useState("3");
  const [correctionField, setCorrectionField] = useState("");
  const [correctionValue, setCorrectionValue] = useState("");
  const [correctionReason, setCorrectionReason] = useState("");
  const [myEmployeeId, setMyEmployeeId] = useState<string>("");

  useEffect(() => {
    if (!user) return;
    api.get<any[]>("/employees/").then((r) => {
      const mine = (r.data || []).find((e: any) => e.user_id === user.id);
      if (mine) setMyEmployeeId(mine.id);
    }).catch(() => { /* demo profile remains when backend is offline */ });
  }, [user]);

  const profile = {
    full_name: user?.full_name || "Demo Employee",
    job_title: "Software Engineer",
    department: "Engineering",
    employee_code: "EMP-001",
    skills: [
      { name: "JavaScript", proficiency: 5, verified: true },
      { name: "React", proficiency: 4, verified: true },
      { name: "Node.js", proficiency: 3, verified: false },
      { name: "TypeScript", proficiency: 3, verified: false },
    ],
    certificates: [
      { name: "AWS Certified Solutions Architect", org: "Amazon Web Services", date: "2023-03-15" },
    ],
    projects: [
      { name: "E-commerce Platform", role: "Frontend Developer", year: "2023" },
      { name: "Customer Dashboard", role: "Fullstack Developer", year: "2024" },
    ],
    availability: "Available",
  };

  const resolveSkillId = async (name: string): Promise<string> => {
    const list = await api.get<any[]>("/skills/");
    const found = (list.data || []).find(
      (s: any) => s.name.toLowerCase() === name.trim().toLowerCase()
    );
    if (found) return found.id;
    const created = await api.post("/skills/", { name: name.trim(), category: "General" });
    return created.data.id;
  };

  const handleAddSkill = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newSkill.trim()) return;
    if (!myEmployeeId) {
      alert("No backend employee profile linked to your account yet (demo profile shown). Start the backend, seed data, and log in as a seeded employee.");
      return;
    }
    try {
      const skillId = await resolveSkillId(newSkill);
      await api.post(`/skills/employees/${myEmployeeId}`, {
        skill_id: skillId,
        proficiency: parseInt(newProficiency),
        source: "self",
        confidence: 0.5,
        is_verified: false,  // self-reported: needs evidence + HR review
      });
      alert(`Skill "${newSkill}" added as UNVERIFIED. Add evidence (certificate/project) so HR can verify it.`);
      setShowAddSkill(false);
      setNewSkill("");
    } catch (err: any) {
      alert(err.response?.data?.detail || "Adding skill failed. Ensure the backend is running.");
    }
  };

  const requestCorrection = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!correctionField || !correctionValue) return;
    if (!myEmployeeId) {
      alert("No backend employee profile linked to your account yet (demo profile shown). Start the backend, seed data, and log in as a seeded employee.");
      return;
    }
    try {
      await api.post("/corrections/", {
        employee_id: myEmployeeId,
        field_name: correctionField.trim(),
        current_value: "",
        proposed_value: correctionValue.trim(),
        reason: correctionReason.trim() || undefined,
      });
      alert(`Correction requested: ${correctionField} → ${correctionValue}. Pending HR review.`);
      setCorrectionField("");
      setCorrectionValue("");
      setCorrectionReason("");
    } catch (err: any) {
      alert(err.response?.data?.detail || "Correction request failed. Ensure the backend is running.");
    }
  };

  const expressInterest = async () => {
    if (!myEmployeeId) {
      alert("No backend employee profile linked to your account yet (demo profile shown).");
      return;
    }
    try {
      await api.post("/availability/", { employee_id: myEmployeeId, status: "available" });
      alert("Interest expressed — your availability is now visible to project leads for matching.");
    } catch (err: any) {
      alert(err.response?.data?.detail || "Could not express interest. Ensure the backend is running.");
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-ink">My Profile</h1>
          <p className="text-inksoft">
            View and manage your skill profile, certificates, and project interests.
          </p>
        </div>
        <div className="flex gap-2">
          <button
            onClick={() => setShowAddSkill(true)}
            className="btn-outline flex items-center gap-2"
          >
            <Plus className="w-4 h-4" />
            Add Skill
          </button>
        </div>
      </div>

      {/* Profile info */}
      <Card className="lg:col-span-3">
        <CardContent className="flex flex-col md:flex-row md:items-start gap-6">
          <div className="flex items-center gap-4">
            <div className="h-16 w-16 rounded-full bg-primary/10 flex items-center justify-center text-primary font-bold text-xl">
              {profile.full_name.charAt(0)}
            </div>
            <div>
              <h2 className="text-2xl font-bold text-ink">{profile.full_name}</h2>
              <p className="text-lg text-primary font-medium">{profile.job_title}</p>
              <p className="text-inksoft">{profile.department} • {profile.employee_code}</p>
            </div>
          </div>

          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-6">
            <InfoChip label="Availability" value={profile.availability} icon={<Clock className="w-4 h-4" />} />
            <InfoChip label="Skills" value={profile.skills.length} icon={<User className="w-4 h-4" />} />
            <InfoChip label="Certificates" value={profile.certificates.length} icon={<FileText className="w-4 h-4" />} />
            <InfoChip label="Projects" value={profile.projects.length} icon={<AlertTriangle className="w-4 h-4" />} />
          </div>
        </CardContent>
      </Card>

      {/* Skills */}
      <Card className="lg:col-span-3">
        <CardHeader>
          <CardTitle>My Skills</CardTitle>
          <CardDescription>
            Add skills and request verification. Unverified skills need supporting evidence.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {profile.skills.map((s, i) => (
              <div key={i} className="flex items-center justify-between p-3 rounded-lg border border-black/5 bg-white">
                <div className="flex items-center gap-2">
                  <Badge variant={s.verified ? "success" : "outline"} className="mr-2">
                    {s.verified ? "Verified" : "Pending"}
                  </Badge>
                  <span className="text-sm text-ink">{s.name}</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-xs text-inksoft">Level {s.proficiency}/5</span>
                  <div className="w-24 bg-black/5 rounded-full h-2">
                    <div className={`bg-primary h-2 rounded-full`} style={{ width: `${s.proficiency * 20}%` }}></div>
                  </div>
                </div>
              </div>
            ))}
          </div>

          {showAddSkill && (
            <div className="mt-6 p-4 rounded-lg border border-black/5 bg-white space-y-3">
              <h4 className="text-xs font-semibold text-inksoft uppercase tracking-wider">Add New Skill</h4>
              <form onSubmit={handleAddSkill} className="space-y-2">
                <input
                  value={newSkill}
                  onChange={(e) => setNewSkill(e.target.value)}
                  placeholder="Skill name (e.g. Python)"
                  className="w-full py-2 rounded-lg border border-black/10 bg-white focus:ring-2 focus:ring-primary outline-none text-sm"
                />
                <select
                  value={newProficiency}
                  onChange={(e) => setNewProficiency(e.target.value)}
                  className="w-full py-2 rounded-lg border border-black/10 bg-white focus:ring-2 focus:ring-primary outline-none text-sm"
                >
                  {[1, 2, 3, 4, 5].map((p) => (
                    <option key={p} value={String(p)}>Level {p}</option>
                  ))}
                </select>
                <button type="submit" className="btn-primary w-full text-sm">
                  Add Skill (Unverified)
                </button>
                <button
                  type="button"
                  onClick={() => setShowAddSkill(false)}
                  className="text-xs text-inksoft hover:underline"
                >
                  Cancel
                </button>
              </form>
            </div>
          )}
        </CardContent>
      </Card>

      {/* Certificates */}
      <Card className="lg:col-span-3">
        <CardHeader>
          <CardTitle>Certificates</CardTitle>
          <CardDescription>
            Upload certificates to support your skill claims.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {profile.certificates.map((cert, i) => (
              <div key={i} className="flex items-center justify-between p-3 rounded-lg border border-black/5 bg-white">
                <div>
                  <p className="font-medium text-ink">{cert.name}</p>
                  <p className="text-xs text-inksoft">{cert.org} • {cert.date}</p>
                </div>
                <button className="text-primary text-sm hover:underline">View</button>
              </div>
            ))}
            <button
              onClick={() => alert("Certificate upload opens file picker (demo).")}
              className="w-full flex items-center justify-center gap-2 text-sm text-primary hover:bg-primary/5 px-4 py-3 rounded-lg border border-primary/20"
            >
              <Upload className="w-4 h-4" />
              Upload Certificate
            </button>
          </div>
        </CardContent>
      </Card>

      {/* Project evidence */}
      <Card className="lg:col-span-3">
        <CardHeader>
          <CardTitle>Project Experience</CardTitle>
          <CardDescription>
            Submit project evidence to support skill claims.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {profile.projects.map((p, i) => (
              <div key={i} className="p-3 rounded-lg border border-black/5 bg-white">
                <p className="font-medium text-ink">{p.name}</p>
                <p className="text-xs text-inksoft">{p.role} • {p.year}</p>
                <button
                  onClick={() => alert("Submit evidence for this project (demo).")}
                  className="mt-2 text-xs text-primary hover:underline"
                >
                  Add evidence →
                </button>
              </div>
            ))}
            <button
              onClick={() => alert("Submit project evidence opens form (demo).")}
              className="w-full flex items-center justify-center gap-2 text-sm text-primary hover:bg-primary/5 px-4 py-3 rounded-lg border border-primary/20"
            >
              <FileText className="w-4 h-4" />
              Submit Project Evidence
            </button>
          </div>
        </CardContent>
      </Card>

      {/* Profile corrections */}
      <Card className="lg:col-span-3">
        <CardHeader>
          <CardTitle>Request Profile Correction</CardTitle>
          <CardDescription>
            Flag inaccurate information for HR review.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={requestCorrection} className="space-y-3">
            <div>
              <label className="text-xs font-medium text-inksoft block mb-1">Field to correct</label>
              <input
                value={correctionField}
                onChange={(e) => setCorrectionField(e.target.value)}
                placeholder="e.g. Job title, department, skills"
                className="w-full py-2 rounded-lg border border-black/10 bg-white focus:ring-2 focus:ring-primary outline-none text-sm"
              />
            </div>
            <div>
              <label className="text-xs font-medium text-inksoft block mb-1">Proposed value</label>
              <input
                value={correctionValue}
                onChange={(e) => setCorrectionValue(e.target.value)}
                placeholder="e.g. Senior Software Engineer"
                className="w-full py-2 rounded-lg border border-black/10 bg-white focus:ring-2 focus:ring-primary outline-none text-sm"
              />
            </div>
            <div>
              <label className="text-xs font-medium text-inksoft block mb-1">Reason</label>
              <textarea
                value={correctionReason}
                onChange={(e) => setCorrectionReason(e.target.value)}
                placeholder="Why is this change needed?"
                className="w-full py-2 rounded-lg border border-black/10 bg-white focus:ring-2 focus:ring-primary outline-none text-sm"
                rows={2}
              />
            </div>
            <button type="submit" className="btn-primary w-full text-sm">
              Submit Correction Request
            </button>
          </form>
          <p className="mt-3 text-xs text-inksoft">
            HR will review your request. You'll be notified when it's approved or rejected.
          </p>
        </CardContent>
      </Card>

      {/* Open projects */}
      <Card className="lg:col-span-3">
        <CardHeader>
          <CardTitle>Open Internal Projects</CardTitle>
          <CardDescription>
            Express interest in available projects.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            <div className="p-3 rounded-lg border border-black/5 bg-white flex items-center justify-between">
              <div>
                <p className="font-medium text-ink">Demand Forecasting Dashboard</p>
                <p className="text-xs text-inksoft">Nimbus Retail • 8 weeks</p>
              </div>
              <button
                onClick={expressInterest}
                className="text-primary text-sm hover:underline flex items-center gap-1"
              >
                Express Interest <Clock className="w-3 h-3" />
              </button>
            </div>
          </div>
          <p className="text-xs text-inksoft text-center">
            No other open projects at this time (demo data).
          </p>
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