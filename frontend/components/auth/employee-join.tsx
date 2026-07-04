"use client";

import { type Dispatch, type SetStateAction, useState, useEffect } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { UserPlus } from "lucide-react";
import { cn } from "@/lib/utils";
import {
  listCompanies,
  listPredefinedRoles,
  createJoinRequest as createJoinRequestApi
} from "@/lib/api";

type JoinRequest = {
  company: string;
  companyCode: string;
  desiredRole: string;
  department: string;
  reason: string;
  reportingManager: string;
  permissions: string[];
};

const permissionLibrary = {
  CEO: ["manage_company", "view_reports", "agent_monitoring", "approve_leaves", "manage_payroll", "view_finance", "approve_payouts", "assign_tasks", "approve_work"],
  CFO: ["view_finance", "approve_payouts", "view_reports", "assign_tasks", "view_own_profile"],
  HR: ["view_employees", "manage_attendance", "manage_payroll", "approve_leaves", "view_reports", "assign_tasks", "view_own_profile"],
  Manager: ["assign_tasks", "approve_work", "view_employees", "view_own_profile"],
  Intern: ["view_own_profile", "view_own_tasks", "view_own_attendance", "view_own_leaves"],
  Employee: ["view_own_profile", "view_own_tasks", "view_own_attendance", "view_own_salary", "view_own_leaves"]
};

function getPermissionsForRole(role: string) {
  if (role.includes("CEO") || role.includes("Founder") || role.includes("Owner")) return permissionLibrary.CEO;
  if (role.includes("CFO") || role.includes("Finance")) return permissionLibrary.CFO;
  if (role.includes("HR")) return permissionLibrary.HR;
  if (role.includes("Manager") || role.includes("Lead")) return permissionLibrary.Manager;
  if (role.includes("Intern")) return permissionLibrary.Intern;
  return permissionLibrary.Employee;
}

function KpiDark({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg border border-white/10 bg-white/[0.08] p-4">
      <p className="text-xs font-bold uppercase tracking-[0.12em] text-slate-400">{label}</p>
      <p className="mt-1 text-2xl font-black text-white">{value}</p>
    </div>
  );
}

export function EmployeeJoin({
  setPage,
  setAccessStatus,
  joinRequest,
  setJoinRequest
}: {
  setPage: (page: any) => void;
  setAccessStatus: (status: "none" | "pending" | "approved") => void;
  joinRequest: JoinRequest;
  setJoinRequest: Dispatch<SetStateAction<JoinRequest>>;
}) {
  const [companiesList, setCompaniesList] = useState<any[]>([]);
  const [predefinedRoles, setPredefinedRoles] = useState<Record<string, [string, string][]>>({});
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");

  const [form, setForm] = useState({
    fullName: "Alex Rivera",
    email: "alex.rivera@greengalaxy.example",
    phone: "+91-98765-43210",
    password: "demo",
    companyCode: "",
    selectedCompanyId: null as number | null,
    departmentName: "Technology",
    roleName: "Software Engineer",
    customRole: "",
    reportsTo: "",
    reason: "Applying for the engineering position."
  });

  useEffect(() => {
    const fetchMetadata = async () => {
      try {
        const comps = await listCompanies();
        setCompaniesList(comps);
        const rolesMap = await listPredefinedRoles();
        setPredefinedRoles(rolesMap);
      } catch (err) {
        console.error("Failed to load companies/roles:", err);
      }
    };
    fetchMetadata();
  }, []);

  const handleInputChange = (field: string, value: string | number | null) => {
    setForm((prev) => ({ ...prev, [field]: value }));
  };

  const handleCompanySelect = (compId: number, compCode: string) => {
    setForm((prev) => ({ ...prev, selectedCompanyId: compId, companyCode: compCode }));
  };

  const handleJoinSubmit = async () => {
    setErrorMsg("");
    if (!form.fullName || !form.email || !form.password) {
      setErrorMsg("Please fill in Full Name, Email, and Password.");
      return;
    }
    const finalCompanyCode = form.companyCode || (form.selectedCompanyId ? companiesList.find(c => c.company_id === form.selectedCompanyId)?.company_code : "");
    if (!finalCompanyCode) {
      setErrorMsg("Please select a company or type a company code.");
      return;
    }
    setLoading(true);
    try {
      await createJoinRequestApi({
        full_name: form.fullName,
        email: form.email,
        password: form.password,
        phone: form.phone,
        company_code: finalCompanyCode,
        department: form.departmentName,
        role: form.roleName,
        custom_role: form.customRole,
        reports_to: form.reportsTo ? parseInt(form.reportsTo) : undefined,
        reason: form.reason
      });

      const selectedComp = companiesList.find(c => c.company_code === finalCompanyCode);
      setJoinRequest({
        company: selectedComp ? selectedComp.company_name : finalCompanyCode,
        companyCode: finalCompanyCode,
        desiredRole: form.customRole || form.roleName,
        department: form.departmentName,
        reason: form.reason,
        reportingManager: form.reportsTo ? `Reporting Manager User ID: ${form.reportsTo}` : "Waiting for HR assignment",
        permissions: getPermissionsForRole(form.roleName)
      });

      setAccessStatus("pending");
      setPage("pending");
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to register join request.");
    } finally {
      setLoading(false);
    }
  };

  const currentPredefinedRoles = predefinedRoles[form.departmentName] || [];

  return (
    <main className="min-h-screen bg-[#f6f8fc] p-4 text-slate-950 sm:p-6 lg:p-8">
      <div className="mx-auto grid max-w-7xl gap-5 xl:grid-cols-[0.8fr_1.2fr]">
        <Card className="dark-panel border-slate-900 text-white shadow-glass">
          <CardContent className="flex min-h-[620px] flex-col justify-between p-6">
            <div>
              <Button onClick={() => setPage("auth")} variant="outline" className="mb-8 border-white/15 bg-white/10 text-white hover:bg-white/15">
                Back to auth
              </Button>
              <Badge className="bg-white/10 text-blue-100">Employee Workspace Join</Badge>
              <h1 className="mt-5 text-4xl font-black">Request workspace entry before logging in.</h1>
              <p className="mt-4 text-sm leading-6 text-slate-300">
                Newly registered employee requests must be reviewed and approved by the company's HR department before unlocking active dashboards.
              </p>
            </div>
            <div className="grid gap-3 sm:grid-cols-2">
              <KpiDark label="Workspace Lock" value="Locked" />
              <KpiDark label="Access Status" value="Pending HR" />
            </div>
          </CardContent>
        </Card>

        <div className="space-y-5">
          <Card className="glass-panel">
            <CardHeader>
              <CardTitle>1. Personal Details</CardTitle>
              <CardDescription>Enter your identity credentials for the work profile.</CardDescription>
            </CardHeader>
            <CardContent className="grid gap-4 sm:grid-cols-2">
              <label className="space-y-1 text-xs font-bold text-slate-600">
                Full Name
                <Input value={form.fullName} onChange={(e) => handleInputChange("fullName", e.target.value)} placeholder="Full Name" />
              </label>
              <label className="space-y-1 text-xs font-bold text-slate-600">
                Work Email
                <Input value={form.email} onChange={(e) => handleInputChange("email", e.target.value)} placeholder="email@company.com" />
              </label>
              <label className="space-y-1 text-xs font-bold text-slate-600">
                Phone Number
                <Input value={form.phone} onChange={(e) => handleInputChange("phone", e.target.value)} placeholder="Phone" />
              </label>
              <label className="space-y-1 text-xs font-bold text-slate-600">
                Password
                <Input type="password" value={form.password} onChange={(e) => handleInputChange("password", e.target.value)} placeholder="Password" />
              </label>
            </CardContent>
          </Card>

          <Card className="glass-panel">
            <CardHeader>
              <CardTitle>2. Select Company</CardTitle>
              <CardDescription>Choose from active companies or enter your organization's unique code.</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid gap-3 md:grid-cols-2 max-h-48 overflow-y-auto pr-1">
                {companiesList.map((company) => (
                  <button
                    key={company.company_id}
                    onClick={() => handleCompanySelect(company.company_id, company.company_code)}
                    className={cn(
                      "rounded-lg border bg-white p-4 text-left shadow-sm transition hover:border-blue-300",
                      form.selectedCompanyId === company.company_id && "border-blue-500 ring-2 ring-blue-100"
                    )}
                  >
                    <p className="font-black text-sm text-slate-900">{company.company_name}</p>
                    <p className="mt-1 text-xs text-muted-foreground">{company.industry} - {company.city}</p>
                    <Badge className="mt-3 text-xs">{company.company_code}</Badge>
                  </button>
                ))}
              </div>
              <label className="block space-y-1 text-xs font-bold text-slate-600">
                Or type Company Code
                <Input
                  value={form.companyCode}
                  onChange={(event) => handleInputChange("companyCode", event.target.value.toUpperCase())}
                  placeholder="e.g. TN"
                />
              </label>
            </CardContent>
          </Card>

          <Card className="glass-panel">
            <CardHeader>
              <CardTitle>3. Department & Requested Role</CardTitle>
              <CardDescription>HR will review details, assign permissions, and confirm your workspace routing.</CardDescription>
            </CardHeader>
            <CardContent className="grid gap-4 md:grid-cols-2">
              <label className="space-y-2 text-xs font-bold text-slate-600">
                Department
                <select value={form.departmentName} onChange={(event) => handleInputChange("departmentName", event.target.value)} className="h-10 w-full rounded-lg border border-input bg-white px-3 text-sm">
                  {Object.keys(predefinedRoles).map((d) => (
                    <option key={d} value={d}>{d}</option>
                  ))}
                  {Object.keys(predefinedRoles).length === 0 && (
                    ["Executive", "HR", "Finance", "Technology", "Product", "Design", "Sales", "Marketing", "Operations", "Manufacturing", "Retail", "Cafe", "Hotel", "Healthcare", "Education"].map((d) => <option key={d} value={d}>{d}</option>)
                  )}
                </select>
              </label>
              
              <label className="space-y-2 text-xs font-bold text-slate-600">
                Desired Role
                <select value={form.roleName} onChange={(event) => handleInputChange("roleName", event.target.value)} className="h-10 w-full rounded-lg border border-input bg-white px-3 text-sm">
                  {currentPredefinedRoles.map(([r]) => (
                    <option key={r} value={r}>{r}</option>
                  ))}
                  {currentPredefinedRoles.length === 0 && (
                    ["Employee", "Intern", "Software Engineer", "HR Specialist", "Manager"].map((r) => <option key={r} value={r}>{r}</option>)
                  )}
                </select>
              </label>

              <label className="space-y-2 text-xs font-bold text-slate-600 md:col-span-2">
                Custom Role (If not listed above)
                <Input value={form.customRole} onChange={(e) => handleInputChange("customRole", e.target.value)} placeholder="e.g. Technical Staff" />
              </label>

              <label className="space-y-2 text-xs font-bold text-slate-600 md:col-span-2">
                Reporting Manager User ID (Optional)
                <Input value={form.reportsTo} onChange={(e) => handleInputChange("reportsTo", e.target.value)} placeholder="Manager ID" />
              </label>

              <label className="space-y-2 text-xs font-bold text-slate-600 md:col-span-2">
                Reason for Access
                <Input value={form.reason} onChange={(event) => handleInputChange("reason", event.target.value)} placeholder="Why do you need workspace access?" />
              </label>
              
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-4 md:col-span-2">
                <p className="text-sm font-black">Predefined permissions preview</p>
                <div className="mt-3 flex flex-wrap gap-2">
                  {getPermissionsForRole(form.roleName).map((permission) => (
                    <Badge key={permission} variant="outline">{permission}</Badge>
                  ))}
                </div>
              </div>

              {errorMsg && <p className="text-xs font-bold text-red-600 md:col-span-2">{errorMsg}</p>}

              <Button
                className="md:col-span-2"
                onClick={handleJoinSubmit}
                disabled={loading}
              >
                {loading ? "Submitting request..." : "Send Request to HR"}
              </Button>
            </CardContent>
          </Card>
        </div>
      </div>
    </main>
  );
}
