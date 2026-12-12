"use client";

import { useState, useEffect } from "react";
import api from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import {
  FileText, Upload, Check, X, Loader2, AlertTriangle, Info,
} from "lucide-react";
import { useRouter } from "next/navigation";

export default function SkillExtractionPage() {
  const [file, setFile] = useState<File | null>(null);
  const [extracted, setExtracted] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [step, setStep] = useState<"upload" | "review">("upload");
  const [employees, setEmployees] = useState<any[]>([]);
  const [selectedEmployeeId, setSelectedEmployeeId] = useState<string>("");
  const router = useRouter();

  useEffect(() => {
    api.get<any[]>("/employees/").then((r) => {
      setEmployees(r.data || []);
      if (r.data && r.data.length > 0) setSelectedEmployeeId(r.data[0].id);
    }).catch(() => { /* employee picker stays empty when backend is offline */ });
  }, []);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const f = e.target.files?.[0];
    if (f) setFile(f);
  };

  const handleUpload = async () => {
    if (!file) return;
    setLoading(true);
    const formData = new FormData();
    formData.append("file", file);
    try {
      const res = await api.post("/documents/upload", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      const extractRes = await api.post("/ai/extract-skills", {
        text: res.data.extracted_text || "",
        document_name: file.name,
      });
      setExtracted({
        ...extractRes.data,
        sourceText: res.data.extracted_text || "",
        documentName: file.name,
      });
      setStep("review");
    } catch (err: any) {
      alert(err.response?.data?.detail || "Upload failed");
    } finally {
      setLoading(false);
    }
  };

  const approveSkill = (skill: any) => {
    setExtracted({
      ...extracted,
      skills: extracted.skills.map((s: any) =>
        s.name === skill.name ? { ...s, is_verified: true } : s
      ),
    });
  };

  const rejectSkill = (skill: any) => {
    setExtracted({
      ...extracted,
      skills: extracted.skills.filter((s: any) => s.name !== skill.name),
    });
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

  const saveAll = async () => {
    const verified = extracted.skills.filter((s: any) => s.is_verified);
    if (verified.length === 0) {
      alert("Verify at least one skill before saving (nothing is auto-verified).");
      return;
    }
    if (!selectedEmployeeId) {
      alert("Select an employee first. If the list is empty, start the backend and refresh.");
      return;
    }
    setLoading(true);
    try {
      let saved = 0;
      for (const skill of verified) {
        const skillId = await resolveSkillId(skill.name);
        const esRes = await api.post(`/skills/employees/${selectedEmployeeId}`, {
          skill_id: skillId,
          proficiency: skill.proficiency || 3,
          source: "ai",
          confidence: skill.confidence ?? 0.75,
          is_verified: true,
        });
        await api.post(`/skills/employees/${selectedEmployeeId}/skills/${esRes.data.id}/evidence`, {
          evidence_type: "upload",
          description: skill.evidence || `Extracted from ${extracted.documentName}`,
          source_document: extracted.documentName,
        });
        saved += 1;
      }
      alert(`${saved} verified skill(s) saved with evidence to the employee profile.`);
      router.push(`/employees/${selectedEmployeeId}`);
    } catch (err: any) {
      alert(err.response?.data?.detail || "Saving skills failed. Ensure the backend is running (creating new skills requires HR/Admin role).");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-ink">AI Skill Extraction</h1>
          <p className="text-inksoft">
            Upload CVs and work summaries. AI extracts skills — you review before verification.
          </p>
        </div>
      </div>

      {step === "upload" ? (
        <Card className="lg:col-span-3">
          <CardHeader>
            <CardTitle>Upload Document</CardTitle>
            <CardDescription>
              Supports PDF, DOCX, and TXT files (max 10 MB).
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="flex flex-col items-center gap-4 p-8 border-2 border-dashed border-black/10 rounded-xl2 bg-white hover:border-primary/50 transition cursor-pointer" onClick={() => {
              // trigger input
            }}>
              <input
                type="file"
                accept=".pdf,.docx,.txt"
                onChange={handleFileChange}
                className="hidden"
              />
              <Upload className="w-8 h-8 text-primary" />
              <p className="text-sm font-medium text-ink">
                {file ? file.name : "Click to upload a CV or work summary"}
              </p>
              <p className="text-xs text-inksoft">PDF • DOCX • TXT • Max 10 MB</p>
            </div>

            {file && (
              <div className="w-full">
                <button
                  onClick={handleUpload}
                  disabled={loading}
                  className="btn-primary w-full"
                >
                  {loading ? (
                    <>
                      <Loader2 className="w-4 h-4 animate-spin mr-2" />
                      Extracting skills…
                    </>
                  ) : (
                    <>
                      <FileText className="w-4 h-4 mr-2" />
                      Extract Skills with AI
                    </>
                  )}
                </button>
                <p className="text-xs text-inksoft mt-2">
                  {extracted?.is_demo ? "Demo mode: rule-based extraction (no LLM key configured)" : ""}
                </p>
              </div>
            )}
          </CardContent>
        </Card>
      ) : (
        <Card className="lg:col-span-3">
          <CardHeader>
            <CardTitle>Review Extracted Skills</CardTitle>
            <CardDescription>
              Review each skill before verification. None are auto-verified.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="mb-4">
              <h3 className="text-sm font-semibold text-inksoft uppercase tracking-wider">Document</h3>
              <p className="text-sm text-inksoft truncate max-w-md">{extracted!.documentName}</p>
              <p className="text-xs text-inksoft mt-1">{extracted!.sourceText.slice(0, 200)}...</p>
            </div>

            <div className="space-y-3">
              {extracted.skills.map((skill: any, i: number) => (
                <div key={i} className="flex items-center justify-between p-3 rounded-lg border border-black/5 bg-white">
                  <div className="flex items-center gap-3">
                    <div className="w-8 h-8 rounded-full bg-primary/10 flex items-center justify-center text-primary font-bold text-sm">
                      {i + 1}
                    </div>
                    <div>
                      <p className="font-medium text-ink">{skill.name}</p>
                      <p className="text-xs text-inksoft">
                        Proficiency: {skill.proficiency || "—"} / 5 • Confidence: {Math.round(skill.confidence * 100)}%
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <button
                      onClick={() => approveSkill(skill)}
                      className="text-xs px-3 py-1.5 rounded-lg bg-success/10 text-success font-medium hover:bg-success/20"
                    >
                      <Check className="w-3 h-3 mr-1" />
                      Verify
                    </button>
                    <button
                      onClick={() => rejectSkill(skill)}
                      className="text-xs px-3 py-1.5 rounded-lg bg-danger/10 text-danger font-medium hover:bg-danger/20"
                    >
                      <X className="w-3 h-3 mr-1" />
                      Reject
                    </button>
                  </div>
                </div>
              ))}

              {extracted.skills.length === 0 && (
                <div className="text-center py-8">
                  <Info className="w-6 h-6 text-inksoft mb-2" />
                  <p className="text-sm text-inksoft">No skills detected in this document.</p>
                </div>
              )}
            </div>

            <div className="mt-4">
              <label className="text-xs font-medium text-inksoft block mb-1">Save verified skills to employee</label>
              <select
                value={selectedEmployeeId}
                onChange={(e) => setSelectedEmployeeId(e.target.value)}
                className="w-full py-2.5 rounded-lg border border-black/10 bg-white focus:ring-2 focus:ring-primary outline-none text-sm"
              >
                <option value="">Select employee…</option>
                {employees.map((e: any) => (
                  <option key={e.id} value={e.id}>{e.full_name} — {e.job_title}</option>
                ))}
              </select>
            </div>

            <div className="mt-6 flex gap-3">
              <button
                onClick={saveAll}
                disabled={loading || !extracted.skills.some((s: any) => s.is_verified)}
                className="btn-primary flex-1"
              >
                {loading ? "Saving…" : "Save Verified Skills"}
              </button>
              <button
                onClick={() => setStep("upload")}
                className="btn-outline flex-1"
              >
                Upload Another
              </button>
            </div>

            <p className="mt-4 text-xs text-inksoft">
              AI-generated suggestions are clearly labeled and require human approval before becoming verified skills.
            </p>
          </CardContent>
        </Card>
      )}
    </div>
  );
}