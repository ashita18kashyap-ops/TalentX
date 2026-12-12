/**
 * Shared TypeScript types for TalentX frontend.
 */

export interface Employee {
  id: string;
  user_id: string;
  employee_code: string;
  full_name: string;
  job_title: string;
  department: string;
  hire_date: string;
  manager_id?: string | null;
  location?: string | null;
  is_available: boolean;
  availability_notes?: string | null;
  created_at: string;
  skills?: EmployeeSkillWithEvidence[];
  certificates?: Certificate[];
  availability?: EmployeeAvailability[];
}

export interface EmployeeSkill {
  id: string;
  employee_id: string;
  skill_id: string;
  skill_name?: string;
  category?: string;
  proficiency: number; // 1-5
  source: string;
  confidence: number;
  is_verified: boolean;
  verified_by?: string | null;
  evidence?: SkillEvidence[];
}

export interface EmployeeSkillWithEvidence extends EmployeeSkill {
  skill_name: string;
  category?: string;
  evidence: SkillEvidence[];
}

export interface SkillEvidence {
  id: string;
  employee_skill_id: string;
  evidence_type: string;
  description: string;
  source_document?: string | null;
  project_id?: string | null;
  date?: string | null;
  url?: string | null;
}

export interface Skill {
  id: string;
  name: string;
  category?: string | null;
  description?: string | null;
}

export interface Certificate {
  id: string;
  employee_id: string;
  name: string;
  issuing_org?: string | null;
  issue_date?: string | null;
  expiry_date?: string | null;
  file_url?: string | null;
  skill_ids?: string | null;
}

export interface Project {
  id: string;
  title: string;
  description: string;
  raw_nl_description?: string | null;
  project_lead_id?: string | null;
  status: string;
  start_date?: string | null;
  end_date?: string | null;
  duration_weeks?: number | null;
  created_at: string;
  requirements?: ProjectRequirementWithSkill[];
}

export interface ProjectRequirement {
  id: string;
  project_id: string;
  skill_id: string;
  required_proficiency: number;
  min_people: number;
  is_critical: boolean;
  skill_name?: string;
}

export interface ProjectRequirementWithSkill extends ProjectRequirement {
  skill_name: string;
}

export interface CandidateMatch {
  id: string;
  project_id: string;
  employee_id: string;
  employee_name: string;
  employee_job_title: string;
  employee_department: string;
  match_score: number;
  skill_compat: number;
  evidence_strength: number;
  availability_score: number;
  project_exp_score: number;
  matching_skills: string[];
  missing_skills: string[];
  evidence_summary?: string | null;
  is_hidden_talent: boolean;
}

export interface EmployeeAvailability {
  id: string;
  employee_id: string;
  project_id?: string | null;
  available_from?: string | null;
  available_to?: string | null;
  status: string;
}

export interface ProjectAssignment {
  id: string;
  project_id: string;
  employee_id: string;
  assigned_by?: string | null;
  status: string;
  approved_by?: string | null;
  approved_at?: string | null;
  assignment_reason?: string | null;
}

export interface SkillGap {
  id: string;
  project_id: string;
  required_skill: string;
  available_count: number;
  gap_count: number;
  recommendation: "train" | "move" | "hire";
  justification?: string | null;
  estimated_cost?: number | null;
  estimated_duration?: string | null;
  is_illustrative: boolean;
}

export interface ProfileCorrectionRequest {
  id: string;
  employee_id: string;
  field_name: string;
  current_value?: string | null;
  proposed_value?: string | null;
  reason?: string | null;
  status: string;
  reviewed_by?: string | null;
  reviewed_at?: string | null;
}

export interface DashboardMetrics {
  total_employees: number;
  total_skills: number;
  verified_skills: number;
  active_projects: number;
  hidden_talent_discovered: number;
  internal_fill_rate: number;
  open_skill_gaps: number;
  estimated_hiring_savings: number;
}

export interface SkillDistributionItem {
  skill: string;
  count: number;
}

export interface DepartmentAnalyticsItem {
  department: string;
  employee_count: number;
  avg_proficiency: number;
}

export interface AISkillExtraction {
  skills: ExtractedSkill[];
  projects: ExtractedProject[];
  certificates: ExtractedCertificate[];
  is_demo: boolean;
}

export interface ExtractedSkill {
  name: string;
  proficiency?: number;
  source: string;
  confidence: number;
  evidence?: string | null;
}

export interface ExtractedProject {
  name: string;
  description?: string | null;
  skills: string[];
  duration?: string | null;
}

export interface ExtractedCertificate {
  name: string;
  issuing_org?: string | null;
  issue_date?: string | null;
}

export interface ProjectRequirementsExtraction {
  required_skills: string[];
  required_proficiency: Record<string, number>;
  num_people: number;
  duration_weeks?: number | null;
  availability_requirements?: string | null;
  is_demo: boolean;
}