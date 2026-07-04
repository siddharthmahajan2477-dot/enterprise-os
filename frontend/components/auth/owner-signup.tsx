"use client";

import { useState } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Sparkles, UploadCloud } from "lucide-react";
import { registerCompany as registerCompanyApi } from "@/lib/api";

function roleToWorkspace(role: string) {
  if (role.includes("CFO") || role.includes("Finance")) return "CFO / Finance";
  if (role.includes("HR")) return "HR Manager";
  if (role.includes("Manager") || role.includes("Lead")) return "Department Manager";
  if (role.includes("Employee") || role.includes("Intern") || role.includes("Engineer")) return "Employee";
  return "CEO / Executive";
}

function Kpi({ label, value, note }: { label: string; value: string; note: string }) {
  return (
    <Card className="glass-panel border-slate-200">
      <CardContent className="p-4">
        <p className="text-sm font-semibold text-muted-foreground">{label}</p>
        <p className="mt-2 text-2xl font-black">{value}</p>
        <p className="mt-1 text-xs font-bold text-emerald-600">{note}</p>
      </CardContent>
    </Card>
  );
}

function UploadPanel() {
  return (
    <Card className="glass-panel">
      <CardHeader>
        <CardTitle>Data Upload</CardTitle>
        <CardDescription>CSV, Excel, PDF reports, databases, APIs, manual inputs, and real-time streams.</CardDescription>
      </CardHeader>
      <CardContent>
        <div className="rounded-lg border border-dashed border-blue-300 bg-blue-50/70 p-8 text-center">
          <UploadCloud className="mx-auto h-10 w-10 text-blue-700" />
          <p className="mt-4 font-black">Drop enterprise data here</p>
          <p className="mt-1 text-sm text-muted-foreground">Ingestion and classification agents will preview schema quality.</p>
        </div>
        <div className="mt-4 grid gap-3 sm:grid-cols-3">
          <Kpi label="Queued" value="3" note="Files" />
          <Kpi label="Schema" value="92%" note="Confidence" />
          <Kpi label="Rows" value="12.4K" note="Preview" />
        </div>
      </CardContent>
    </Card>
  );
}

export function OwnerSignup({
  setPage,
  setAccessStatus,
  setWorkspace,
  setCurrentUser
}: {
  setPage: (page: any) => void;
  setAccessStatus: (status: "none" | "pending" | "approved") => void;
  setWorkspace: (workspace: string) => void;
  setCurrentUser: (user: any) => void;
}) {
  const [activeTab, setActiveTab] = useState<"owner" | "company" | "infra">("owner");
  const [errorMsg, setErrorMsg] = useState("");
  const [successMsg, setSuccessMsg] = useState("");
  const [loading, setLoading] = useState(false);

  const [formData, setFormData] = useState({
    companyName: "Phoenix Tech Labs",
    businessType: "Startup",
    industry: "AI Services & SaaS",
    country: "India",
    state: "Karnataka",
    city: "Bengaluru",
    website: "https://phoenixtech.example",
    companySize: 15,
    ownerName: "Devin Nair",
    email: "devin.nair@phoenixtech.example",
    password: "demo",
    confirmPassword: "demo",
    ownerRole: "CEO",
    phone: "+91-90000-88888",
    profilePhoto: "https://images.unsplash.com/photo-1472099645785-5658abf4ff4e",
    serverType: "cloud_server",
    storageType: "cloud_storage",
    provider: "AWS"
  });

  const handleInputChange = (field: string, value: string | number) => {
    setFormData((prev) => ({ ...prev, [field]: value }));
  };

  const handleRegister = async () => {
    setErrorMsg("");
    setSuccessMsg("");
    if (!formData.companyName || !formData.ownerName || !formData.email || !formData.password) {
      setErrorMsg("Missing required fields (Company Name, Owner Name, Email, Password)");
      return;
    }
    if (formData.password !== formData.confirmPassword) {
      setErrorMsg("Passwords do not match");
      return;
    }
    setLoading(true);
    try {
      const res = await registerCompanyApi({
        company_name: formData.companyName,
        business_type: formData.businessType,
        industry: formData.industry,
        country: formData.country,
        state: formData.state,
        city: formData.city,
        website: formData.website,
        company_size: Number(formData.companySize),
        owner_name: formData.ownerName,
        email: formData.email,
        password: formData.password,
        owner_role: formData.ownerRole,
        phone: formData.phone,
        profile_photo: formData.profilePhoto,
        server_type: formData.serverType,
        storage_type: formData.storageType,
        provider: formData.provider
      });

      setSuccessMsg("Company registered and workspace created successfully!");
      window.localStorage.setItem("enterprise_os_token", res.token);
      setCurrentUser(res.owner);
      setAccessStatus("approved");
      
      const workspaceName = roleToWorkspace(res.owner.role?.role_name || "CEO");
      setWorkspace(workspaceName);
      
      setTimeout(() => {
        setPage("ceo");
      }, 1500);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Failed to register company.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="grid gap-5 xl:grid-cols-[1.3fr_0.7fr]">
      <Card className="glass-panel">
        <CardHeader>
          <CardTitle>Company Registration & Deploy Workspace</CardTitle>
          <CardDescription>Setup company variables, owner credentials, and bind primary infrastructure.</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex border-b border-slate-200 mb-4">
            <button onClick={() => setActiveTab("owner")} className={`px-4 py-2 text-sm font-bold border-b-2 ${activeTab === "owner" ? "border-blue-500 text-blue-600" : "border-transparent text-slate-500"}`}>1. Personal Info</button>
            <button onClick={() => setActiveTab("company")} className={`px-4 py-2 text-sm font-bold border-b-2 ${activeTab === "company" ? "border-blue-500 text-blue-600" : "border-transparent text-slate-500"}`}>2. Company profile</button>
            <button onClick={() => setActiveTab("infra")} className={`px-4 py-2 text-sm font-bold border-b-2 ${activeTab === "infra" ? "border-blue-500 text-blue-600" : "border-transparent text-slate-500"}`}>3. Infrastructure</button>
          </div>

          {activeTab === "owner" && (
            <div className="grid gap-4 sm:grid-cols-2 pt-2">
              <label className="space-y-1 text-xs font-bold text-slate-600">
                Full Name
                <Input value={formData.ownerName} onChange={(e) => handleInputChange("ownerName", e.target.value)} placeholder="Full Name" />
              </label>
              <label className="space-y-1 text-xs font-bold text-slate-600">
                Work Email
                <Input value={formData.email} onChange={(e) => handleInputChange("email", e.target.value)} placeholder="dev@company.com" />
              </label>
              <label className="space-y-1 text-xs font-bold text-slate-600">
                Phone Number
                <Input value={formData.phone} onChange={(e) => handleInputChange("phone", e.target.value)} placeholder="+91-00000-00000" />
              </label>
              <label className="space-y-1 text-xs font-bold text-slate-600">
                Owner Role
                <select value={formData.ownerRole} onChange={(e) => handleInputChange("ownerRole", e.target.value)} className="h-11 w-full rounded-lg border border-input bg-white px-3 text-sm">
                  <option value="CEO">CEO</option>
                  <option value="Founder">Founder</option>
                  <option value="Owner">Owner</option>
                  <option value="Admin">Admin</option>
                </select>
              </label>
              <label className="space-y-1 text-xs font-bold text-slate-600">
                Password
                <Input type="password" value={formData.password} onChange={(e) => handleInputChange("password", e.target.value)} placeholder="Password" />
              </label>
              <label className="space-y-1 text-xs font-bold text-slate-600">
                Confirm Password
                <Input type="password" value={formData.confirmPassword} onChange={(e) => handleInputChange("confirmPassword", e.target.value)} placeholder="Confirm Password" />
              </label>
              <label className="space-y-1 text-xs font-bold text-slate-600 sm:col-span-2">
                Profile Photo URL (Optional)
                <Input value={formData.profilePhoto} onChange={(e) => handleInputChange("profilePhoto", e.target.value)} placeholder="https://..." />
              </label>
            </div>
          )}

          {activeTab === "company" && (
            <div className="grid gap-4 sm:grid-cols-2 pt-2">
              <label className="space-y-1 text-xs font-bold text-slate-600">
                Company Name
                <Input value={formData.companyName} onChange={(e) => handleInputChange("companyName", e.target.value)} placeholder="My Company" />
              </label>
              <label className="space-y-1 text-xs font-bold text-slate-600">
                Business Type
                <select value={formData.businessType} onChange={(e) => handleInputChange("businessType", e.target.value)} className="h-11 w-full rounded-lg border border-input bg-white px-3 text-sm">
                  {["Startup", "Cafe", "Hotel", "Retail", "Manufacturing", "Enterprise"].map((t) => <option key={t} value={t}>{t}</option>)}
                </select>
              </label>
              <label className="space-y-1 text-xs font-bold text-slate-600">
                Industry
                <Input value={formData.industry} onChange={(e) => handleInputChange("industry", e.target.value)} placeholder="e.g. Technology" />
              </label>
              <label className="space-y-1 text-xs font-bold text-slate-600">
                Company Size
                <Input type="number" value={formData.companySize} onChange={(e) => handleInputChange("companySize", Number(e.target.value))} placeholder="10" />
              </label>
              <label className="space-y-1 text-xs font-bold text-slate-600">
                Country
                <Input value={formData.country} onChange={(e) => handleInputChange("country", e.target.value)} placeholder="India" />
              </label>
              <label className="space-y-1 text-xs font-bold text-slate-600">
                State
                <Input value={formData.state} onChange={(e) => handleInputChange("state", e.target.value)} placeholder="State" />
              </label>
              <label className="space-y-1 text-xs font-bold text-slate-600">
                City
                <Input value={formData.city} onChange={(e) => handleInputChange("city", e.target.value)} placeholder="City" />
              </label>
              <label className="space-y-1 text-xs font-bold text-slate-600">
                Website
                <Input value={formData.website} onChange={(e) => handleInputChange("website", e.target.value)} placeholder="https://..." />
              </label>
            </div>
          )}

          {activeTab === "infra" && (
            <div className="grid gap-4 sm:grid-cols-2 pt-2">
              <label className="space-y-1 text-xs font-bold text-slate-600">
                Server Type
                <select value={formData.serverType} onChange={(e) => handleInputChange("serverType", e.target.value)} className="h-11 w-full rounded-lg border border-input bg-white px-3 text-sm">
                  <option value="cloud_server">Cloud Server</option>
                  <option value="vps">VPS</option>
                  <option value="on_prem_server">On-Prem Server</option>
                  <option value="dedicated_server">Dedicated Server</option>
                  <option value="private_datacenter">Private Datacenter</option>
                  <option value="hybrid_server">Hybrid Server</option>
                </select>
              </label>
              <label className="space-y-1 text-xs font-bold text-slate-600">
                Storage Type
                <select value={formData.storageType} onChange={(e) => handleInputChange("storageType", e.target.value)} className="h-11 w-full rounded-lg border border-input bg-white px-3 text-sm">
                  <option value="cloud_storage">Cloud Storage</option>
                  <option value="object_storage">Object Storage</option>
                  <option value="nas">NAS</option>
                  <option value="ssd_hdd_arrays">SSD/HDD Arrays</option>
                  <option value="local_storage">Local Storage</option>
                </select>
              </label>
              <label className="space-y-1 text-xs font-bold text-slate-600 sm:col-span-2">
                Cloud Provider
                <select value={formData.provider} onChange={(e) => handleInputChange("provider", e.target.value)} className="h-11 w-full rounded-lg border border-input bg-white px-3 text-sm">
                  <option value="AWS">Amazon Web Services (AWS)</option>
                  <option value="Google Cloud">Google Cloud Platform (GCP)</option>
                  <option value="Azure">Microsoft Azure</option>
                  <option value="DigitalOcean">DigitalOcean</option>
                  <option value="Dropbox">Dropbox</option>
                  <option value="Self-hosted Linux">Self-hosted Linux</option>
                </select>
              </label>
            </div>
          )}

          {errorMsg && <p className="text-xs font-bold text-red-600 mt-4">{errorMsg}</p>}
          {successMsg && <p className="text-xs font-bold text-emerald-700 mt-4">{successMsg}</p>}

          <div className="mt-6 flex justify-between">
            {activeTab !== "owner" && (
              <Button onClick={() => setActiveTab(activeTab === "infra" ? "company" : "owner")} variant="outline">Back</Button>
            )}
            <div className="ml-auto">
              {activeTab !== "infra" ? (
                <Button onClick={() => setActiveTab(activeTab === "owner" ? "company" : "infra")}>Next Step</Button>
              ) : (
                <Button onClick={handleRegister} disabled={loading}>{loading ? "Configuring & Deploying..." : "Register & Open Workspace"}</Button>
              )}
            </div>
          </div>
        </CardContent>
      </Card>
      
      <div className="space-y-4">
        <Card className="glass-panel">
          <CardHeader>
            <CardTitle>Onboarding Summary</CardTitle>
            <CardDescription>Visual state values of the company workspace.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-2 text-xs">
            <div className="flex justify-between border-b pb-1">
              <span className="font-bold text-slate-500">Company:</span>
              <span className="font-semibold text-slate-900">{formData.companyName}</span>
            </div>
            <div className="flex justify-between border-b pb-1">
              <span className="font-bold text-slate-500">Owner Name:</span>
              <span className="font-semibold text-slate-900">{formData.ownerName}</span>
            </div>
            <div className="flex justify-between border-b pb-1">
              <span className="font-bold text-slate-500">Owner Role:</span>
              <span className="font-semibold text-slate-900">{formData.ownerRole}</span>
            </div>
            <div className="flex justify-between border-b pb-1">
              <span className="font-bold text-slate-500">Industry:</span>
              <span className="font-semibold text-slate-900">{formData.industry}</span>
            </div>
            <div className="flex justify-between border-b pb-1">
              <span className="font-bold text-slate-500">Host Server:</span>
              <span className="font-semibold text-slate-900">{formData.serverType} ({formData.provider})</span>
            </div>
            <div className="flex justify-between">
              <span className="font-bold text-slate-500">Storage:</span>
              <span className="font-semibold text-slate-900">{formData.storageType}</span>
            </div>
          </CardContent>
        </Card>
        
        <UploadPanel />
      </div>
    </div>
  );
}
