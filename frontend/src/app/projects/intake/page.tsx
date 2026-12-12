"use client";

import { useState } from "react";
import api from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Loader2, FileText, Edit2, Plus, Trash2, Clock, Users } from "lucide-react";
import { useRouter } from "next/navigation";

export default function ProjectIntakePage() {
  const [description, setDescription] = useState(
    "We need to build a demand forecasting dashboard for Nimbus Retail. We need a data engineer, a time-series forecasting expert, a frontend developer, and someone with retail domain knowledge."
  );
  const [extracted, setExtracted] = useState<any>(null);
  const [editingRequirements, setEditingRequirements] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [step, setStep] = useState<"intake" | "review" | "confirm">("intake");
  const router = useRouter();

  const extractRequirements = async () => {
    setLoading(true);
    try {
      const res = await api.post("/ai/extract-project-requirements", {
        description,
      });
      setExtracted(res.data);
      // Convert to editable requirements
      setEditingRequirements(
        res.data.required_skills.map((skill: string, i: number) => ({
          id: i,
          skill,
          required_proficiency: res.data.required_proficiency[skill] || 3,
          min_people: 1,
          is_critical: true,
        }))
      );
      setStep("review");
    } catch (err: any) {
      alert(err.response?.data?.detail || "Extraction failed");
    } finally {
      setLoading(false);
    }
  };

  const addRequirement = () => {
    setEditingRequirements([
      ...editingRequirements,
      { id: Date.now(), skill: "", required_proficiency: 3, min_people: 1, is_critical: false },
    ]);
  };

  const removeRequirement = (id: number) => {
    setEditingRequirements(editingRequirements.filter((r) => r.id !== id));
  };

  const confirmProject = async () => {
    setLoading(true);
    try {
      // Create project
      const projRes = await api.post("/projects/", {
        title: "New Project",
        description,
        raw_nl_description: description,
      });
      const projectId = projRes.data.id;

      // Add requirements
      const reqPayload = editingRequirements.map((r) => ({
        skill_id: r.skill,
        required_proficiency: r.required_proficiency,
        min_people: r.min_people,
        is_critical: r.is_critical,
      }));
      await api.post(`/projects/${projectId}/requirements`, reqPayload);

      setStep("confirm");
    } catch (err: any) {
      alert(err.response?.data?.detail || "Project creation failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-ink">Project Intake</h1>
          <p className="text-inksoft">
            Describe your project in natural language. AI extracts requirements — you edit before confirming.
          </p>
        </div>
      </div>

      {step === "intake" ? (
        <Card className="lg:col-span-3">
          <CardHeader>
            <CardTitle>Describe Your Project</CardTitle>
            <CardDescription>
              Enter the project description in plain English.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="w-full h-64 p-4 rounded-lg border border-black/10 bg-white focus:ring-2 focus:ring-primary outline-none text-sm resize-none font-mono"
              placeholder="e.g. We need to build a demand forecasting dashboard for Nimbus Retail. We need a data engineer, a time-series forecasting expert, a frontend developer, and someone with retail domain knowledge."
            />
            <p className="text-xs text-inksoft mt-2">
              {extracted?.is_demo ? "Demo mode: rule-based extraction" : ""}
            </p>
            <div className="mt-4 flex gap-2">
              <button
                onClick={extractRequirements}
                disabled={loading}
                className="btn-primary flex-1"
              >
                {loading ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin mr-2" />
                    Extracting…
                  </>
                ) : (
                  <>
                    <FileText className="w-4 h-4 mr-2" />
                    Extract Requirements with AI
                  </>
                )}
              </button>
            </div>
          </CardContent>
        </Card>
      ) : step === "review" ? (
        <Card className="lg:col-span-3">
          <CardHeader className="flex flex-row items-center justify-between pb-3">
            <div>
              <CardTitle>Review & Edit Requirements</CardTitle>
              <CardDescription>
                AI-extracted skills. Edit proficiency, headcount, or add/remove skills.
              </CardDescription>
            </div>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              {editingRequirements.map((req, i) => (
                <div key={req.id} className="flex items-center gap-3 p-3 rounded-lg border border-black/5 bg-white">
                  <div className="flex-1">
                    <input
                      value={req.skill}
                      onChange={(e) => {
                        const copy = [...editingRequirements];
                        copy[i].skill = e.target.value;
                        setEditingRequirements(copy);
                      }}
                      className="font-medium text-ink border-b border-black/10 focus:border-primary outline-none bg-transparent"
                      placeholder="Skill name"
                    />
                  </div>
                  <select
                    value={req.required_proficiency}
                    onChange={(e) => {
                      const copy = [...editingRequirements];
                      copy[i].required_proficiency = parseInt(e.target.value);
                      setEditingRequirements(copy);
                    }}
                    className="w-16 py-1.5 rounded-lg border border-black/10 bg-white text-sm"
                  >
                    {[1, 2, 3, 4, 5].map((p) => (
                      <option key={p} value={p}>
                        Level {p}
                      </option>
                    ))}
                  </select>
                  <input
                    type="number"
                    value={req.min_people}
                    onChange={(e) => {
                      const copy = [...editingRequirements];
                      copy[i].min_people = parseInt(e.target.value) || 1;
                      setEditingRequirements(copy);
                    }}
                    className="w-16 py-1.5 rounded-lg border border-black/10 bg-white text-sm"
                  />
                  <button onClick={() => removeRequirement(req.id)} className="text-danger hover:bg-danger/5 p-1.5">
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>
              ))}
              <button onClick={addRequirement} className="flex items-center gap-2 text-sm text-primary hover:bg-primary/5 px-3 py-2 rounded-lg">
                <Plus className="w-3 h-3" />
                Add requirement
              </button>
            </div>

            {extracted && (
              <div className="mt-6 p-4 rounded-lg border border-black/5 bg-black/5">
                <h4 className="text-xs font-semibold text-inksoft uppercase tracking-wider mb-2">Extracted Details</h4>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-sm">
                  <div>
                    <span className="text-inksoft block">People needed</span>
                    <span className="font-medium text-ink">{extracted.num_people}</span>
                  </div>
                  <div>
                    <span className="text-inksoft block">Duration (weeks)</span>
                    <span className="font-medium text-ink">{extracted.duration_weeks || "—"}</span>
                  </div>
                  <div>
                    <span className="text-inksoft block">Availability</span>
                    <span className="font-medium text-ink">{extracted.availability_requirements || "—"}</span>
                  </div>
                  <div>
                    <span className="text-inksoft block">Mode</span>
                    <span className="font-medium text-ink">{extracted.is_demo ? "Demo" : "LLM"}</span>
                  </div>
                </div>
              </div>
            )}

            <div className="mt-6 flex gap-3">
              <button
                onClick={confirmProject}
                disabled={loading}
                className="btn-primary flex-1"
              >
                {loading ? "Creating…" : "Confirm Project"}
              </button>
              <button
                onClick={() => setStep("intake")}
                className="btn-outline flex-1"
              >
                Start Over
              </button>
            </div>
          </CardContent>
        </Card>
      ) : (
        <div className="lg:col-span-3">
          <Card>
            <CardContent className="flex flex-col items-center justify-center py-16 text-center">
              <Users className="w-16 h-16 text-success mb-4" />
              <h2 className="text-2xl font-bold text-ink">Project Created</h2>
              <p className="text-inksoft mb-6">
                Your project has been created with AI-extracted requirements.
              </p>
              <button
                onClick={() => router.push("/matching")}
                className="btn-primary"
              >
                Go to Talent Matching
              </button>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}