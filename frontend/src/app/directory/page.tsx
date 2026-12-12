"use client";

import { useState, useEffect } from "react";
import api from "@/lib/api";
import { Card, CardContent, CardFooter, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Search, Filter, User, ChevronRight } from "lucide-react";
import Link from "next/link";

const DEPARTMENTS = [
  "Engineering", "Data Science", "Finance", "Retail Operations",
  "Product", "HR", "Marketing", "IT",
];

const PROFICIENCY_LEVELS = [1, 2, 3, 4, 5];

export default function DirectoryPage() {
  const [employees, setEmployees] = useState<any[]>([]);
  const [filtered, setFiltered] = useState<any[]>([]);
  const [filters, setFilters] = useState({
    search: "",
    department: "",
    job_title: "",
    skill: "",
    proficiency: "",
    is_available: "",
  });
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get<any[]>("/employees/").then((r) => {
      setEmployees(r.data || []);
      setFiltered(r.data || []);
      setLoading(false);
    }).catch(() => {
      // Demo fallback
      const demo = Array.from({ length: 60 }, (_, i) => ({
        id: `emp-${i + 1}`,
        employee_code: `EMP-${String(i + 1).padStart(3, "0")}`,
        full_name: `Demo Employee ${i + 1}`,
        job_title: i === 10 ? "Finance Analyst" : "Software Engineer",
        department: i % 2 === 0 ? "Engineering" : "Finance",
        is_available: true,
        skills: [],
      }));
      setEmployees(demo);
      setFiltered(demo);
      setLoading(false);
    });
  }, []);

  const handleFilter = () => {
    const result = employees.filter((e) => {
      if (filters.search && !e.full_name.toLowerCase().includes(filters.search.toLowerCase())) return false;
      if (filters.department && e.department !== filters.department) return false;
      if (filters.job_title && !e.job_title.toLowerCase().includes(filters.job_title.toLowerCase())) return false;
      if (filters.skill) {
        const hasSkill = e.skills?.some((s: any) => s.skill_name?.toLowerCase().includes(filters.skill!.toLowerCase()));
        if (!hasSkill) return false;
      }
      if (filters.proficiency && e.skills?.some((s: any) => s.proficiency >= parseInt(filters.proficiency))) {
        // keep
      } else if (filters.proficiency) {
        return false;
      }
      if (filters.is_available !== "" && e.is_available !== (filters.is_available === "true")) return false;
      return true;
    });
    setFiltered(result);
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-ink">Talent Directory</h1>
          <p className="text-inksoft">
            Search and filter your workforce. {filtered.length} employees found.
          </p>
        </div>
        <button className="btn-outline hidden md:flex items-center gap-2">
          <Filter className="w-4 h-4" />
          Filters
        </button>
      </div>

      {/* Filter bar */}
      <Card className="p-4">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-6 gap-4">
          <div className="relative">
            <Search className="absolute left-3 top-3 w-4 h-4 text-inksoft" />
            <input
              placeholder="Search by name, title, code…"
              value={filters.search}
              onChange={(e) => setFilters({ ...filters, search: e.target.value })}
              className="w-full pl-10 pr-4 py-2.5 rounded-lg border border-black/10 bg-white focus:ring-2 focus:ring-primary outline-none text-sm"
            />
          </div>
          <select
            value={filters.department}
            onChange={(e) => setFilters({ ...filters, department: e.target.value })}
            className="w-full py-2.5 rounded-lg border border-black/10 bg-white focus:ring-2 focus:ring-primary outline-none text-sm"
          >
            <option value="">Department</option>
            {DEPARTMENTS.map((d) => (
              <option key={d} value={d}>{d}</option>
            ))}
          </select>
          <select
            value={filters.job_title}
            onChange={(e) => setFilters({ ...filters, job_title: e.target.value })}
            className="w-full py-2.5 rounded-lg border border-black/10 bg-white focus:ring-2 focus:ring-primary outline-none text-sm"
          >
            <option value="">Job Title</option>
            <option value="Finance Analyst">Finance Analyst</option>
            <option value="Frontend Developer">Frontend Developer</option>
            <option value="Data Engineer">Data Engineer</option>
            <option value="Backend Developer">Backend Developer</option>
          </select>
          <input
            placeholder="Skill (e.g. Python, React)"
            value={filters.skill}
            onChange={(e) => setFilters({ ...filters, skill: e.target.value })}
            className="w-full py-2.5 rounded-lg border border-black/10 bg-white focus:ring-2 focus:ring-primary outline-none text-sm"
          />
          <select
            value={filters.proficiency}
            onChange={(e) => setFilters({ ...filters, proficiency: e.target.value })}
            className="w-full py-2.5 rounded-lg border border-black/10 bg-white focus:ring-2 focus:ring-primary outline-none text-sm"
          >
            <option value="">Min Proficiency</option>
            {PROFICIENCY_LEVELS.map((p) => (
              <option key={p} value={String(p)}>{p}</option>
            ))}
          </select>
          <select
            value={filters.is_available}
            onChange={(e) => setFilters({ ...filters, is_available: e.target.value })}
            className="w-full py-2.5 rounded-lg border border-black/10 bg-white focus:ring-2 focus:ring-primary outline-none text-sm"
          >
            <option value="">Availability</option>
            <option value="true">Available</option>
            <option value="false">Not Available</option>
          </select>
        </div>
        <div className="mt-4 flex gap-2">
          <button onClick={handleFilter} className="btn-primary">
            Apply Filters
          </button>
          <button
            onClick={() => {
              setFilters({ search: "", department: "", job_title: "", skill: "", proficiency: "", is_available: "" });
              setFiltered(employees);
            }}
            className="btn-outline"
          >
            Clear
          </button>
        </div>
      </Card>

      {/* Employee grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {loading ? (
          <div className="col-span-3 flex h-64 items-center justify-center">
            <p className="text-inksoft">Loading employees…</p>
          </div>
        ) : filtered.length === 0 ? (
          <div className="col-span-3 flex flex-col items-center justify-center py-12 text-center">
            <User className="w-12 h-12 text-black/10 mb-3" />
            <h3 className="text-lg font-medium text-ink">No employees found</h3>
            <p className="text-inksoft">Try adjusting your filters.</p>
          </div>
        ) : (
          filtered.map((emp) => (
            <Card key={emp.id} className="cursor-pointer hover:shadow-card transition" onClick={() => {
              // navigate to profile
            }}>
              <CardHeader className="pb-3">
                <div className="flex items-center gap-3">
                  <div className="h-10 w-10 rounded-full bg-primary/10 flex items-center justify-center text-primary font-bold">
                    {emp.full_name.charAt(0)}
                  </div>
                  <div>
                    <p className="font-semibold text-ink">{emp.full_name}</p>
                    <p className="text-xs text-inksoft">{emp.employee_code}</p>
                  </div>
                </div>
                <p className="text-sm text-inksoft">{emp.job_title}</p>
                <p className="text-xs text-inksoft">{emp.department}</p>
              </CardHeader>
              <CardContent>
                <div className="flex flex-wrap gap-1 mb-3">
                  {(emp.skills || []).slice(0, 5).map((s: any) => (
                    <Badge key={s.skill_id} variant="secondary" className="mr-1">
                      {s.skill_name || s.name}
                    </Badge>
                  ))}
                  {(emp.skills || []).length > 5 && (
                    <span className="text-xs text-inksoft">+{(emp.skills.length - 5)} more</span>
                  )}
                </div>
                <div className="flex items-center gap-2 text-sm">
                  <div className={`w-2 h-2 rounded-full ${emp.is_available ? "bg-success" : "bg-danger"}`}></div>
                  <span className={`text-xs font-medium ${emp.is_available ? "text-success" : "text-danger"}`}>
                    {emp.is_available ? "Available" : "Not Available"}
                  </span>
                </div>
              </CardContent>
              <CardFooter>
                <Link href={`/employees/${emp.id}`} className="w-full flex items-center justify-between text-primary font-medium hover:text-primary-700">
                  View profile
                  <ChevronRight className="w-3 h-3" />
                </Link>
              </CardFooter>
            </Card>
          ))
        )}
      </div>

      {filtered.length > 0 && (
        <p className="text-xs text-inksoft">
          Showing {filtered.length} of {employees.length} employees. Data is illustrative demo data.
        </p>
      )}
    </div>
  );
}