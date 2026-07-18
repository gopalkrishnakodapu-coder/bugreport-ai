import axios from "axios";

export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export const api = axios.create({ baseURL: API_BASE_URL });

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");
  if (token) {
    config.headers = config.headers ?? {};
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem("access_token");
      localStorage.removeItem("user");
      window.location.href = "/login";
    }
    return Promise.reject(error);
  }
);

// ---- Typed API surface ----

export interface User {
  id: string;
  name: string;
  email: string;
  role: "user" | "developer" | "admin";
  is_active: boolean;
  created_at: string;
}

export interface BugReport {
  id: string;
  bug_number: number;
  title: string;
  description: string;
  steps_to_reproduce: string;
  expected_behavior: string;
  actual_behavior: string;
  browser: string | null;
  operating_system: string | null;
  device: string | null;
  software_version: string | null;
  module: string | null;
  severity: "critical" | "high" | "medium" | "low";
  priority: "critical" | "high" | "medium" | "low";
  status: "open" | "in_progress" | "resolved" | "closed" | "archived";
  screenshot_path: string | null;
  log_file_path: string | null;
  reporter_id: string;
  assigned_to_id: string | null;
  created_at: string;
  updated_at: string;
  ai_title?: string | null;
  ai_description?: string | null;
  ai_root_cause?: string | null;
  ai_suggested_fix?: string | null;
  ai_suggested_action?: string | null;
  ai_severity?: string | null;
  ai_priority?: string | null;
  ai_confidence_score?: number | null;
  ai_test_cases?: string[] | null;
  ai_regression_risk?: string | null;
  ai_vision_findings?: Record<string, unknown> | null;
  ai_log_summary?: Record<string, unknown> | null;
  ai_analyzed_at?: string | null;
}

export interface DashboardStats {
  total_reports: number;
  critical: number;
  high: number;
  medium: number;
  low: number;
  open: number;
  in_progress: number;
  resolved: number;
  closed: number;
  recent_reports: BugReport[];
}

export const authApi = {
  register: (data: { name: string; email: string; password: string }) =>
    api.post("/api/auth/register", data),
  login: (data: { email: string; password: string }) => api.post("/api/auth/login", data),
  me: () => api.get<User>("/api/auth/me"),
  forgotPassword: (email: string) => api.post("/api/auth/forgot-password", { email }),
  resetPassword: (token: string, new_password: string) =>
    api.post("/api/auth/reset-password", { token, new_password }),
};

export const reportsApi = {
  list: (params: Record<string, string | number | undefined>) =>
    api.get<BugReport[]>("/api/reports", { params }),
  dashboard: () => api.get<DashboardStats>("/api/reports/dashboard"),
  get: (id: string) => api.get<BugReport>(`/api/reports/${id}`),
  create: (formData: FormData) =>
    api.post<BugReport>("/api/reports", formData, {
      headers: { "Content-Type": "multipart/form-data" },
    }),
  update: (id: string, data: Partial<BugReport>) => api.patch<BugReport>(`/api/reports/${id}`, data),
  remove: (id: string) => api.delete(`/api/reports/${id}`),
  analyze: (id: string) => api.post<BugReport>(`/api/ai/analyze/${id}`),
  exportUrl: (id: string, fmt: "pdf" | "markdown" | "json") =>
    `${API_BASE_URL}/api/reports/${id}/export/${fmt}`,
};
