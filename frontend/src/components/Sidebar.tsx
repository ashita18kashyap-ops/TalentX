"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  Users,
  User,
  FileText,
  BarChart3,
  Settings,
  ShieldCheck,
  Activity,
  Link as LinkIcon,
  LogOut,
  Search,
  Plus,
} from "lucide-react";

const navItems = [
  { name: "Dashboard", href: "/dashboard", icon: LayoutDashboard },
  { name: "Talent Directory", href: "/directory", icon: Users },
  { name: "AI Skill Extraction", href: "/skill-extraction", icon: FileText },
  { name: "Project Intake", href: "/projects/intake", icon: LinkIcon },
  { name: "Talent Matching", href: "/matching", icon: Activity },
  { name: "Skill Gap Analysis", href: "/gaps", icon: BarChart3 },
  { name: "Self-Service", href: "/self-service", icon: User },
  { name: "Admin", href: "/admin", icon: Settings },
];

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="fixed h-full w-64 bg-navy-900 text-white flex flex-col z-50">
      <div className="flex items-center gap-2 px-6 py-5 bg-navy-800">
        <div className="h-8 w-8 rounded-lg bg-primary flex items-center justify-center">
          <span className="text-sm font-bold">T</span>
        </div>
        <span className="font-bold text-xl tracking-tight">Talent<span className="text-primary">X</span></span>
      </div>

      <nav className="flex-1 px-4 space-y-1 overflow-y-auto">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = pathname === item.href;
          return (
            <Link
              key={item.name}
              href={item.href}
              className={`sidebar-item ${isActive ? "sidebar-item-active" : ""}`}
            >
              <Icon className="w-5 h-5" />
              {item.name}
            </Link>
          );
        })}
      </nav>

      <div className="p-4 border-t border-white/10">
        <Link
          href="/auth/login"
          className="sidebar-item text-danger hover:bg-danger/10"
        >
          <LogOut className="w-5 h-5" />
          Sign out
        </Link>
      </div>
    </aside>
  );
}