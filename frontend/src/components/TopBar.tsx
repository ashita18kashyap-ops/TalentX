"use client";

import { useState } from "react";
import { useRouter, usePathname } from "next/navigation";
import { Bell, Search, User as UserIcon, Menu } from "lucide-react";
import { logout, getUser } from "@/lib/auth";

export default function TopBar() {
  const [userMenuOpen, setUserMenuOpen] = useState(false);
  const router = useRouter();
  const pathname = usePathname();
  const user = getUser();

  return (
    <header className="sticky top-0 z-40 border-b border-black/5 bg-white/80 backdrop-blur flex items-center justify-between px-6 py-3">
      <div className="flex items-center gap-4">
        <button className="rounded-lg p-2 text-inksoft hover:bg-black/5">
          <Menu className="w-5 h-5" />
        </button>
        <div className="hidden md:flex items-center gap-1">
          <Search className="w-4 h-4 text-inksoft" />
          <input
            type="text"
            placeholder="Search employees, projects, skills…"
            className="border-none bg-transparent text-sm focus:ring-0 w-64"
          />
        </div>
      </div>

      <div className="flex items-center gap-3">
        <button className="relative rounded-full p-2 text-inksoft hover:bg-black/5">
          <Bell className="w-5 h-5" />
          <span className="absolute top-1 right-1 h-2 w-2 rounded-full bg-danger"></span>
        </button>

        <div
          onClick={() => setUserMenuOpen(!userMenuOpen)}
          className="cursor-pointer flex items-center gap-3 rounded-full border border-black/10 bg-white px-3 py-1.5 hover:bg-black/5"
        >
          <UserIcon className="w-5 h-5 text-inksoft" />
          <div>
            <p className="text-sm font-medium text-ink">{user?.full_name || "User"}</p>
            <p className="text-xs text-inksoft capitalize">{user?.role || ""}</p>
          </div>
          <span className="w-1 h-1 rounded-full bg-primary"></span>
        </div>

        {userMenuOpen && (
          <div className="absolute right-0 mt-2 w-48 bg-white border border-black/10 rounded-xl shadow-card py-2">
            <button
              onClick={() => {
                logout();
                router.push("/auth/login");
              }}
              className="w-full text-left px-4 py-2 text-sm text-danger flex items-center gap-2 hover:bg-danger/5"
            >
              Sign out
            </button>
          </div>
        )}
      </div>
    </header>
  );
}