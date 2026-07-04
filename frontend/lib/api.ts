export const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

export type LoginPayload = {
  email: string;
  password: string;
};

export type AuthUser = {
  user_id: number;
  full_name: string;
  email: string;
  company_id: number | null;
  department_id: number | null;
  role_id: number | null;
  status: string;
};

export type LoginResponse = {
  user: AuthUser;
  token: string;
  token_type: "bearer";
  status: string;
  company_id: number | null;
  department_id: number | null;
  role_id: number | null;
  workspace: string;
  dashboard_type: string;
  sidebar_items: string[];
  role_code: string | null;
  permissions: string[];
  access_levels: Record<string, string>;
};

export type CompanyRegistrationPayload = {
  company_name: string;
  business_type: string;
  industry?: string;
  country?: string;
  state?: string;
  city?: string;
  website?: string;
  company_size: number;
  owner_name: string;
  email: string;
  password: string;
  owner_role?: string;
  phone?: string;
  profile_photo?: string;
  server_type?: string;
  storage_type?: string;
  provider?: string;
};

export type SocialLoginPayload = {
  provider: string;
  email: string;
  full_name: string;
  token?: string;
};

export type ForgotPasswordPayload = {
  email: string;
};

export type ResetPasswordPayload = {
  email: string;
  token: string;
  password?: string;
};

export type EmployeeOnboardingPayload = {
  full_name: string;
  email: string;
  password?: string;
  phone?: string;
  company_id?: number;
  company_code?: string;
  department: string;
  role: string;
  custom_role?: string;
  reports_to?: number;
  reason?: string;
};

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(options?.headers ?? {})
    }
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({ detail: "Request failed" }));
    throw new Error(error.detail ?? "Request failed");
  }

  return response.json() as Promise<T>;
}

export function login(payload: LoginPayload) {
  return request<LoginResponse>("/auth/login", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function getCurrentUser(token: string) {
  return request<LoginResponse>("/auth/me", {
    headers: { Authorization: `Bearer ${token}` }
  });
}

export function getWorkspaceConfig(token: string) {
  return request<any>("/workspace/config", {
    headers: { Authorization: `Bearer ${token}` }
  });
}

export function registerCompany(payload: CompanyRegistrationPayload) {
  return request<any>("/company/register", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function listCompanies() {
  return request<any[]>("/companies");
}

export function searchCompanies(q: string) {
  return request<any[]>(`/companies/search?q=${encodeURIComponent(q)}`);
}

export function listDepartments(companyId: number) {
  return request<any[]>(`/company/${companyId}/departments`);
}

export function listRoles(companyId: number) {
  return request<any[]>(`/company/${companyId}/roles`);
}

export function listPredefinedRoles() {
  return request<Record<string, [string, string][]>>("/roles/predefined");
}

export function socialLogin(payload: SocialLoginPayload) {
  return request<LoginResponse>("/auth/social", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function forgotPassword(payload: ForgotPasswordPayload) {
  return request<{ message: string; token: string }>("/auth/forgot-password", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function resetPassword(payload: ResetPasswordPayload) {
  return request<{ message: string }>("/auth/reset-password", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function createJoinRequest(payload: EmployeeOnboardingPayload) {
  return request<any>("/join-request/create", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function listTasks(companyId: number) {
  return request<any>(`/tasks?company_id=${companyId}`);
}

export function listUsers(companyId: number) {
  return request<any>(`/users?company_id=${companyId}`);
}

export function listJoinRequests(token: string, companyId: number) {
  return request<any[]>(`/hr/join-requests?company_id=${companyId}`, {
    headers: { Authorization: `Bearer ${token}` }
  });
}

export function reviewJoinRequest(token: string, requestId: number, payload: any) {
  return request<any>(`/hr/join-requests/${requestId}/review`, {
    method: "PATCH",
    headers: { Authorization: `Bearer ${token}` },
    body: JSON.stringify(payload)
  });
}

export function getSecurityOverview(token: string, companyId: number) {
  return request<any>(`/security?company_id=${companyId}`, {
    headers: { Authorization: `Bearer ${token}` }
  });
}

export function listAuditLogs(token: string, companyId: number, limit: number = 100) {
  return request<any[]>(`/audit-logs?company_id=${companyId}&limit=${limit}`, {
    headers: { Authorization: `Bearer ${token}` }
  });
}

export function getCommandCenterHome(token: string, companyId: number) {
  return request<any>(`/command?company_id=${companyId}`, {
    headers: { Authorization: `Bearer ${token}` }
  });
}

export function queryCommand(token: string, payload: { company_id: number; query: string; include_charts?: boolean }) {
  return request<any>("/command/query", {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
    body: JSON.stringify(payload)
  });
}

export function getAnalytics(token: string, companyId: number, startDate?: string, endDate?: string) {
  let url = `/analytics?company_id=${companyId}`;
  if (startDate) url += `&start_date=${encodeURIComponent(startDate)}`;
  if (endDate) url += `&end_date=${encodeURIComponent(endDate)}`;
  return request<any>(url, {
    headers: { Authorization: `Bearer ${token}` }
  });
}

export function getAgentsMonitoring(token: string, companyId: number) {
  return request<any>(`/agents/monitoring?company_id=${companyId}`, {
    headers: { Authorization: `Bearer ${token}` }
  });
}

export function runAgent(token: string, payload: { company_id: number; agent_type?: string; agent_name?: string; trigger_type: string; trigger_event?: string; triggered_by?: number; payload?: any }) {
  return request<any>("/agents/run", {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
    body: JSON.stringify(payload)
  });
}

export function runAllAgents(token: string, companyId: number, triggeredBy?: number) {
  return request<any>(`/agents/run-all/${companyId}${triggeredBy ? `?triggered_by=${triggeredBy}` : ""}`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` }
  });
}

export function generateReport(token: string, payload: { company_id: number; report_type: string; generated_by: number; user_id?: number; start_date?: string; end_date?: string; export_format: string }) {
  return request<any>("/reports/generate", {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
    body: JSON.stringify(payload)
  });
}

export function listGeneratedReports(token: string, companyId: number) {
  return request<any[]>(`/reports?company_id=${companyId}`, {
    headers: { Authorization: `Bearer ${token}` }
  });
}

export function listWorkflows(token: string, companyId: number, status?: string) {
  let url = `/workflows?company_id=${companyId}`;
  if (status) url += `&status=${encodeURIComponent(status)}`;
  return request<any[]>(url, {
    headers: { Authorization: `Bearer ${token}` }
  });
}

export function createWorkflow(token: string, payload: { company_id: number; name: string; trigger_event: string; created_by: number; steps?: string; status?: string }) {
  return request<any>("/workflow/create", {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
    body: JSON.stringify(payload)
  });
}

export function updateWorkflow(token: string, payload: { workflow_id: number; name?: string; trigger_event?: string; status?: string; steps?: string }) {
  return request<any>("/workflow/update", {
    method: "PATCH",
    headers: { Authorization: `Bearer ${token}` },
    body: JSON.stringify(payload)
  });
}

export function runWorkflowAutomation(token: string, companyId: number, triggerEvent: string, payload?: any) {
  return request<any>(`/workflow/run?company_id=${companyId}&trigger_event=${encodeURIComponent(triggerEvent)}`, {
    method: "POST",
    headers: { Authorization: `Bearer ${token}` },
    body: JSON.stringify(payload || {})
  });
}

