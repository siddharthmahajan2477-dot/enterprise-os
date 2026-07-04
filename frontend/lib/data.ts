import {
  Activity,
  AlertTriangle,
  BarChart3,
  Bell,
  Bot,
  BriefcaseBusiness,
  Building2,
  CalendarDays,
  CheckCircle2,
  Crown,
  Database,
  FileBarChart,
  FileText,
  Fingerprint,
  FolderUp,
  Gauge,
  HardDriveUpload,
  HeartPulse,
  Landmark,
  LineChart,
  LockKeyhole,
  MessageSquareText,
  Network,
  PieChart,
  ReceiptText,
  Route,
  ShieldCheck,
  Sparkles,
  Target,
  TrendingUp,
  UserRound,
  UsersRound,
  WandSparkles
} from "lucide-react";

export type PageKey =
  | "landing"
  | "auth"
  | "join"
  | "pending"
  | "setup"
  | "org"
  | "tasks"
  | "finance"
  | "uploads"
  | "ceo"
  | "cfo"
  | "hr"
  | "manager"
  | "employee"
  | "reports"
  | "security"
  | "notifications"
  | "ai"
  | "workflows"
  | "agents";

export const navItems = [
  { key: "ceo", label: "Dashboard", icon: Crown },
  { key: "tasks", label: "Tasks", icon: CheckCircle2 },
  { key: "finance", label: "Finance", icon: ReceiptText },
  { key: "reports", label: "Reports", icon: FileBarChart },
  { key: "hr", label: "Employees", icon: UsersRound },
  { key: "security", label: "Security", icon: ShieldCheck },
  { key: "notifications", label: "Notifications", icon: Bell },
  { key: "ai", label: "Command Center", icon: Sparkles },
  { key: "workflows", label: "Workflows", icon: Route },
  { key: "agents", label: "Agent Monitoring", icon: Bot },
  { key: "employee", label: "Profile", icon: UserRound },
  { key: "setup", label: "Settings", icon: Building2 }
] satisfies { key: PageKey; label: string; icon: typeof Activity }[];

export const utilityItems = [
  { key: "auth", label: "Authentication", icon: LockKeyhole },
  { key: "setup", label: "Company Registration", icon: Building2 },
  { key: "org", label: "Organization Builder", icon: Route }
] satisfies { key: PageKey; label: string; icon: typeof Activity }[];

export const roles = ["CEO / Executive", "CFO / Finance", "HR Manager", "Sales Manager", "Department Manager", "Employee"];

export const supportedWorkspaces = ["Founder", "Owner", "CEO", "CFO", "CTO", "HR", "Manager", "Team Lead", "Employee", "Intern"];

export const companies = [
  { name: "Northstar Collective", code: "NC", industry: "Manufacturing + Retail", city: "Bengaluru", employees: 540 },
  { name: "Green Galaxy Cafe", code: "GG", industry: "Cafe", city: "Mumbai", employees: 24 },
  { name: "Global Grid", code: "GG01", industry: "Logistics", city: "Delhi", employees: 180 },
  { name: "OpenAI Works", code: "OW", industry: "Technology", city: "Hyderabad", employees: 92 }
];

export const departments = [
  "Executive",
  "HR",
  "Finance",
  "Technology",
  "Product",
  "Design",
  "Sales",
  "Marketing",
  "Operations",
  "Manufacturing",
  "Retail",
  "Cafe",
  "Hotel",
  "Healthcare",
  "Education"
];

export const roleCodes: Record<string, string> = {
  Founder: "FND",
  Owner: "OWN",
  CEO: "CEO",
  CFO: "CFO",
  CTO: "CTO",
  COO: "COO",
  HR: "HR",
  Manager: "MGR",
  "Team Lead": "TL",
  Employee: "EMP",
  Intern: "INT",
  "Software Engineer": "SE",
  "Data Scientist": "DS",
  "AI Engineer": "AIE"
};

export const permissionLibrary = {
  CEO: ["view_all", "manage_company", "approve", "admin", "agent_monitoring"],
  CFO: ["view_finance", "edit_finance", "approve_payouts", "view_reports"],
  HR: ["view_employees", "manage_attendance", "manage_payroll", "approve_leaves", "manage_roles"],
  Manager: ["view_team", "assign_tasks", "approve_work", "manage_deadlines"],
  Employee: ["personal_access_only", "view_own_tasks", "view_own_salary", "view_own_attendance"],
  Intern: ["personal_access_only", "view_own_tasks"]
};

export const accessRequests = [
  { employee: "Aarav Mehta", email: "aarav@northstar.ai", requestedRole: "Employee", department: "Technology", reason: "Joining frontend platform team", status: "Pending" },
  { employee: "Neha Rao", email: "neha@northstar.ai", requestedRole: "Finance Manager", department: "Finance", reason: "Needs approvals for expense workflows", status: "Pending" },
  { employee: "Kabir Singh", email: "kabir@northstar.ai", requestedRole: "Team Lead", department: "Operations", reason: "Leading workshop floor team", status: "Pending" }
];

export const businessTypes = [
  "Startup",
  "IT Company",
  "Cafe",
  "Hotel",
  "Retail",
  "Manufacturing",
  "Workshop",
  "Industry",
  "Healthcare",
  "Education",
  "Logistics",
  "Other / Custom"
];

export const companyProfile = {
  name: "Northstar Collective",
  type: "Manufacturing + Retail",
  industry: "Specialty operations",
  country: "India",
  city: "Bengaluru",
  employees: 540,
  departments: 9,
  workingHours: "09:30 - 18:30",
  salaryCycle: "Monthly, last working day",
  ownerRole: "Founder / Super Admin"
};

export const operatingModules = [
  { module: "Company Registration", owner: "Founder", status: "Configured", health: 94 },
  { module: "Organization Builder", owner: "Super Admin", status: "Live", health: 88 },
  { module: "Role Hierarchy", owner: "CEO", status: "Mapped", health: 91 },
  { module: "Task Management", owner: "Managers", status: "Active", health: 83 },
  { module: "Finance & Operations", owner: "CFO", status: "Review", health: 79 },
  { module: "Reports", owner: "Leadership", status: "Scheduled", health: 92 },
  { module: "Security", owner: "Security Admin", status: "Compliant", health: 97 },
  { module: "Agents", owner: "AI Ops", status: "Monitoring", health: 89 }
];

export const hierarchyEnterprise = [
  { role: "CEO", reportsTo: "Board", access: "Full company access", people: 1 },
  { role: "CFO", reportsTo: "CEO", access: "Finance, approvals, budgets", people: 4 },
  { role: "HR", reportsTo: "CEO", access: "Payroll, attendance, hiring", people: 8 },
  { role: "Manager", reportsTo: "CEO", access: "Team management, operations", people: 23 },
  { role: "Team Lead", reportsTo: "Manager", access: "Task coordination", people: 46 },
  { role: "Employee", reportsTo: "Team Lead", access: "Personal workspace", people: 458 }
];

export const hierarchyCafe = [
  { role: "Owner", reportsTo: "Business", access: "Full access", people: 1 },
  { role: "Manager", reportsTo: "Owner", access: "Shift, stock, cash", people: 2 },
  { role: "Chef", reportsTo: "Manager", access: "Kitchen tasks", people: 5 },
  { role: "Waiter", reportsTo: "Manager", access: "Orders, attendance", people: 12 }
];

export const metrics = {
  ceo: [
    { label: "Revenue", value: "$12.4M", delta: "+12.8%", icon: TrendingUp },
    { label: "Profit", value: "$3.1M", delta: "+8.4%", icon: PieChart },
    { label: "Employees", value: "540", delta: "+24", icon: UsersRound },
    { label: "Risk Score", value: "78", delta: "-6 pts", icon: Gauge }
  ],
  cfo: [
    { label: "Cash Flow", value: "$2.8M", delta: "+5.1%", icon: LineChart },
    { label: "Approvals", value: "$1.4M", delta: "12 waiting", icon: ReceiptText },
    { label: "Budget Variance", value: "$184K", delta: "Over", icon: AlertTriangle },
    { label: "Forecast Confidence", value: "91%", delta: "+4%", icon: Sparkles }
  ],
  hr: [
    { label: "Attendance", value: "94.2%", delta: "+1.3%", icon: CalendarDays },
    { label: "Payroll", value: "Ready", delta: "540 people", icon: ReceiptText },
    { label: "Open Roles", value: "32", delta: "+5", icon: UsersRound },
    { label: "Attrition Risk", value: "11.8%", delta: "-0.9%", icon: HeartPulse }
  ],
  manager: [
    { label: "Productivity", value: "87%", delta: "+6%", icon: Activity },
    { label: "Open Tasks", value: "48", delta: "-9", icon: CheckCircle2 },
    { label: "Risk Deadlines", value: "6", delta: "+2", icon: AlertTriangle },
    { label: "Team Health", value: "82", delta: "+3", icon: Gauge }
  ],
  employee: [
    { label: "My Tasks", value: "9", delta: "3 due", icon: CheckCircle2 },
    { label: "Attendance", value: "97%", delta: "+2%", icon: CalendarDays },
    { label: "Salary", value: "$4.8K", delta: "June ready", icon: ReceiptText },
    { label: "Performance", value: "Exceeds", delta: "Q2", icon: Target }
  ]
};

export const monthly = [
  { month: "Jan", revenue: 1.2, profit: 0.27, expenses: 0.82, risk: 62 },
  { month: "Feb", revenue: 1.35, profit: 0.31, expenses: 0.86, risk: 58 },
  { month: "Mar", revenue: 1.48, profit: 0.36, expenses: 0.91, risk: 64 },
  { month: "Apr", revenue: 1.52, profit: 0.33, expenses: 0.98, risk: 70 },
  { month: "May", revenue: 1.64, profit: 0.42, expenses: 1.0, risk: 66 },
  { month: "Jun", revenue: 1.7, profit: 0.49, expenses: 1.04, risk: 61 },
  { month: "Jul", revenue: 1.82, profit: 0.51, expenses: 1.11, risk: 59 },
  { month: "Aug", revenue: 1.94, profit: 0.58, expenses: 1.14, risk: 54 }
];

export const dataSources = [
  { name: "Excel / CSV", status: "Synced", count: "1.2M", icon: FileText, tone: "emerald" },
  { name: "PDF / Reports", status: "Queued", count: "8.4K", icon: FileBarChart, tone: "amber" },
  { name: "Databases", status: "Live", count: "42M", icon: Database, tone: "blue" },
  { name: "External APIs", status: "Live", count: "16", icon: Network, tone: "violet" },
  { name: "Manual Input", status: "Review", count: "320", icon: HardDriveUpload, tone: "slate" },
  { name: "Real-time Streams", status: "Live", count: "24K/min", icon: Activity, tone: "cyan" }
];

export const agents = [
  { name: "Classification Agent", state: "Active", load: 68, icon: Fingerprint },
  { name: "Analytics Agent", state: "Running", load: 84, icon: BarChart3 },
  { name: "Task Agent", state: "Active", load: 71, icon: CheckCircle2 },
  { name: "Finance Agent", state: "Reviewing", load: 78, icon: ReceiptText },
  { name: "Risk Agent", state: "Warning", load: 61, icon: AlertTriangle },
  { name: "Notification Agent", state: "Listening", load: 58, icon: Bell },
  { name: "Security Agent", state: "Monitoring", load: 89, icon: LockKeyhole },
  { name: "Workflow Agent", state: "Running", load: 82, icon: Route }
];

export const advancedAgents = [
  { name: "Memory Agent", metric: "18.2K memories", icon: Database },
  { name: "Alert Agent", metric: "42 rules active", icon: Bell },
  { name: "NL Query Agent", metric: "94% confidence", icon: MessageSquareText },
  { name: "Simulation Agent", metric: "7 scenarios", icon: WandSparkles }
];

export const riskRegister = [
  { risk: "Revenue concentration", owner: "Sales", severity: "High", status: "Open", signal: "Top 3 accounts make 37% of pipeline" },
  { risk: "Cloud spend variance", owner: "Finance", severity: "Medium", status: "Monitoring", signal: "Compute costs 14% above forecast" },
  { risk: "Attrition cluster", owner: "HR", severity: "High", status: "Review", signal: "Engineering attrition risk increased" },
  { risk: "Access exception", owner: "Security", severity: "Medium", status: "Contained", signal: "Privileged role expires in 2 days" }
];

export const tasks = [
  { task: "Finalize Q3 forecast", assignee: "Maya Chen", due: "Today", priority: "High", status: "In Progress" },
  { task: "Approve hiring slate", assignee: "Priya Shah", due: "Tomorrow", priority: "Medium", status: "Under Review" },
  { task: "Resolve risk alert", assignee: "Security Team", due: "Today", priority: "High", status: "Assigned" },
  { task: "Publish exec report", assignee: "CEO Office", due: "Fri", priority: "Medium", status: "Completed" },
  { task: "Update import mapping", assignee: "Data Ops", due: "Mon", priority: "Low", status: "Accepted" }
];

export const taskWorkflow = [
  { step: "Manager assigns", owner: "Manager", state: "Assigned" },
  { step: "Employee accepts", owner: "Employee", state: "Accepted" },
  { step: "Work in progress", owner: "Employee", state: "In Progress" },
  { step: "Submit for review", owner: "Employee", state: "Under Review" },
  { step: "Manager approves", owner: "Manager", state: "Approved" }
];

export const financeRecords = [
  { type: "Revenue", item: "Product sales", quantity: 1280, amount: "$428K", proof: "INV-2048.pdf", status: "Booked" },
  { type: "Expense", item: "Cloud operations", quantity: 1, amount: "$74K", proof: "AWS-Jun.pdf", status: "CFO Review" },
  { type: "Cost", item: "Material batch", quantity: 42, amount: "$118K", proof: "BILL-778.png", status: "Manager Approved" },
  { type: "Salary", item: "June payroll", quantity: 540, amount: "$1.2M", proof: "PAYROLL.zip", status: "CEO Approval" },
  { type: "Reimbursement", item: "Travel claims", quantity: 18, amount: "$12.8K", proof: "receipts.pdf", status: "Employee Submitted" }
];

export const approvalFlow = [
  { approver: "Employee", action: "Submits proof", sla: "0h", status: "Done" },
  { approver: "Manager", action: "Validates work or expense", sla: "8h", status: "Active" },
  { approver: "CFO", action: "Approves finance impact", sla: "24h", status: "Waiting" },
  { approver: "CEO", action: "Final approval for high-value items", sla: "48h", status: "Queued" }
];

export const uploadQueue = [
  { file: "June invoices.pdf", type: "Invoice", owner: "Finance", mappedTo: "Revenue", confidence: "96%" },
  { file: "Workshop receipts.zip", type: "Receipts", owner: "Ops", mappedTo: "Expenses", confidence: "91%" },
  { file: "Salary proofs.xlsx", type: "Payroll", owner: "HR", mappedTo: "Salary", confidence: "89%" },
  { file: "Transport bills.png", type: "Bill", owner: "Logistics", mappedTo: "Cost", confidence: "87%" }
];

export const securityControls = [
  { control: "Encryption", coverage: 100, status: "Compliant" },
  { control: "Row Security", coverage: 93, status: "Compliant" },
  { control: "Audit Logs", coverage: 99, status: "Live" },
  { control: "Activity Trail", coverage: 88, status: "Review" },
  { control: "Threat Detection", coverage: 81, status: "Warning" },
  { control: "Compliance", coverage: 97, status: "SOC2 / GDPR" }
];

export const alerts = [
  { source: "Risk Agent", title: "Revenue concentration crossed threshold", level: "High", time: "2m" },
  { source: "Task Agent", title: "Manager approval required for 4 completed tasks", level: "Medium", time: "9m" },
  { source: "Finance Agent", title: "June payroll moved to CEO approval", level: "High", time: "12m" },
  { source: "Security Agent", title: "Privileged access review due", level: "Medium", time: "18m" },
  { source: "Forecast Agent", title: "Q3 forecast improved by 4.2%", level: "Info", time: "44m" },
  { source: "Alert Agent", title: "Payroll approval closes today", level: "Medium", time: "1h" }
];
