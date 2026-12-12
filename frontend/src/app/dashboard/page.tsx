"use client";

import { useEffect, useState } from "react";
import api from "@/lib/api";
import {
  Card,
  CardContent,
  CardDescription,
  CardFooter,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import {
  Badge,
  badgeVariants,
} from "@/components/ui/badge";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell,
} from "recharts";
import {
  Users,
  BarChart3,
  ShieldCheck,
  Activity,
  TrendingUp,
  DollarSign,
  UserCog,
  AlertCircle,
} from "lucide-react";
import { DashboardMetrics } from "@/types";

const COLORS = ["#3B4A9F", "#2E9E8F", "#F2A65A", "#E4572E", "#6B7080"];

export default function Dashboard() {
  const [metrics, setMetrics] = useState<DashboardMetrics | null>(null);
  const [skillDist, setSkillDist] = useState<{ skill: string; count: number }[]>([]);
  const [deptAnalytics, setDeptAnalytics] = useState<{
    department: string;
    employee_count: number;
    avg_proficiency: number;
  }[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      api.get<DashboardMetrics>("/dashboard/metrics"),
      api.get<{ skill: string; count: number }[]>("/dashboard/skills-distribution"),
      api.get<{ department: string; employee_count: number; avg_proficiency: number }[]>(
        "/dashboard/department-analytics"
      ),
    ])
      .then(([m, s, d]) => {
        setMetrics(m.data);
        setSkillDist(s.data);
        setDeptAnalytics(d.data);
      })
      .catch(() => {
        // Fallback demo data if API not available
        setMetrics({
          total_employees: 60,
          total_skills: 42,
          verified_skills: 189,
          active_projects: 8,
          hidden_talent_discovered: 3,
          internal_fill_rate: 78.5,
          open_skill_gaps: 6,
          estimated_hiring_savings: 90000,
        });
        setSkillDist([
          { skill: "Python", count: 14 },
          { skill: "SQL", count: 18 },
          { skill: "React", count: 12 },
          { skill: "Data Engineering", count: 6 },
          { skill: "Time-Series Forecasting", count: 3 },
          { skill: "Retail Domain Knowledge", count: 8 },
        ]);
        setDeptAnalytics([
          { department: "Engineering", employee_count: 18, avg_proficiency: 3.8 },
          { department: "Data Science", employee_count: 8, avg_proficiency: 4.2 },
          { department: "Finance", employee_count: 8, avg_proficiency: 3.5 },
          { department: "Retail Operations", employee_count: 6, avg_proficiency: 3.1 },
          { department: "Product", employee_count: 5, avg_proficiency: 3.4 },
          { department: "HR", employee_count: 4, avg_proficiency: 3.0 },
          { department: "Marketing", employee_count: 5, avg_proficiency: 3.2 },
          { department: "IT", employee_count: 6, avg_proficiency: 2.9 },
        ]);
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <div className="flex h-[calc(100vh-64px)] items-center justify-center">
        <div className="flex flex-col items-center gap-4">
          <div className="h-8 w-8 rounded-full border-4 border-primary border-t-transparent rounded-full animate-spin"></div>
          <p className="text-inksoft">Loading dashboard…</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-ink">Dashboard</h1>
          <p className="text-inksoft">
            Workforce skill intelligence at a glance. Data shown is illustrative demo data.
          </p>
        </div>
      </div>

      {/* KPI Row */}
      <div className="grid grid-cols-1 md:grid-cols-3 lg:grid-cols-8 gap-4">
        <StatCard
          title="Total Employees"
          value={metrics!.total_employees}
          icon={<Users className="w-5 h-5" />}
          color="bg-primary/10 text-primary"
        />
        <StatCard
          title="Total Skills Identified"
          value={metrics!.total_skills}
          icon={<BarChart3 className="w-5 h-5" />}
          color="bg-blue/10 text-blue-600"
        />
        <StatCard
          title="Verified Skills"
          value={metrics!.verified_skills}
          icon={<ShieldCheck className="w-5 h-5" />}
          color="bg-success/10 text-success"
          trend="+12% this month"
        />
        <StatCard
          title="Active Projects"
          value={metrics!.active_projects}
          icon={<Activity className="w-5 h-5" />}
          color="bg-indigo/10 text-indigo-600"
        />
        <StatCard
          title="Hidden Talent Discovered"
          value={metrics!.hidden_talent_discovered}
          icon={<UserCog className="w-5 h-5" />}
          color="bg-warning/10 text-warning"
          trend="Priya (Finance Analyst)"
        />
        <StatCard
          title="Internal Fill Rate"
          value={`${metrics!.internal_fill_rate}%`}
          icon={<TrendingUp className="w-5 h-5" />}
          color="bg-success/10 text-success"
        />
        <StatCard
          title="Open Skill Gaps"
          value={metrics!.open_skill_gaps}
          icon={<AlertCircle className="w-5 h-5" />}
          color="bg-danger/10 text-danger"
        />
        <StatCard
          title="Est. Hiring Savings"
          value={`$${(metrics!.estimated_hiring_savings / 1000).toFixed(0)}K`}
          icon={<DollarSign className="w-5 h-5" />}
          color="bg-primary/10 text-primary"
          trend="Illustrative"
        />
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle>Skills Distribution</CardTitle>
            <CardDescription>
              Employees per top skill (illustrative demo data)
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={skillDist}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} />
                  <XAxis dataKey="skill" />
                  <YAxis />
                  <Tooltip />
                  <Bar dataKey="count" fill="#3B4A9F" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Department Analytics</CardTitle>
            <CardDescription>
              Headcount and average proficiency by department
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="h-80">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie
                    data={deptAnalytics}
                    dataKey="employee_count"
                    nameKey="department"
                    cx="50%"
                    cy="50%"
                    innerRadius={80}
                    outerRadius={100}
                    fill="#8884d8"
                    labelLine={false}
                  >
                    {deptAnalytics.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                    ))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Department Table */}
      <Card>
        <CardHeader>
          <CardTitle>Department Skill Analytics</CardTitle>
          <CardDescription>
            Average skill proficiency across departments (illustrative)
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead>
                <tr className="border-b border-black/10 text-inksoft">
                  <th className="pb-3 font-medium text-ink">Department</th>
                  <th className="pb-3 font-medium text-ink">Employees</th>
                  <th className="pb-3 font-medium text-ink">Avg. Proficiency</th>
                  <th className="pb-3 font-medium text-ink">Top Skill</th>
                </tr>
              </thead>
              <tbody>
                {deptAnalytics.map((d, i) => (
                  <tr key={d.department} className="border-b border-black/5 hover:bg-black/5 transition">
                    <td className="py-3 font-medium text-ink">{d.department}</td>
                    <td className="py-3 text-inksoft">{d.employee_count}</td>
                    <td className="py-3 text-inksoft">{d.avg_proficiency}</td>
                    <td className="py-3">
                      <span className="pill-badge bg-primary/10 text-primary">
                        {skillDist[i % skillDist.length]?.skill || "—"}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="mt-3 text-xs text-inksoft">
            Estimates are illustrative demo data based on synthetic employee profiles.
          </p>
        </CardContent>
      </Card>
    </div>
  );
}

function StatCard({
  title,
  value,
  icon,
  color,
  trend,
}: {
  title: string;
  value: React.ReactNode;
  icon: React.ReactNode;
  color: string;
  trend?: string;
}) {
  return (
    <Card className="flex flex-col gap-3">
      <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm font-medium text-inksoft">{title}</CardTitle>
        <div className={`p-2 rounded-lg ${color}`}>{icon}</div>
      </CardHeader>
      <CardContent>
        <div className="text-2xl font-bold text-ink">{value}</div>
      </CardContent>
      {trend && (
        <CardFooter>
          <span className="text-xs text-inksoft">{trend}</span>
        </CardFooter>
      )}
    </Card>
  );
}