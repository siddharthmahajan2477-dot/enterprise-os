"use client";

import { type Dispatch, type SetStateAction, useMemo, useState, useEffect } from "react";
import { motion } from "framer-motion";
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Line,
  LineChart,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";
import {
  Bell,
  Bot,
  ChevronDown,
  CheckCircle2,
  CircleDot,
  Command,
  Download,
  Eye,
  FileBarChart,
  Filter,
  KeyRound,
  LockKeyhole,
  Mail,
  Menu,
  MessageSquareText,
  MoreHorizontal,
  ReceiptText,
  Search,
  ShieldCheck,
  Sparkles,
  UploadCloud,
  UserPlus,
  UsersRound,
  WandSparkles
} from "lucide-react";
import { Avatar, AvatarFallback } from "@/components/ui/avatar";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Progress } from "@/components/ui/progress";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
  login as loginToApi,
  getCurrentUser,
  getWorkspaceConfig,
  registerCompany as registerCompanyApi,
  listCompanies,
  searchCompanies,
  listDepartments,
  listRoles,
  listPredefinedRoles,
  socialLogin as socialLoginApi,
  forgotPassword as forgotPasswordApi,
  resetPassword as resetPasswordApi,
  createJoinRequest as createJoinRequestApi,
  listTasks,
  listUsers,
  listJoinRequests as listJoinRequestsApi,
  reviewJoinRequest as reviewJoinRequestApi
} from "@/lib/api";
import { LoginPage } from "@/components/auth/login-page";
import { ForgotPassword } from "@/components/auth/forgot-password";
import { OwnerSignup } from "@/components/auth/owner-signup";
import { EmployeeJoin } from "@/components/auth/employee-join";
import { PendingAccess } from "@/components/auth/pending-access";
import { AICommandCenter } from "./ai-command-center";
import { AnalyticsPage } from "./analytics-page";
import { SecurityPage } from "./security-page";
import { WorkflowsPage } from "./workflows-page";
import { AgentMonitoring } from "./agent-monitoring";
import {
  advancedAgents,
  agents,
  alerts,
  approvalFlow,
  businessTypes,
  accessRequests,
  companies,
  companyProfile,
  dataSources,
  departments,
  financeRecords,
  hierarchyCafe,
  hierarchyEnterprise,
  metrics,
  monthly,
  navItems,
  operatingModules,
  PageKey,
  permissionLibrary,
  riskRegister,
  roleCodes,
  roles,
  securityControls,
  tasks,
  taskWorkflow,
  uploadQueue,
  utilityItems
} from "@/lib/data";
import { cn } from "@/lib/utils";

const pageTitles: Record<PageKey, { title: string; eyebrow: string; subtitle: string }> = {
  landing: {
    eyebrow: "Public Website",
    title: "Agentic Enterprise Operating System for Every Business",
    subtitle: "Manage operations, teams, finance, workflows, and intelligent agents in one unified platform."
  },
  auth: {
    eyebrow: "Access & Identity Layer",
    title: "Authentication",
    subtitle: "Email, SSO, MFA, role hierarchy, and session controls for enterprise access."
  },
  join: {
    eyebrow: "Company Join Request",
    title: "Request Company Access",
    subtitle: "Select a company or join by code, then request role, department, and reporting access."
  },
  pending: {
    eyebrow: "Limited Access",
    title: "Access Request Pending",
    subtitle: "Your workspace unlocks after HR approves role, department, manager, and permissions."
  },
  setup: {
    eyebrow: "Company Registration",
    title: "Register Any Business",
    subtitle: "Create the first owner, founder, CEO, or super admin account and capture the business operating profile."
  },
  org: {
    eyebrow: "Organization Builder",
    title: "Custom Role Hierarchy",
    subtitle: "Build enterprise, cafe, hotel, retail, workshop, manufacturing, or fully custom reporting structures."
  },
  tasks: {
    eyebrow: "Task Management",
    title: "Connected Task Workflow",
    subtitle: "Manager assigns, employee accepts, work moves to review, and approval notifications are routed automatically."
  },
  finance: {
    eyebrow: "Finance & Operations",
    title: "Universal Finance Ops",
    subtitle: "Track revenue, expenses, costs, salaries, reimbursements, proof uploads, and approval workflows."
  },
  uploads: {
    eyebrow: "Data & Proof Uploads",
    title: "Upload Center",
    subtitle: "Receipts, invoices, bills, PDFs, screenshots, and payroll proofs are classified and routed to workflows."
  },
  ceo: {
    eyebrow: "Role-Based Workspace",
    title: "CEO / Executive Dashboard",
    subtitle: "Company overview, revenue, profit, risks, strategic insights, and AI recommendations."
  },
  cfo: {
    eyebrow: "Role-Based Workspace",
    title: "CFO Finance Dashboard",
    subtitle: "Expense analysis, cash flow, budget vs actual, and financial risks."
  },
  hr: {
    eyebrow: "Role-Based Workspace",
    title: "HR Manager Dashboard",
    subtitle: "Attendance, payroll, hiring, attrition, employee overview, and performance review."
  },
  manager: {
    eyebrow: "Role-Based Workspace",
    title: "Department Manager Dashboard",
    subtitle: "Team productivity, tasks, deadlines, resource allocation, and performance."
  },
  employee: {
    eyebrow: "Role-Based Workspace",
    title: "Employee Dashboard",
    subtitle: "Profile, tasks, attendance, leaves, payslips, calendar, and notifications."
  },
  reports: {
    eyebrow: "Outputs & Actions",
    title: "Reports",
    subtitle: "AI reports, analytics reports, export actions, charts, and evidence tables."
  },
  security: {
    eyebrow: "Security & Compliance Layer",
    title: "Security Monitoring",
    subtitle: "Risks, audit logs, access logs, compliance posture, and threat monitoring."
  },
  notifications: {
    eyebrow: "Advanced Intelligence Agent",
    title: "Notification Center",
    subtitle: "Alerts, notifications, AI alerts, and event routing from the orchestration layer."
  },
  ai: {
    eyebrow: "Flagship AI Workspace",
    title: "AI Command Center",
    subtitle: "Ask natural-language questions, run prompts, inspect insights, and orchestrate agents."
  },
  workflows: {
    eyebrow: "Operations Automations Layer",
    title: "Workflow Builder",
    subtitle: "Design triggers, rules, and conditions to chain automated business actions."
  },
  agents: {
    eyebrow: "AI Agents Ecosystem",
    title: "Agent Monitoring",
    subtitle: "Live workflow status, performance metrics, pipeline visualization, and security telemetry."
  }
};

export function EnterpriseOS({ initialPage = "landing" }: { initialPage?: PageKey }) {
  const [page, setPage] = useState<PageKey>(initialPage);
  const [workspace, setWorkspace] = useState(roles[0]);
  const [accessStatus, setAccessStatus] = useState<"none" | "pending" | "approved">("approved");
  const [currentUser, setCurrentUser] = useState<any>(null);
  const [joinRequest, setJoinRequest] = useState({
    company: companies[0].name,
    companyCode: companies[0].code,
    desiredRole: "Employee",
    department: "Technology",
    reason: "Joining the business operating system workspace.",
    reportingManager: "Andre Moore",
    permissions: permissionLibrary.Employee
  });
  const header = pageTitles[page];

  useEffect(() => {
    const checkRememberedUser = async () => {
      const remember = window.localStorage.getItem("enterprise_os_remember_me");
      const token = window.localStorage.getItem("enterprise_os_token");
      if (remember === "true" && token) {
        try {
          const session = await getCurrentUser(token);
          const workspaceName = roleToWorkspace(session.workspace);
          setCurrentUser(session.user);
          setWorkspace(workspaceName);
          setAccessStatus(session.status === "active" ? "approved" : "pending");
          const dashboardPage = pageForWorkspace(workspaceName);
          setPage(session.status === "active" ? dashboardPage : "pending");
        } catch (err) {
          window.localStorage.removeItem("enterprise_os_token");
        }
      }
    };
    checkRememberedUser();
  }, []);

  if (page === "landing") {
    return <LandingPage setPage={setPage} />;
  }

  if (page === "auth") {
    return <AuthenticationPage setPage={setPage} setAccessStatus={setAccessStatus} setWorkspace={setWorkspace} setCurrentUser={setCurrentUser} />;
  }

  if (page === "join") {
    return <EmployeeJoin setPage={setPage} setAccessStatus={setAccessStatus} joinRequest={joinRequest} setJoinRequest={setJoinRequest} />;
  }

  return (
    <main className="min-h-screen dashboard-grid bg-[#f6f8fc] text-slate-950">
      <div className="flex min-h-screen">
        <aside className="hidden w-[286px] shrink-0 border-r border-white/10 bg-[#0b1020] text-white lg:block">
          <Sidebar page={page} setPage={setPage} workspace={workspace} accessStatus={accessStatus} />
        </aside>

        <section className="flex min-w-0 flex-1 flex-col">
          <Topbar workspace={workspace} setWorkspace={setWorkspace} setPage={setPage} accessStatus={accessStatus} currentUser={currentUser} />
          <div className="px-4 pb-8 pt-4 sm:px-6 lg:px-8">
            <Hero header={header} page={page} setPage={setPage} />
            <motion.div
              key={page}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.28 }}
              className="mt-5"
            >
              <PageContent page={page} setPage={setPage} accessStatus={accessStatus} setAccessStatus={setAccessStatus} joinRequest={joinRequest} setJoinRequest={setJoinRequest} setWorkspace={setWorkspace} currentUser={currentUser} setCurrentUser={setCurrentUser} />
            </motion.div>
          </div>
        </section>
      </div>
    </main>
  );
}

function LandingPage({ setPage }: { setPage: (page: PageKey) => void }) {
  const features = [
    { title: "Role-based Workspaces", body: "CEO, CFO, HR, manager, and employee views with permission-aware navigation.", icon: UsersRound },
    { title: "Task Management", body: "Assign, accept, review, complete, and approve work inside one operating flow.", icon: CheckCircle2 },
    { title: "Finance Management", body: "Track revenue, expenses, costs, salaries, reimbursements, and approvals.", icon: ReceiptText },
    { title: "Reports", body: "Generate business, finance, productivity, and employee reports with charts and tables.", icon: FileBarChart },
    { title: "Security", body: "Audit logs, access logs, compliance posture, and threat monitoring for every workspace.", icon: ShieldCheck },
    { title: "Agent Monitoring", body: "Watch classification, task, finance, risk, notification, security, and workflow agents.", icon: Bot }
  ];
  const workflow = ["Register Company", "Build Organization", "Add Employees", "Manage Operations", "Grow with Agents"];

  return (
    <main className="min-h-screen overflow-hidden bg-[#f6f8fc] text-slate-950">
      <section className="dark-panel relative px-4 pb-16 pt-5 text-white sm:px-6 lg:px-8">
        <nav className="mx-auto flex max-w-7xl items-center justify-between rounded-lg border border-white/10 bg-white/[0.06] px-4 py-3 backdrop-blur-xl">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-gradient-to-br from-blue-500 to-violet-500 shadow-lg shadow-blue-500/30">
              <Sparkles className="h-5 w-5" />
            </div>
            <div>
              <p className="text-sm font-black">Agentic Enterprise OS</p>
              <p className="text-xs text-slate-400">Agentic operating platform</p>
            </div>
          </div>
          <div className="hidden items-center gap-6 text-sm font-semibold text-slate-300 md:flex">
            <span>Features</span>
            <span>Businesses</span>
            <span>Workflow</span>
            <span>Pricing</span>
          </div>
          <div className="flex items-center gap-2">
            <Button onClick={() => setPage("auth")} variant="outline" className="hidden border-white/15 bg-white/10 text-white hover:bg-white/15 sm:inline-flex">
              Login
            </Button>
            <Button onClick={() => setPage("auth")} className="bg-white text-slate-950 hover:bg-blue-50">
              Start Free Trial
            </Button>
          </div>
        </nav>

        <div className="mx-auto grid max-w-7xl gap-10 pb-4 pt-16 lg:grid-cols-[0.92fr_1.08fr] lg:items-center">
          <div>
            <Badge className="border-white/10 bg-white/10 text-blue-100">Premium SaaS for every business</Badge>
            <h1 className="mt-5 max-w-4xl text-5xl font-black tracking-normal sm:text-6xl">
              Agentic Enterprise Operating System for Every Business
            </h1>
            <p className="mt-5 max-w-2xl text-lg leading-8 text-slate-300">
              Manage operations, teams, finance, workflows, and intelligent agents in one unified platform.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <Button onClick={() => setPage("auth")} size="lg" className="bg-white text-slate-950 hover:bg-blue-50">
                Start Free Trial
              </Button>
              <Button onClick={() => setPage("auth")} size="lg" variant="outline" className="border-white/15 bg-white/10 text-white hover:bg-white/15">
                Book Demo
              </Button>
            </div>
            <div className="mt-8 grid max-w-xl grid-cols-3 gap-3">
              <KpiDark label="Businesses" value="12+" />
              <KpiDark label="Agents" value="8" />
              <KpiDark label="Workflows" value="24/7" />
            </div>
          </div>

          <motion.div initial={{ opacity: 0, y: 18 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.5 }} className="rounded-lg border border-white/10 bg-white/[0.08] p-3 shadow-glass backdrop-blur-xl">
            <div className="rounded-lg bg-[#f6f8fc] p-4 text-slate-950">
              <div className="mb-4 flex items-center justify-between">
                <div>
                  <p className="text-sm font-black">Enterprise dashboard preview</p>
                  <p className="text-xs text-muted-foreground">Live role workspace with agents and workflow health</p>
                </div>
                <Badge variant="success">Live</Badge>
              </div>
              <MetricGrid items={metrics.ceo} />
              <div className="mt-4 grid gap-4 lg:grid-cols-[1.2fr_0.8fr]">
                <ChartCard title="Business growth" description="Revenue, profit, and risk trends.">
                  <ResponsiveContainer width="100%" height={210}>
                    <AreaChart data={monthly}>
                      <XAxis dataKey="month" stroke="#64748b" fontSize={11} />
                      <Tooltip />
                      <Area dataKey="revenue" stroke="#2563eb" fill="#dbeafe" strokeWidth={3} />
                      <Line dataKey="profit" stroke="#7c3aed" strokeWidth={3} dot={false} />
                    </AreaChart>
                  </ResponsiveContainer>
                </ChartCard>
                <Card className="border-slate-200 shadow-none">
                  <CardHeader>
                    <CardTitle>Agent workflow</CardTitle>
                    <CardDescription>Background agents keep operations connected.</CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-2">
                    {agents.slice(0, 4).map((agent) => (
                      <div key={agent.name} className="flex items-center justify-between rounded-lg bg-slate-50 p-2">
                        <span className="text-xs font-bold">{agent.name}</span>
                        <Badge variant={agent.state === "Warning" ? "warning" : "default"}>{agent.state}</Badge>
                      </div>
                    ))}
                  </CardContent>
                </Card>
              </div>
            </div>
          </motion.div>
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-4 py-14 sm:px-6 lg:px-8">
        <SectionHeading title="Everything your business runs on" subtitle="The main modules are connected into one operating system, not scattered tools." />
        <div className="mt-8 grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {features.map((feature) => (
            <Card key={feature.title} className="glass-panel">
              <CardContent className="p-5">
                <div className="flex h-11 w-11 items-center justify-center rounded-lg bg-blue-50 text-blue-700">
                  <feature.icon className="h-5 w-5" />
                </div>
                <h3 className="mt-4 text-lg font-black">{feature.title}</h3>
                <p className="mt-2 text-sm leading-6 text-muted-foreground">{feature.body}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </section>

      <section className="border-y border-slate-200 bg-white/70 px-4 py-14 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-7xl">
          <SectionHeading title="Built for every business" subtitle="Built for every business, from small shops to large enterprises." />
          <div className="mt-8 grid gap-3 sm:grid-cols-2 lg:grid-cols-6">
            {["Startup", "Cafe", "Hotel", "Retail", "Manufacturing", "Enterprise"].map((type) => (
              <div key={type} className="rounded-lg border border-slate-200 bg-white p-5 text-center font-black shadow-panel">{type}</div>
            ))}
          </div>
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-4 py-14 sm:px-6 lg:px-8">
        <SectionHeading title="From signup to operating system" subtitle="A smooth journey from public website to role-based internal workspace." />
        <div className="mt-8 grid gap-3 md:grid-cols-5">
          {workflow.map((step, index) => (
            <Card key={step} className="glass-panel">
              <CardContent className="p-5">
                <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-slate-950 text-sm font-black text-white">{index + 1}</div>
                <p className="mt-4 font-black">{step}</p>
              </CardContent>
            </Card>
          ))}
        </div>
      </section>

      <section className="mx-auto max-w-7xl px-4 pb-16 sm:px-6 lg:px-8">
        <div className="grid gap-4 md:grid-cols-3">
          {[
            ["Free", "$0", "Start with company registration, tasks, and basic reports."],
            ["Business", "$49", "Add finance approvals, teams, dashboards, and agent workflows."],
            ["Enterprise", "Custom", "Advanced security, custom hierarchy, compliance, and integrations."]
          ].map(([plan, price, body]) => (
            <Card key={plan} className={cn("glass-panel", plan === "Business" && "border-blue-300 ring-2 ring-blue-100")}>
              <CardContent className="p-6">
                <p className="font-black">{plan}</p>
                <p className="mt-3 text-4xl font-black">{price}</p>
                <p className="mt-3 text-sm leading-6 text-muted-foreground">{body}</p>
                <Button onClick={() => setPage("auth")} className="mt-5 w-full" variant={plan === "Business" ? "default" : "outline"}>
                  Get Started
                </Button>
              </CardContent>
            </Card>
          ))}
        </div>
      </section>

      <footer className="border-t border-slate-200 bg-white px-4 py-8 sm:px-6 lg:px-8">
        <div className="mx-auto flex max-w-7xl flex-col gap-4 text-sm text-muted-foreground md:flex-row md:items-center md:justify-between">
          <p className="font-semibold text-slate-900">Agentic Enterprise Operating System</p>
          <div className="flex gap-6">
            <span>Contact</span>
            <span>About</span>
            <span>Documentation</span>
          </div>
        </div>
      </footer>
    </main>
  );
}

function KpiDark({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-lg border border-white/10 bg-white/[0.08] p-4">
      <p className="text-xs font-bold uppercase tracking-[0.12em] text-slate-400">{label}</p>
      <p className="mt-1 text-2xl font-black text-white">{value}</p>
    </div>
  );
}

function SectionHeading({ title, subtitle }: { title: string; subtitle: string }) {
  return (
    <div className="max-w-2xl">
      <Badge>Product Platform</Badge>
      <h2 className="mt-3 text-3xl font-black tracking-normal">{title}</h2>
      <p className="mt-3 text-sm leading-6 text-muted-foreground">{subtitle}</p>
    </div>
  );
}

function getRoleCode(role: string) {
  if (roleCodes[role]) return roleCodes[role];
  return role
    .split(" ")
    .filter(Boolean)
    .map((part) => part[0])
    .join("")
    .slice(0, 3)
    .toUpperCase();
}

function getPermissionsForRole(role: string) {
  if (role.includes("CEO") || role.includes("Founder") || role.includes("Owner")) return permissionLibrary.CEO;
  if (role.includes("CFO") || role.includes("Finance")) return permissionLibrary.CFO;
  if (role.includes("HR")) return permissionLibrary.HR;
  if (role.includes("Manager") || role.includes("Lead")) return permissionLibrary.Manager;
  if (role.includes("Intern")) return permissionLibrary.Intern;
  return permissionLibrary.Employee;
}

function roleToWorkspace(role: string) {
  if (role.includes("CFO") || role.includes("Finance")) return "CFO / Finance";
  if (role.includes("HR")) return "HR Manager";
  if (role.includes("Manager") || role.includes("Lead")) return "Department Manager";
  if (role.includes("Employee") || role.includes("Intern") || role.includes("Engineer")) return "Employee";
  return "CEO / Executive";
}

function pageForWorkspace(workspace: string): PageKey {
  if (workspace.includes("CFO") || workspace.includes("Finance")) return "cfo";
  if (workspace.includes("HR")) return "hr";
  if (workspace.includes("Manager")) return "manager";
  if (workspace.includes("Employee")) return "employee";
  return "ceo";
}

type JoinRequest = {
  company: string;
  companyCode: string;
  desiredRole: string;
  department: string;
  reason: string;
  reportingManager: string;
  permissions: string[];
};

// CompanyJoinPage delegated to modular employee-join.tsx

function Sidebar({ page, setPage, workspace, accessStatus }: { page: PageKey; setPage: (page: PageKey) => void; workspace: string; accessStatus: "none" | "pending" | "approved" }) {
  const dashboardForWorkspace = (): PageKey => {
    if (workspace.includes("CFO")) return "cfo";
    if (workspace.includes("HR")) return "hr";
    if (workspace.includes("Manager") && !workspace.includes("HR")) return "manager";
    if (workspace.includes("Employee")) return "employee";
    return "ceo";
  };

  const visibleNavItems = navItems.filter((item) => {
    if (accessStatus === "pending") {
      return ["notifications", "employee"].includes(item.key);
    }
    if (workspace.includes("Employee")) {
      return !["finance", "security", "agents"].includes(item.key);
    }
    if (workspace.includes("HR")) {
      return !["finance"].includes(item.key);
    }
    if (workspace.includes("Manager") && !workspace.includes("HR")) {
      return !["security"].includes(item.key);
    }
    return true;
  });

  return (
    <div className="sticky top-0 flex h-screen flex-col px-4 py-5">
      <div className="flex items-center gap-3 px-2">
        <div className="flex h-11 w-11 items-center justify-center rounded-lg bg-gradient-to-br from-blue-500 to-violet-500 shadow-lg shadow-blue-500/30">
          <Sparkles className="h-5 w-5" />
        </div>
        <div>
          <p className="text-sm font-bold">Agentic Enterprise OS</p>
          <p className="text-xs text-slate-400">Agentic Intelligence Platform</p>
        </div>
      </div>

      <div className="mt-6 rounded-lg border border-white/10 bg-white/[0.04] p-3">
        <p className="text-xs uppercase tracking-[0.18em] text-slate-500">Architecture</p>
        <div className="mt-3 space-y-2 text-sm">
          <FlowMini label="Register business" />
          <FlowMini label="Build hierarchy" />
          <FlowMini label="Run workflows" />
          <FlowMini label="Agent monitoring" />
        </div>
      </div>

      <nav className="mt-5 space-y-1">
        <p className="px-2 pb-2 text-xs uppercase tracking-[0.16em] text-slate-500">Workspaces</p>
        {visibleNavItems.map((item) => (
          <button
            key={item.key}
            onClick={() => setPage(item.key === "ceo" ? dashboardForWorkspace() : item.key)}
            className={cn(
              "flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-left text-sm font-semibold text-slate-300 transition",
              (page === item.key || (item.key === "ceo" && ["ceo", "cfo", "hr", "manager", "employee"].includes(page))) ? "bg-white text-slate-950 shadow-lg shadow-black/10" : "hover:bg-white/10 hover:text-white"
            )}
          >
            <item.icon className="h-4 w-4" />
            {item.label}
          </button>
        ))}
      </nav>

      <div className="mt-auto space-y-1">
        <p className="px-2 pb-2 text-xs uppercase tracking-[0.16em] text-slate-500">System</p>
        {utilityItems.map((item) => (
          <button
            key={item.key}
            onClick={() => setPage(item.key)}
            className={cn(
              "flex w-full items-center gap-3 rounded-lg px-3 py-2.5 text-left text-sm font-semibold text-slate-300 transition",
              page === item.key ? "bg-white text-slate-950" : "hover:bg-white/10 hover:text-white"
            )}
          >
            <item.icon className="h-4 w-4" />
            {item.label}
          </button>
        ))}
      </div>
    </div>
  );
}

function FlowMini({ label }: { label: string }) {
  return (
    <div className="flex items-center gap-2 text-slate-300">
      <CircleDot className="h-3.5 w-3.5 text-blue-400" />
      <span>{label}</span>
    </div>
  );
}

function Topbar({
  workspace,
  setWorkspace,
  setPage,
  accessStatus,
  currentUser
}: {
  workspace: string;
  setWorkspace: (workspace: string) => void;
  setPage: (page: PageKey) => void;
  accessStatus: "none" | "pending" | "approved";
  currentUser: any;
}) {
  const routeWorkspace = (role: string) => {
    setWorkspace(role);
    if (role.includes("CFO")) setPage("cfo");
    else if (role.includes("HR")) setPage("hr");
    else if (role.includes("Manager") && !role.includes("HR")) setPage("manager");
    else if (role.includes("Employee")) setPage("employee");
    else setPage("ceo");
  };

  const getInitials = (name: string) => {
    if (!name) return "OS";
    return name.split(" ").map(w => w[0]).join("").toUpperCase().slice(0, 2);
  };

  return (
    <header className="sticky top-0 z-20 border-b border-slate-200/70 bg-white/80 px-4 py-3 backdrop-blur-xl sm:px-6 lg:px-8">
      <div className="flex items-center gap-3">
        <Button variant="outline" size="icon" className="lg:hidden">
          <Menu className="h-4 w-4" />
        </Button>
        <div className="relative hidden flex-1 md:block">
          <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <Input className="h-11 rounded-lg border-slate-200 bg-slate-50 pl-10" placeholder="Search dashboards, agents, reports, people..." />
        </div>
        {currentUser && (
          <div className="text-xs font-semibold text-slate-600 mr-2 hidden md:block">
            Logged in: <span className="font-bold text-slate-900">{currentUser.full_name}</span> ({currentUser.employee_id || "No ID"})
          </div>
        )}
        <div className="hidden items-center gap-2 rounded-lg border border-slate-200 bg-white px-3 py-2 text-sm font-semibold text-slate-700 sm:flex">
          <span className={cn("h-2 w-2 rounded-full", accessStatus === "pending" ? "bg-amber-500" : "bg-emerald-500")} />
          {accessStatus === "pending" ? "Limited Access" : "Workspace"}
          <select disabled={accessStatus === "pending"} value={workspace} onChange={(event) => routeWorkspace(event.target.value)} className="bg-transparent text-slate-950 outline-none disabled:text-slate-400">
            {roles.map((role) => (
              <option key={role}>{role}</option>
            ))}
          </select>
        </div>
        <Button variant="outline" size="icon">
          <Bell className="h-4 w-4" />
        </Button>
        <Avatar>
          {currentUser?.profile_photo ? (
            <img src={currentUser.profile_photo} alt={currentUser.full_name} className="h-full w-full object-cover rounded-full" />
          ) : (
            <AvatarFallback>{getInitials(currentUser?.full_name)}</AvatarFallback>
          )}
        </Avatar>
      </div>
    </header>
  );
}

function Hero({
  header,
  page,
  setPage
}: {
  header: { eyebrow: string; title: string; subtitle: string };
  page: PageKey;
  setPage: (page: PageKey) => void;
}) {
  return (
    <section className="dark-panel overflow-hidden rounded-lg border border-white/10 p-5 text-white shadow-glass lg:p-6">
      <div className="grid gap-5 lg:grid-cols-[1fr_360px]">
        <div>
          <Badge className="border-white/10 bg-white/10 text-blue-100">{header.eyebrow}</Badge>
          <h1 className="mt-4 text-3xl font-black tracking-normal sm:text-4xl">{header.title}</h1>
          <p className="mt-3 max-w-3xl text-sm leading-6 text-slate-300 sm:text-base">{header.subtitle}</p>
          <div className="mt-5 flex flex-wrap gap-2">
            <Button onClick={() => setPage("ai")} className="bg-white text-slate-950 hover:bg-blue-50">
              <Sparkles className="h-4 w-4" />
              Ask AI
            </Button>
            <Button onClick={() => setPage("agents")} variant="outline" className="border-white/15 bg-white/10 text-white hover:bg-white/15">
              <Command className="h-4 w-4" />
              View Agents
            </Button>
          </div>
        </div>
        <div className="grid grid-cols-2 gap-3">
          {dataSources.slice(0, 4).map((source) => (
            <div key={source.name} className="rounded-lg border border-white/10 bg-white/[0.07] p-3 backdrop-blur">
              <source.icon className="h-5 w-5 text-blue-200" />
              <p className="mt-3 text-sm font-bold">{source.name}</p>
              <p className="mt-1 text-xs text-slate-400">{source.count} - {source.status}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

function PageContent({
  page,
  setPage,
  accessStatus,
  setAccessStatus,
  joinRequest,
  setJoinRequest,
  setWorkspace,
  currentUser,
  setCurrentUser
}: {
  page: PageKey;
  setPage: (page: PageKey) => void;
  accessStatus: "none" | "pending" | "approved";
  setAccessStatus: (status: "none" | "pending" | "approved") => void;
  joinRequest: JoinRequest;
  setJoinRequest: Dispatch<SetStateAction<JoinRequest>>;
  setWorkspace: (workspace: string) => void;
  currentUser: any;
  setCurrentUser: (user: any) => void;
}) {
  const token = typeof window !== "undefined" ? window.localStorage.getItem("enterprise_os_token") || "" : "";
  const companyId = currentUser?.company_id || 1;

  if (page === "landing") return null;
  if (page === "auth") return null;
  if (page === "pending") return <PendingAccess joinRequest={joinRequest} setPage={setPage} />;
  if (page === "setup") return <OwnerSignup setPage={setPage} setAccessStatus={setAccessStatus} setWorkspace={setWorkspace} setCurrentUser={setCurrentUser} />;
  if (page === "org") return <OrganizationBuilderPage setPage={setPage} />;
  if (page === "tasks") return <TaskManagementPage />;
  if (page === "finance") return <FinanceOpsPage />;
  if (page === "uploads") return <UploadsPage />;
  if (page === "reports") return <ReportsPage />;
  if (page === "security") return <SecurityPage token={token} companyId={companyId} />;
  if (page === "notifications") return <NotificationsPage />;
  if (page === "ai") return <AICommandCenter token={token} companyId={companyId} currentUser={currentUser} />;
  if (page === "workflows") return <WorkflowsPage token={token} companyId={companyId} currentUser={currentUser} />;
  if (page === "agents") return <AgentMonitoring token={token} companyId={companyId} currentUser={currentUser} />;
  if (page === "cfo") return <FinanceDashboard />;
  if (page === "hr") return <HRDashboard joinRequest={joinRequest} setJoinRequest={setJoinRequest} setAccessStatus={setAccessStatus} setWorkspace={setWorkspace} setPage={setPage} accessStatus={accessStatus} currentUser={currentUser} />;
  if (page === "manager") return <ManagerDashboard />;
  if (page === "employee") return <EmployeeDashboard />;
  return <ExecutiveDashboard />;
}

function MetricGrid({ items }: { items: typeof metrics.ceo }) {
  return (
    <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
      {items.map((item, index) => (
        <motion.div key={item.label} initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: index * 0.04 }}>
          <Card className="glass-panel">
            <CardContent className="p-4">
              <div className="flex items-start justify-between">
                <div>
                  <p className="text-sm font-semibold text-muted-foreground">{item.label}</p>
                  <p className="mt-2 text-2xl font-black">{item.value}</p>
                  <p className="mt-1 text-xs font-bold text-emerald-600">{item.delta}</p>
                </div>
                <div className="rounded-lg bg-blue-50 p-2 text-blue-700">
                  <item.icon className="h-5 w-5" />
                </div>
              </div>
            </CardContent>
          </Card>
        </motion.div>
      ))}
    </div>
  );
}

function BusinessOSOverview() {
  return (
    <div className="grid gap-5 xl:grid-cols-[0.85fr_1.15fr]">
      <Card className="glass-panel overflow-hidden">
        <CardHeader>
          <Badge className="w-fit" variant="secondary">{companyProfile.type}</Badge>
          <CardTitle className="text-2xl">{companyProfile.name}</CardTitle>
          <CardDescription>
            {companyProfile.city}, {companyProfile.country} - {companyProfile.industry}
          </CardDescription>
        </CardHeader>
        <CardContent className="grid gap-3 sm:grid-cols-2">
          {[
            ["First role", companyProfile.ownerRole],
            ["Employees", companyProfile.employees],
            ["Departments", companyProfile.departments],
            ["Working hours", companyProfile.workingHours],
            ["Salary cycle", companyProfile.salaryCycle],
            ["Business fit", "Startup to enterprise"]
          ].map(([label, value]) => (
            <div key={label} className="rounded-lg border border-slate-200 bg-white p-3">
              <p className="text-xs font-bold uppercase tracking-[0.12em] text-slate-400">{label}</p>
              <p className="mt-1 text-sm font-black text-slate-900">{value}</p>
            </div>
          ))}
        </CardContent>
      </Card>
      <Card className="glass-panel">
        <CardHeader className="flex-row items-start justify-between gap-4">
          <div>
            <CardTitle>Operating System Modules</CardTitle>
            <CardDescription>Registration, hierarchy, workflows, finance, reports, security, and agents are connected.</CardDescription>
          </div>
          <Badge variant="success">8 live</Badge>
        </CardHeader>
        <CardContent className="grid gap-3 md:grid-cols-2">
          {operatingModules.map((module) => (
            <div key={module.module} className="rounded-lg border border-slate-200 bg-white p-3">
              <div className="mb-2 flex items-center justify-between gap-3">
                <p className="text-sm font-black">{module.module}</p>
                <Badge variant={module.status === "Review" ? "warning" : "default"}>{module.status}</Badge>
              </div>
              <p className="text-xs text-muted-foreground">{module.owner}</p>
              <Progress className="mt-3" value={module.health} />
            </div>
          ))}
        </CardContent>
      </Card>
    </div>
  );
}

function ExecutiveDashboard() {
  return (
    <div className="space-y-5">
      <BusinessOSOverview />
      <MetricGrid items={metrics.ceo} />
      <div className="grid gap-5 xl:grid-cols-[1.4fr_0.8fr]">
        <ChartCard title="Revenue and profit trend" description="Agent-validated executive operating view.">
          <ResponsiveContainer width="100%" height={300}>
            <AreaChart data={monthly}>
              <defs>
                <linearGradient id="revenue" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="5%" stopColor="#2563eb" stopOpacity={0.35} />
                  <stop offset="95%" stopColor="#2563eb" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis dataKey="month" stroke="#64748b" fontSize={12} />
              <YAxis stroke="#64748b" fontSize={12} />
              <Tooltip />
              <Area type="monotone" dataKey="revenue" stroke="#2563eb" fill="url(#revenue)" strokeWidth={3} />
              <Line type="monotone" dataKey="profit" stroke="#7c3aed" strokeWidth={3} dot={false} />
            </AreaChart>
          </ResponsiveContainer>
        </ChartCard>
        <Recommendations />
      </div>
      <ArchitectureStrip />
      <DataTable title="Strategic Risk Register" rows={riskRegister} />
    </div>
  );
}

function FinanceDashboard() {
  return (
    <div className="space-y-5">
      <MetricGrid items={metrics.cfo} />
      <div className="grid gap-5 xl:grid-cols-2">
        <ChartCard title="Expense analysis" description="Budget variance and controllable spend.">
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={monthly}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis dataKey="month" stroke="#64748b" fontSize={12} />
              <YAxis stroke="#64748b" fontSize={12} />
              <Tooltip />
              <Bar dataKey="expenses" fill="#2563eb" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>
        <ChartCard title="Cash flow forecast" description="Revenue, cost, and profit trajectory.">
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={monthly}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis dataKey="month" stroke="#64748b" fontSize={12} />
              <YAxis stroke="#64748b" fontSize={12} />
              <Tooltip />
              <Line dataKey="revenue" stroke="#2563eb" strokeWidth={3} />
              <Line dataKey="expenses" stroke="#f59e0b" strokeWidth={3} />
            </LineChart>
          </ResponsiveContainer>
        </ChartCard>
      </div>
      <DataTable title="Financial Risk Signals" rows={riskRegister.filter((risk) => ["Finance", "Sales"].includes(risk.owner))} />
    </div>
  );
}

// PendingAccessPage delegated to modular pending-access.tsx

function HRDashboard({
  joinRequest,
  setJoinRequest,
  setAccessStatus,
  setWorkspace,
  setPage,
  accessStatus,
  currentUser
}: {
  joinRequest: JoinRequest;
  setJoinRequest: Dispatch<SetStateAction<JoinRequest>>;
  setAccessStatus: (status: "none" | "pending" | "approved") => void;
  setWorkspace: (workspace: string) => void;
  setPage: (page: PageKey) => void;
  accessStatus: "none" | "pending" | "approved";
  currentUser: any;
}) {
  const hiring = [
    { name: "Applied", value: 420 },
    { name: "Screen", value: 128 },
    { name: "Interview", value: 46 },
    { name: "Offer", value: 11 }
  ];

  const [requestsList, setRequestsList] = useState<any[]>([]);
  const [selectedReq, setSelectedReq] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  // Modification forms
  const [roleName, setRoleName] = useState("");
  const [deptName, setDeptName] = useState("Technology");
  const [mgrId, setMgrId] = useState("");

  const loadRequests = async () => {
    const token = window.localStorage.getItem("enterprise_os_token");
    if (token && currentUser?.company_id) {
      try {
        const res = await listJoinRequestsApi(token, currentUser.company_id);
        setRequestsList(res);
        if (res.length > 0) {
          const pending = res.find((r: any) => r.status === "pending") || res[0];
          setSelectedReq(pending);
          setRoleName(pending.desired_role);
          setDeptName(pending.department);
          setMgrId(pending.reports_to ? String(pending.reports_to) : "");
        }
      } catch (err) {
        console.error("Failed to load requests:", err);
      }
    }
  };

  useEffect(() => {
    loadRequests();
  }, [currentUser]);

  const selectRequest = (req: any) => {
    setSelectedReq(req);
    setRoleName(req.desired_role);
    setDeptName(req.department);
    setMgrId(req.reports_to ? String(req.reports_to) : "");
  };

  const handleReview = async (status: "approved" | "rejected") => {
    if (!selectedReq) return;
    const token = window.localStorage.getItem("enterprise_os_token");
    if (!token || !currentUser) return;
    setLoading(true);
    try {
      await reviewJoinRequestApi(token, selectedReq.request_id, {
        reviewed_by: currentUser.user_id,
        status: status,
        role_name: roleName,
        department_name: deptName,
        reports_to: mgrId ? parseInt(mgrId) : null
      });
      alert(`Request has been successfully ${status}!`);
      await loadRequests();
    } catch (err) {
      alert(err instanceof Error ? err.message : "Failed to review request.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-5">
      <Card className="glass-panel">
        <CardHeader>
          <div className="flex items-center justify-between">
            <div>
              <Badge className="mb-3 w-fit" variant="success">Access Approval System</Badge>
              <CardTitle>Company Join + Role Approval Queue</CardTitle>
              <CardDescription>Review employee credentials, assign departments, and approve active workspaces.</CardDescription>
            </div>
            <Button onClick={loadRequests} variant="outline" size="sm">Refresh List</Button>
          </div>
        </CardHeader>
        <CardContent className="grid gap-5 xl:grid-cols-[1.15fr_0.85fr]">
          <div className="space-y-4">
            <h3 className="font-black text-sm text-slate-800">Incoming Requests Queue</h3>
            <div className="border rounded-lg overflow-hidden bg-white max-h-96 overflow-y-auto">
              <table className="w-full text-left text-xs">
                <thead className="bg-slate-50 uppercase font-black text-slate-500 border-b">
                  <tr>
                    <th className="p-3">Employee Name</th>
                    <th className="p-3">Email Address</th>
                    <th className="p-3">Requested Role</th>
                    <th className="p-3">Department</th>
                    <th className="p-3">Status</th>
                  </tr>
                </thead>
                <tbody>
                  {requestsList.map((req) => (
                    <tr
                      key={req.request_id}
                      onClick={() => selectRequest(req)}
                      className={cn(
                        "border-b hover:bg-slate-50 cursor-pointer transition",
                        selectedReq?.request_id === req.request_id && "bg-blue-50/50"
                      )}
                    >
                      <td className="p-3 font-bold">{req.full_name}</td>
                      <td className="p-3 text-slate-500">{req.email}</td>
                      <td className="p-3 font-semibold">{req.desired_role}</td>
                      <td className="p-3">{req.department}</td>
                      <td className="p-3">
                        <Badge variant={req.status === "pending" ? "warning" : req.status === "approved" ? "success" : "danger"}>
                          {req.status}
                        </Badge>
                      </td>
                    </tr>
                  ))}
                  {requestsList.length === 0 && (
                    <tr>
                      <td colSpan={5} className="p-8 text-center text-slate-400 font-semibold">No join requests found for this company.</td>
                    </tr>
                  )}
                </tbody>
              </table>
            </div>
          </div>

          {selectedReq ? (
            <div className="space-y-3 border-l pl-5">
              <div className="rounded-lg border border-slate-200 bg-white p-4">
                <p className="text-xs font-bold text-slate-400 uppercase">Selected Request</p>
                <p className="font-black text-base text-slate-900 mt-1">{selectedReq.full_name}</p>
                <p className="text-xs text-slate-500">{selectedReq.email}</p>
                {selectedReq.reason && (
                  <p className="text-xs italic bg-slate-50 p-2 border rounded mt-2 text-slate-600">"{selectedReq.reason}"</p>
                )}
              </div>

              <div className="rounded-lg border border-slate-200 bg-white p-4">
                <p className="font-black text-xs">Confirm / Modify Role Name</p>
                <Input className="mt-2 h-9 text-xs" value={roleName} onChange={(e) => setRoleName(e.target.value)} />
              </div>

              <div className="rounded-lg border border-slate-200 bg-white p-4">
                <p className="font-black text-xs">Department Assignment</p>
                <select
                  value={deptName}
                  onChange={(event) => setDeptName(event.target.value)}
                  className="mt-2 h-9 w-full rounded-lg border border-input bg-white px-3 text-xs"
                >
                  {departments.map((d) => (
                    <option key={d} value={d}>{d}</option>
                  ))}
                </select>
              </div>

              <div className="rounded-lg border border-slate-200 bg-white p-4">
                <p className="font-black text-xs">Reporting Manager ID</p>
                <Input className="mt-2 h-9 text-xs" value={mgrId} onChange={(event) => setMgrId(event.target.value)} placeholder="e.g. 1" />
              </div>

              {selectedReq.status === "pending" ? (
                <div className="grid grid-cols-2 gap-2 pt-2">
                  <Button onClick={() => handleReview("approved")} disabled={loading} className="w-full">
                    Approve
                  </Button>
                  <Button variant="outline" onClick={() => handleReview("rejected")} disabled={loading} className="w-full text-red-600 hover:bg-red-50">
                    Reject
                  </Button>
                </div>
              ) : (
                <p className="text-xs text-center font-bold text-slate-400 pt-2">This request has already been {selectedReq.status}.</p>
              )}
            </div>
          ) : (
            <div className="flex h-full items-center justify-center border-l p-8 text-center text-slate-400">
              Select an access request from the table to review and approve details.
            </div>
          )}
        </CardContent>
      </Card>
      <MetricGrid items={metrics.hr} />
      <div className="grid gap-5 xl:grid-cols-2">
        <ChartCard title="Attendance mix" description="Workforce presence across the operating week.">
          <ResponsiveContainer width="100%" height={280}>
            <PieChart>
              <Pie data={[{ name: "Present", value: 62 }, { name: "Remote", value: 24 }, { name: "Leave", value: 10 }, { name: "Absent", value: 4 }]} dataKey="value" innerRadius={72} outerRadius={108} paddingAngle={4}>
                {["#2563eb", "#7c3aed", "#10b981", "#f59e0b"].map((color) => <Cell key={color} fill={color} />)}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </ChartCard>
        <ChartCard title="Hiring pipeline" description="Candidate flow by stage.">
          <ResponsiveContainer width="100%" height={280}>
            <BarChart data={hiring}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis dataKey="name" stroke="#64748b" fontSize={12} />
              <Tooltip />
              <Bar dataKey="value" fill="#7c3aed" radius={[8, 8, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>
      </div>
      <DataTable title="Employee Overview" rows={[
        { employee: "Maya Chen", department: "Finance", role: "Senior Analyst", status: "Active", performance: "97%" },
        { employee: "Jon Bell", department: "Sales", role: "Account Executive", status: "Active", performance: "91%" },
        { employee: "Priya Shah", department: "HR", role: "People Partner", status: "Active", performance: "94%" },
        { employee: "Jon Moore", department: "Engineering", role: "Lead Engineer", status: "Leave", performance: "88%" }
      ]} />
    </div>
  );
}

function ManagerDashboard() {
  return (
    <div className="space-y-5">
      <MetricGrid items={metrics.manager} />
      <div className="grid gap-5 xl:grid-cols-[1.25fr_0.75fr]">
        <DataTable title="Team Task Board" rows={tasks} />
        <Card className="glass-panel">
          <CardHeader>
            <CardTitle>Delivery Health</CardTitle>
            <CardDescription>Task status, blockers, and team load.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {[
              ["Done", 58],
              ["In Progress", 34],
              ["Blocked", 8]
            ].map(([label, value]) => (
              <div key={label as string}>
                <div className="mb-2 flex justify-between text-sm font-semibold">
                  <span>{label}</span>
                  <span>{value}%</span>
                </div>
                <Progress value={value as number} />
              </div>
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

function EmployeeDashboard() {
  return (
    <div className="space-y-5">
      <MetricGrid items={metrics.employee} />
      <div className="grid gap-5 xl:grid-cols-[1.15fr_0.85fr]">
        <DataTable title="My Tasks" rows={tasks.slice(0, 4)} />
        <Card className="glass-panel">
          <CardHeader>
            <CardTitle>Calendar</CardTitle>
            <CardDescription>Workflows personalized for employee view.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            {["Mon - Forecast review", "Wed - Security training", "Thu - Manager 1:1", "Fri - Payslip available"].map((item) => (
              <div key={item} className="rounded-lg border border-slate-200 bg-white p-3 text-sm font-semibold">{item}</div>
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

function ReportsPage() {
  return (
    <div className="space-y-5">
      <div className="grid gap-4 md:grid-cols-3">
        <Kpi label="AI Reports" value="18" note="+4 this week" />
        <Kpi label="Scheduled Exports" value="7" note="Weekly cadence" />
        <Kpi label="Action Plans" value="12" note="Active" />
      </div>
      <div className="grid gap-5 xl:grid-cols-[1.25fr_0.75fr]">
        <ChartCard title="Operating report" description="Generated from validated business intelligence agents.">
          <ResponsiveContainer width="100%" height={300}>
            <AreaChart data={monthly}>
              <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
              <XAxis dataKey="month" stroke="#64748b" fontSize={12} />
              <Tooltip />
              <Area dataKey="revenue" stroke="#2563eb" fill="#dbeafe" strokeWidth={3} />
              <Area dataKey="expenses" stroke="#f59e0b" fill="#fef3c7" strokeWidth={3} />
            </AreaChart>
          </ResponsiveContainer>
        </ChartCard>
        <Card className="glass-panel">
          <CardHeader>
            <CardTitle>Report Panel</CardTitle>
            <CardDescription>Export, annotate, and share board-ready outputs.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            {["Executive board report", "Finance variance report", "HR attrition analysis", "Security compliance pack"].map((report) => (
              <div key={report} className="flex items-center justify-between rounded-lg border border-slate-200 bg-white p-3">
                <span className="text-sm font-semibold">{report}</span>
                <Button size="sm" variant="outline"><Download className="h-4 w-4" /></Button>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}



function NotificationsPage() {
  return (
    <div className="grid gap-5 xl:grid-cols-[0.8fr_1.2fr]">
      <Card className="glass-panel">
        <CardHeader>
          <CardTitle>Alert Routing</CardTitle>
          <CardDescription>Advanced agent monitors events and routes escalation.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          {["Risk anomalies", "Security events", "Payroll windows", "Forecast changes"].map((rule, index) => (
            <div key={rule} className="rounded-lg border border-slate-200 bg-white p-4">
              <div className="flex justify-between text-sm font-bold">
                <span>{rule}</span>
                <Badge variant={index === 0 ? "warning" : "default"}>{index === 0 ? "Priority" : "Active"}</Badge>
              </div>
              <Progress className="mt-3" value={[78, 92, 64, 84][index]} />
            </div>
          ))}
        </CardContent>
      </Card>
      <Card className="glass-panel">
        <CardHeader>
          <CardTitle>Notification Center</CardTitle>
          <CardDescription>Operational signal feed with AI-prioritized status.</CardDescription>
        </CardHeader>
        <CardContent className="space-y-3">
          {alerts.map((alert) => (
            <div key={alert.title} className="flex items-center gap-4 rounded-lg border border-slate-200 bg-white p-4">
              <div className="rounded-lg bg-blue-50 p-3 text-blue-700"><Bell className="h-5 w-5" /></div>
              <div className="min-w-0 flex-1">
                <p className="font-bold">{alert.title}</p>
                <p className="text-sm text-muted-foreground">{alert.source} - {alert.time} ago</p>
              </div>
              <Badge variant={alert.level === "High" ? "danger" : alert.level === "Medium" ? "warning" : "default"}>{alert.level}</Badge>
            </div>
          ))}
        </CardContent>
      </Card>
    </div>
  );
}



function AuthenticationPage({
  setPage,
  setAccessStatus,
  setWorkspace,
  setCurrentUser
}: {
  setPage: (page: PageKey) => void;
  setAccessStatus: (status: "none" | "pending" | "approved") => void;
  setWorkspace: Dispatch<SetStateAction<string>>;
  setCurrentUser?: (user: any) => void;
}) {
  const [authState, setAuthState] = useState<"idle" | "loading" | "success" | "error">("idle");
  const [authMessage, setAuthMessage] = useState("Use seeded demo users, for example maya@greengalaxy.example or rohan@greengalaxy.example.");

  const onLoginSuccess = (session: any) => {
    const workspaceName = roleToWorkspace(session.workspace);
    window.localStorage.setItem("enterprise_os_token", session.token);
    if (setCurrentUser) {
      setCurrentUser(session.user);
    }
    setWorkspace(workspaceName);
    setAccessStatus(session.status === "active" ? "approved" : "pending");
    const dashboardPage = pageForWorkspace(workspaceName);
    setPage(session.status === "active" ? dashboardPage : "pending");
    window.history.pushState(null, "", `/dashboard/${dashboardPage}`);
    setAuthState("success");
    setAuthMessage(`Signed in as ${session.user.full_name}.`);
  };

  const onSocialLoginSuccess = (session: any, provider: string) => {
    window.localStorage.setItem("enterprise_os_token", session.token);
    if (setCurrentUser) {
      setCurrentUser(session.user);
    }
    setAuthState("success");
    setAuthMessage(`SSO success via ${provider}.`);
    if (session.status === "pending") {
      setAccessStatus("none");
      setPage("join");
    } else {
      const workspaceName = roleToWorkspace(session.workspace);
      setWorkspace(workspaceName);
      setAccessStatus("approved");
      const dashboardPage = pageForWorkspace(workspaceName);
      setPage(dashboardPage);
    }
  };

  const onStatusChange = (type: "idle" | "loading" | "success" | "error", message: string) => {
    setAuthState(type);
    setAuthMessage(message);
  };

  return (
    <main className="min-h-screen bg-[#f6f8fc] p-4 text-slate-950 sm:p-6 lg:p-8">
    <div className="mx-auto grid min-h-[calc(100vh-4rem)] max-w-7xl gap-5 xl:grid-cols-[1fr_0.9fr]">
      <Card className="dark-panel border-slate-900 p-2 text-white shadow-glass">
        <CardContent className="flex min-h-[560px] flex-col justify-between p-6">
          <div>
            <Button onClick={() => setPage("landing")} variant="outline" className="mb-8 border-white/15 bg-white/10 text-white hover:bg-white/15">
              Back to site
            </Button>
            <Badge className="bg-white/10 text-blue-100">Secure Access</Badge>
            <h2 className="mt-5 text-4xl font-black">One identity layer for the enterprise OS.</h2>
            <p className="mt-4 max-w-xl text-slate-300">Authentication, authorization, organization hierarchy, and data access control sit before every agent and workspace.</p>
          </div>
          <div className="grid gap-3 sm:grid-cols-3">
            {["SSO", "MFA", "RBAC"].map((label) => <div key={label} className="rounded-lg border border-white/10 bg-white/[0.06] p-4 font-bold text-center">{label}</div>)}
          </div>
        </CardContent>
      </Card>
      <Card className="glass-panel">
        <CardHeader>
          <CardTitle>Welcome back</CardTitle>
          <CardDescription>Login, signup, and password recovery flows.</CardDescription>
        </CardHeader>
        <CardContent>
          <Tabs defaultValue="login">
            <TabsList className="grid w-full grid-cols-3">
              <TabsTrigger value="login">Login</TabsTrigger>
              <TabsTrigger value="signup">Signup</TabsTrigger>
              <TabsTrigger value="forgot">Reset</TabsTrigger>
            </TabsList>
            
            <TabsContent value="login" className="space-y-4 pt-4">
              <LoginPage
                onLoginSuccess={onLoginSuccess}
                onSocialLoginSuccess={onSocialLoginSuccess}
                onStatusChange={onStatusChange}
                loading={authState === "loading"}
                setLoading={(load) => setAuthState(load ? "loading" : "idle")}
              />
              <p className={`text-xs leading-5 text-center mt-2 ${authState === "error" ? "text-red-600" : authState === "success" ? "text-emerald-700" : "text-muted-foreground"}`}>{authMessage}</p>
            </TabsContent>

            <TabsContent value="signup" className="space-y-4 pt-4">
              <p className="text-sm font-semibold text-slate-600 text-center">
                How would you like to set up your access to Enterprise OS?
              </p>
              
              <div className="grid gap-3 pt-2">
                <button
                  onClick={() => setPage("setup")}
                  className="flex flex-col items-center justify-center rounded-lg border border-slate-200 bg-white p-5 hover:border-blue-500 hover:bg-blue-50/20 transition text-center shadow-sm"
                >
                  <div className="flex h-11 w-11 items-center justify-center rounded-lg bg-blue-50 text-blue-700 mb-3">
                    <Sparkles className="h-5 w-5" />
                  </div>
                  <span className="font-black text-slate-900 text-base">Register a New Company</span>
                  <span className="text-xs text-muted-foreground mt-1">Founder, CEO, or workspace owner registration</span>
                </button>

                <button
                  onClick={() => { setAccessStatus("none"); setPage("join"); }}
                  className="flex flex-col items-center justify-center rounded-lg border border-slate-200 bg-white p-5 hover:border-violet-500 hover:bg-violet-50/20 transition text-center shadow-sm"
                >
                  <div className="flex h-11 w-11 items-center justify-center rounded-lg bg-violet-50 text-violet-700 mb-3">
                    <UserPlus className="h-5 w-5" />
                  </div>
                  <span className="font-black text-slate-900 text-base">Join an Existing Company</span>
                  <span className="text-xs text-muted-foreground mt-1">Submit request to join a registered company workspace</span>
                </button>
              </div>
            </TabsContent>

            <TabsContent value="forgot" className="space-y-4 pt-4">
              <ForgotPassword
                onStatusChange={onStatusChange}
                setLoading={(load) => setAuthState(load ? "loading" : "idle")}
              />
              <p className={`text-xs leading-5 text-center ${authState === "error" ? "text-red-600" : "text-muted-foreground"}`}>{authMessage}</p>
            </TabsContent>
          </Tabs>
        </CardContent>
      </Card>
    </div>
    </main>
  );
}

function OrganizationBuilderPage({ setPage }: { setPage: (page: PageKey) => void }) {
  return (
    <div className="grid gap-5 xl:grid-cols-[1fr_1fr]">
      <DataTable title="Enterprise Role Hierarchy" description="CEO to employee hierarchy with role-based access boundaries." rows={hierarchyEnterprise} />
      <DataTable title="Cafe / Small Business Hierarchy" description="Example custom structure for cafes, shops, hotels, and workshops." rows={hierarchyCafe} />
      <Card className="glass-panel xl:col-span-2">
        <CardHeader>
          <CardTitle>Role-Based Login Routing</CardTitle>
          <CardDescription>After login, the system detects the role and opens the correct workspace.</CardDescription>
        </CardHeader>
        <CardContent className="grid gap-3 md:grid-cols-3 xl:grid-cols-6">
          {roles.map((role) => (
            <div key={role} className="rounded-lg border border-slate-200 bg-white p-4">
              <p className="font-black">{role}</p>
              <p className="mt-2 text-xs leading-5 text-muted-foreground">
                {role.includes("CFO") ? "Finance access" : role.includes("HR") ? "People access" : role.includes("Employee") ? "Personal workspace" : role.includes("Manager") ? "Team access" : "Full company access"}
              </p>
            </div>
          ))}
        </CardContent>
      </Card>
      <Card className="glass-panel xl:col-span-2">
        <CardContent className="flex flex-col gap-4 p-5 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <p className="font-black">Role-based routing configured</p>
            <p className="text-sm text-muted-foreground">The next login detects company, role, department, permissions, and reporting hierarchy.</p>
          </div>
          <Button onClick={() => setPage("ceo")}>
            Enter Workspace Dashboard
          </Button>
        </CardContent>
      </Card>
    </div>
  );
}

function TaskManagementPage() {
  return (
    <div className="space-y-5">
      <div className="grid gap-4 md:grid-cols-5">
        {taskWorkflow.map((step, index) => (
          <Card key={step.step} className="glass-panel">
            <CardContent className="p-4">
              <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-blue-50 text-sm font-black text-blue-700">{index + 1}</div>
              <p className="mt-3 font-black">{step.step}</p>
              <p className="mt-1 text-sm text-muted-foreground">{step.owner}</p>
              <Badge className="mt-3" variant={index === 4 ? "success" : "default"}>{step.state}</Badge>
            </CardContent>
          </Card>
        ))}
      </div>
      <div className="grid gap-5 xl:grid-cols-[1.2fr_0.8fr]">
        <DataTable title="Assigned Work" description="Tasks move through assignment, acceptance, progress, review, completion, and approval." rows={tasks} />
        <Card className="glass-panel">
          <CardHeader>
            <CardTitle>Workflow Notifications</CardTitle>
            <CardDescription>Task Agent notifies managers when work is completed or blocked.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            {alerts.filter((alert) => alert.source.includes("Task") || alert.source.includes("Risk")).map((alert) => (
              <div key={alert.title} className="rounded-lg border border-slate-200 bg-white p-4">
                <p className="font-bold">{alert.title}</p>
                <p className="mt-1 text-sm text-muted-foreground">{alert.source} - {alert.time} ago</p>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

function FinanceOpsPage() {
  return (
    <div className="space-y-5">
      <div className="grid gap-4 md:grid-cols-4">
        <Kpi label="Revenue" value="$12.4M" note="Product + service" />
        <Kpi label="Expenses" value="$7.6M" note="Proof required" />
        <Kpi label="Payroll" value="$1.2M" note="CEO approval" />
        <Kpi label="Pending Proofs" value="38" note="Receipts, bills, PDFs" />
      </div>
      <div className="grid gap-5 xl:grid-cols-[1.25fr_0.75fr]">
        <DataTable title="Finance & Operations Ledger" description="Revenue, expenses, material costs, transport, labor, salary, reimbursements, and proofs." rows={financeRecords} />
        <Card className="glass-panel">
          <CardHeader>
            <CardTitle>Approval Flow</CardTitle>
            <CardDescription>Employee to manager to CFO to CEO.</CardDescription>
          </CardHeader>
          <CardContent className="space-y-3">
            {approvalFlow.map((step, index) => (
              <div key={step.approver} className="rounded-lg border border-slate-200 bg-white p-4">
                <div className="flex items-center justify-between">
                  <p className="font-black">{index + 1}. {step.approver}</p>
                  <Badge variant={step.status === "Active" ? "warning" : step.status === "Done" ? "success" : "outline"}>{step.status}</Badge>
                </div>
                <p className="mt-1 text-sm text-muted-foreground">{step.action} - SLA {step.sla}</p>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

function UploadsPage() {
  return (
    <div className="grid gap-5 xl:grid-cols-[0.78fr_1.22fr]">
      <UploadPanel />
      <DataTable title="Classified Upload Queue" description="Proof uploads are routed to finance, salary, cost, revenue, and task workflows." rows={uploadQueue} />
      <Card className="glass-panel xl:col-span-2">
        <CardHeader>
          <CardTitle>Supported Evidence</CardTitle>
          <CardDescription>Receipts, invoices, bills, PDFs, screenshots, payroll sheets, and reimbursement proofs.</CardDescription>
        </CardHeader>
        <CardContent className="grid gap-3 sm:grid-cols-3 xl:grid-cols-6">
          {["Receipts", "Invoices", "Bills", "PDFs", "Screenshots", "Payroll"].map((item) => (
            <div key={item} className="rounded-lg border border-slate-200 bg-white p-4 text-center font-black">{item}</div>
          ))}
        </CardContent>
      </Card>
    </div>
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

function Recommendations() {
  return (
    <Card className="glass-panel">
      <CardHeader>
        <CardTitle>AI Recommendations</CardTitle>
        <CardDescription>Prioritized by executive decision and recommendation agents.</CardDescription>
      </CardHeader>
      <CardContent className="space-y-3">
        {[
          ["Rebalance pipeline exposure", "Reduce dependency on top strategic accounts."],
          ["Contain cloud variance", "Pause low-priority batch jobs this week."],
          ["Protect engineering capacity", "Launch retention check-ins for risk clusters."]
        ].map(([title, body]) => (
          <div key={title} className="rounded-lg border border-slate-200 bg-white p-4">
            <div className="mb-2 flex items-center gap-2 font-bold"><WandSparkles className="h-4 w-4 text-violet-600" />{title}</div>
            <p className="text-sm leading-6 text-muted-foreground">{body}</p>
          </div>
        ))}
      </CardContent>
    </Card>
  );
}

function ArchitectureStrip() {
  return (
    <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">
      {advancedAgents.map((agent) => (
        <Card key={agent.name} className="glass-panel">
          <CardContent className="flex items-center gap-4 p-4">
            <div className="rounded-lg bg-violet-50 p-3 text-violet-700"><agent.icon className="h-5 w-5" /></div>
            <div>
              <p className="font-black">{agent.name}</p>
              <p className="text-sm text-muted-foreground">{agent.metric}</p>
            </div>
          </CardContent>
        </Card>
      ))}
    </div>
  );
}

function ChartCard({ title, description, children }: { title: string; description: string; children: React.ReactNode }) {
  return (
    <Card className="glass-panel">
      <CardHeader className="flex-row items-start justify-between gap-4">
        <div>
          <CardTitle>{title}</CardTitle>
          <CardDescription>{description}</CardDescription>
        </div>
        <Button size="icon" variant="outline"><MoreHorizontal className="h-4 w-4" /></Button>
      </CardHeader>
      <CardContent>{children}</CardContent>
    </Card>
  );
}

function Kpi({ label, value, note }: { label: string; value: string; note: string }) {
  return (
    <Card className="glass-panel">
      <CardContent className="p-4">
        <p className="text-sm font-semibold text-muted-foreground">{label}</p>
        <p className="mt-2 text-2xl font-black">{value}</p>
        <p className="mt-1 text-xs font-bold text-emerald-600">{note}</p>
      </CardContent>
    </Card>
  );
}

function DataTable({ title, description = "Role-aware table with enterprise dashboard density.", rows }: { title: string; description?: string; rows: Record<string, string | number>[] }) {
  const columns = useMemo(() => (rows[0] ? Object.keys(rows[0]) : []), [rows]);
  return (
    <Card className="glass-panel overflow-hidden">
      <CardHeader className="flex-row items-center justify-between">
        <div>
          <CardTitle>{title}</CardTitle>
          <CardDescription>{description}</CardDescription>
        </div>
        <div className="flex gap-2">
          <Button size="icon" variant="outline"><Filter className="h-4 w-4" /></Button>
          <Button size="icon" variant="outline"><Eye className="h-4 w-4" /></Button>
        </div>
      </CardHeader>
      <CardContent className="p-0">
        <div className="overflow-x-auto">
          <table className="w-full min-w-[640px] text-left text-sm">
            <thead className="border-y bg-slate-50 text-xs uppercase tracking-[0.12em] text-slate-500">
              <tr>{columns.map((column) => <th key={column} className="px-5 py-3 font-black">{column}</th>)}</tr>
            </thead>
            <tbody>
              {rows.map((row, index) => (
                <tr key={index} className="border-b bg-white/70 last:border-0 hover:bg-blue-50/40">
                  {columns.map((column) => (
                    <td key={column} className="px-5 py-4 font-semibold text-slate-700">{row[column]}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </CardContent>
    </Card>
  );
}
