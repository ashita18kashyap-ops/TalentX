/**
 * Auth helpers: token/user storage.
 */
import api from "./api";

export type UserRole = "admin" | "hr" | "employee" | "project_lead";

export interface TalentUser {
  id: string;
  email: string;
  full_name: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
}

export function setToken(token: string) {
  localStorage.setItem("talentx_token", token);
}

export function getToken(): string | null {
  return typeof window !== "undefined"
    ? localStorage.getItem("talentx_token")
    : null;
}

export function removeToken() {
  localStorage.removeItem("talentx_token");
  localStorage.removeItem("talentx_user");
}

export function setUser(user: TalentUser) {
  localStorage.setItem("talentx_user", JSON.stringify(user));
}

export function getUser(): TalentUser | null {
  if (typeof window === "undefined") return null;
  const raw = localStorage.getItem("talentx_user");
  if (!raw) return null;
  try {
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

export function isAuthenticated(): boolean {
  return !!getToken();
}

export function hasRole(allowed: UserRole[]): boolean {
  const user = getUser();
  return user ? allowed.includes(user.role as UserRole) : false;
}

export async function login(email: string, password: string) {
  const res = await api.post("/auth/login", { email, password });
  const { access_token } = res.data;
  setToken(access_token);
  const me = await api.get("/auth/me");
  setUser(me.data);
  return me.data;
}

export async function register(data: {
  email: string;
  password: string;
  full_name: string;
  role: UserRole;
}) {
  const res = await api.post("/auth/register", data);
  return res.data;
}

export async function logout() {
  removeToken();
}