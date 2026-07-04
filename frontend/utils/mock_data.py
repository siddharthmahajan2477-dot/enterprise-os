from __future__ import annotations


ROLE_WORKSPACES = [
    "CEO / Executive",
    "CFO / Finance",
    "HR Manager",
    "Sales Manager",
    "Department Manager",
    "Employee",
]

DATA_SOURCES = [
    {"name": "Excel / CSV", "status": "Synced", "records": "1.2M", "health": 96},
    {"name": "PDF / Reports", "status": "Queued", "records": "8.4K", "health": 82},
    {"name": "Databases", "status": "Live", "records": "42M", "health": 91},
    {"name": "APIs / External Systems", "status": "Live", "records": "16", "health": 88},
    {"name": "Manual Input", "status": "Review", "records": "320", "health": 74},
    {"name": "Real-time Streams", "status": "Live", "records": "24K/min", "health": 93},
]

CORE_AGENTS = [
    {"agent": "Ingestion Agent", "state": "Active", "load": 76, "description": "Reads, extracts, and cleans enterprise data."},
    {"agent": "Classification Agent", "state": "Active", "load": 68, "description": "Identifies departments, entities, and data types."},
    {"agent": "Business Understanding Agent", "state": "Running", "load": 73, "description": "Maps context across HR, sales, finance, and operations."},
    {"agent": "Analytics Agent", "state": "Running", "load": 84, "description": "Finds patterns, anomalies, and operating metrics."},
    {"agent": "Risk Detection Agent", "state": "Warning", "load": 61, "description": "Detects fraud, risk, inefficiency, and red flags."},
    {"agent": "Forecast Agent", "state": "Complete", "load": 45, "description": "Predicts future sales, attrition, revenue, and costs."},
    {"agent": "Recommendation Agent", "state": "Active", "load": 58, "description": "Generates data-driven actions and recommendations."},
    {"agent": "Executive Decision Agent", "state": "Active", "load": 72, "description": "Consolidates insight into prioritized executive actions."},
    {"agent": "Security Agent", "state": "Monitoring", "load": 89, "description": "Monitors activity, policies, and threats."},
]

ADVANCED_AGENTS = [
    {"agent": "Memory Agent", "state": "Learning", "metric": "18.2K memories"},
    {"agent": "Alert / Notification Agent", "state": "Listening", "metric": "42 rules"},
    {"agent": "Natural Language Query Agent", "state": "Ready", "metric": "94% answer confidence"},
    {"agent": "Simulation / What-If Agent", "state": "Idle", "metric": "7 scenarios"},
]

ORCHESTRATION = [
    "Message Router",
    "Task Planner",
    "Context Manager",
    "Memory / State Store",
    "Response Aggregator",
]

SECURITY_CONTROLS = [
    {"control": "Data Encryption", "coverage": 100, "status": "Compliant"},
    {"control": "Row / Column Security", "coverage": 93, "status": "Compliant"},
    {"control": "Audit Logs", "coverage": 99, "status": "Live"},
    {"control": "Activity Tracking", "coverage": 88, "status": "Review"},
    {"control": "Threat Detection", "coverage": 81, "status": "Warning"},
    {"control": "Compliance", "coverage": 97, "status": "SOC2 / GDPR"},
    {"control": "Backup & Recovery", "coverage": 92, "status": "Ready"},
]

OUTPUT_ACTIONS = [
    "AI Reports",
    "Interactive Dashboards",
    "Recommendations",
    "Alerts",
    "Export PDF / Excel",
    "External Integrations",
    "Automated Workflows",
]


def monthly_financials() -> list[dict[str, float | str]]:
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug"]
    revenue = [1.2, 1.35, 1.48, 1.52, 1.64, 1.7, 1.82, 1.94]
    profit = [0.27, 0.31, 0.36, 0.33, 0.42, 0.49, 0.51, 0.58]
    expenses = [0.82, 0.86, 0.91, 0.98, 1.0, 1.04, 1.11, 1.14]
    return [
        {"Month": month, "Revenue": revenue[index], "Profit": profit[index], "Expenses": expenses[index]}
        for index, month in enumerate(months)
    ]


def risk_register() -> list[dict[str, str]]:
    return [
        {"Risk": "Revenue concentration", "Owner": "Sales", "Severity": "High", "Status": "Open", "Signal": "Top 3 accounts make 37% of pipeline"},
        {"Risk": "Cloud spend variance", "Owner": "Finance", "Severity": "Medium", "Status": "Monitoring", "Signal": "Compute costs 14% above forecast"},
        {"Risk": "Attrition cluster", "Owner": "HR", "Severity": "High", "Status": "Review", "Signal": "Engineering attrition risk increased"},
        {"Risk": "Access exception", "Owner": "Security", "Severity": "Medium", "Status": "Contained", "Signal": "Privileged role expires in 2 days"},
        {"Risk": "Inventory delay", "Owner": "Operations", "Severity": "Low", "Status": "Watching", "Signal": "Vendor lead time rose by 4 days"},
    ]


def employee_table() -> list[dict[str, str]]:
    return [
        {"Employee": "Maya Chen", "Department": "Finance", "Role": "Senior Analyst", "Status": "Active", "Performance": "97%"},
        {"Employee": "Jon Bell", "Department": "Sales", "Role": "Account Executive", "Status": "Active", "Performance": "91%"},
        {"Employee": "Priya Shah", "Department": "HR", "Role": "People Partner", "Status": "Active", "Performance": "94%"},
        {"Employee": "Andre Moore", "Department": "Engineering", "Role": "Lead Engineer", "Status": "Leave", "Performance": "88%"},
        {"Employee": "Sofia Rossi", "Department": "Operations", "Role": "Program Manager", "Status": "Active", "Performance": "96%"},
    ]


def tasks_table() -> list[dict[str, str]]:
    return [
        {"Task": "Finalize Q3 forecast", "Workspace": "Finance", "Due": "Today", "Priority": "High", "Status": "In progress"},
        {"Task": "Approve hiring slate", "Workspace": "HR", "Due": "Tomorrow", "Priority": "Medium", "Status": "Review"},
        {"Task": "Resolve risk alert", "Workspace": "Security", "Due": "Today", "Priority": "High", "Status": "Open"},
        {"Task": "Publish exec report", "Workspace": "CEO Office", "Due": "Fri", "Priority": "Medium", "Status": "Draft"},
        {"Task": "Update import mapping", "Workspace": "Data", "Due": "Mon", "Priority": "Low", "Status": "Queued"},
    ]


def audit_logs() -> list[dict[str, str]]:
    return [
        {"Time": "09:42", "Event": "RBAC policy updated", "Actor": "Security Admin", "Result": "Approved"},
        {"Time": "09:18", "Event": "CFO report exported", "Actor": "Finance", "Result": "Logged"},
        {"Time": "08:55", "Event": "Dataset uploaded", "Actor": "Data Operations", "Result": "Scanned"},
        {"Time": "08:31", "Event": "Failed login challenge", "Actor": "Unknown", "Result": "Blocked"},
        {"Time": "08:02", "Event": "Agent workflow completed", "Actor": "AI Platform", "Result": "Verified"},
    ]
