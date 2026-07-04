from __future__ import annotations

import plotly.graph_objects as go
import streamlit as st

from components.ui import (
    COLORS,
    bar_chart,
    card,
    data_table,
    donut_chart,
    line_chart,
    page_header,
    section_title,
)
from utils import mock_data as data


def _status_tone(status: str) -> str:
    lowered = status.lower()
    if any(token in lowered for token in ["warning", "open", "blocked", "high"]):
        return "warning-badge"
    if any(token in lowered for token in ["active", "live", "complete", "ready", "compliant", "approved", "verified"]):
        return "success-badge"
    if any(token in lowered for token in ["risk", "failed", "danger"]):
        return "danger-badge"
    return ""


def architecture_dashboard() -> None:
    page_header(
        "Agentic Enterprise Operating System",
        "Multi-agent architecture with role-based workspaces, security controls, orchestration, and output automation.",
        "Architecture Blueprint",
    )

    section_title("1. Data Sources", "Enterprise inputs")
    cols = st.columns(6)
    for col, source in zip(cols, data.DATA_SOURCES):
        with col:
            card(source["name"], f"{source['records']} records. Health {source['health']}%.", source["status"], _status_tone(source["status"]))

    section_title("2. Access & Identity Layer", "Authentication + RBAC")
    a, b, c = st.columns(3)
    with a:
        card("Authentication", "Email, password, SSO, MFA, and session management for enterprise access.", "Identity")
    with b:
        card("Authorization", "Role-based access, department-level permissions, and data access controls.", "RBAC")
    with c:
        card("Organization Management", "Company profile, departments, roles, hierarchy, and employee management.", "Org Graph")

    section_title("3. AI Agents Ecosystem", "14 intelligent agents")
    st.markdown("<div class='agent-grid'>", unsafe_allow_html=True)
    for agent in data.CORE_AGENTS:
        st.markdown(
            f"""
            <div class="mini-card">
                <span class="badge {_status_tone(agent['state'])}">{agent['state']}</span>
                <h4>{agent['agent']}</h4>
                <p>{agent['description']}</p>
                <p style="margin-top:.5rem;font-weight:700;color:#223047;">Load {agent['load']}%</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)

    section_title("Advanced Intelligence Agents", "Shared intelligence")
    cols = st.columns(4)
    for col, agent in zip(cols, data.ADVANCED_AGENTS):
        with col:
            card(agent["agent"], agent["metric"], agent["state"], _status_tone(agent["state"]))

    section_title("Agent Communication & Orchestration Layer", "Message flow")
    st.markdown("<div class='flow-row'>", unsafe_allow_html=True)
    for step in data.ORCHESTRATION:
        st.markdown(f"<div class='flow-step'>{step}</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    section_title("4. Role-Based Workspaces", "Personalized dashboards")
    cols = st.columns(6)
    role_summaries = {
        "CEO / Executive": "Company overview, revenue, profit, risks, strategic insights.",
        "CFO / Finance": "Cash flow, budget variance, expense analysis, forecast.",
        "HR Manager": "Attendance, payroll, hiring, attrition, performance review.",
        "Sales Manager": "Sales overview, pipeline, target tracking, regional insights.",
        "Department Manager": "Team performance, tasks, productivity, resource allocation.",
        "Employee": "Profile, tasks, attendance, leaves, payslips, notifications.",
    }
    for col, role in zip(cols, data.ROLE_WORKSPACES):
        with col:
            card(role, role_summaries[role], "Workspace")

    section_title("5. Security & Compliance Layer", "Always-on guardrails")
    cols = st.columns(7)
    for col, control in zip(cols, data.SECURITY_CONTROLS):
        with col:
            card(control["control"], f"{control['coverage']}% coverage", control["status"], _status_tone(control["status"]))

    section_title("6. Outputs & Actions", "Delivery layer")
    cols = st.columns(7)
    for col, item in zip(cols, data.OUTPUT_ACTIONS):
        with col:
            card(item, "Generated from validated agent insight.", "Output")

    section_title("7. End-to-End Flow", "Feedback loop")
    st.markdown("<div class='flow-row'>", unsafe_allow_html=True)
    for step in ["Data Sources", "Authentication & Authorization", "Agents Analyze & Process", "Security Validates", "Role Personalization", "Insights Delivered", "User Action"]:
        st.markdown(f"<div class='flow-step'>{step}</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


def auth_page() -> None:
    st.markdown(
        """
        <div class="auth-shell">
            <div class="auth-brand">
                <div>
                    <span class="badge">Secure Access</span>
                    <h1>Agentic Enterprise Operating System</h1>
                    <p>Unified access for role-based dashboards, AI agents, reports, data workflows, and security operations.</p>
                </div>
                <div class="flow-row">
                    <div class="flow-step">SSO</div>
                    <div class="flow-step">MFA</div>
                    <div class="flow-step">RBAC</div>
                </div>
            </div>
            <div class="panel">
        """,
        unsafe_allow_html=True,
    )
    tab_login, tab_signup, tab_forgot = st.tabs(["Login", "Signup", "Forgot Password"])
    with tab_login:
        st.text_input("Email", value="avery@northstar.ai")
        st.text_input("Password", type="password", value="password")
        st.checkbox("Keep me signed in", value=True)
        st.button("Sign in", width="stretch")
    with tab_signup:
        st.text_input("Work email")
        st.text_input("Company name")
        st.selectbox("Role", data.ROLE_WORKSPACES)
        st.button("Create workspace", width="stretch")
    with tab_forgot:
        st.text_input("Account email")
        st.button("Send reset link", width="stretch")
    st.markdown("</div></div>", unsafe_allow_html=True)


def onboarding_page() -> None:
    page_header("Company Setup", "Configure organization profile, industry, departments, and employees before dashboards go live.", "Onboarding")
    step = st.segmented_control("Setup step", ["Company Info", "Industry", "Departments", "Employees"], default="Company Info")
    left, right = st.columns([1.1, 0.9])
    with left:
        if step == "Company Info":
            st.text_input("Company name", value="Northstar Systems")
            st.text_input("Domain", value="northstar.ai")
            st.selectbox("Company size", ["201-500", "501-1000", "1001-5000"])
        elif step == "Industry":
            st.selectbox("Primary industry", ["SaaS", "Manufacturing", "Healthcare", "Retail", "Financial Services"])
            st.multiselect("Operating functions", ["Finance", "HR", "Sales", "Operations", "Security"], default=["Finance", "HR", "Sales"])
        elif step == "Departments":
            data_table(
                [
                    {"Department": "Finance", "Owner": "Nina", "Employees": 42},
                    {"Department": "HR", "Owner": "Priya", "Employees": 38},
                    {"Department": "Sales", "Owner": "Mateo", "Employees": 146},
                    {"Department": "Operations", "Owner": "Sofia", "Employees": 92},
                ]
            )
        else:
            data_table(data.employee_table())
    with right:
        section_title("Setup Readiness")
        st.progress(0.72)
        card("Identity", "SSO and MFA are configured for the workspace.", "Complete", "success-badge")
        card("Role Hierarchy", "CEO, CFO, HR, Sales, Manager, and Employee roles are mapped.", "Ready", "success-badge")
        card("Data Access", "Department-level boundaries are awaiting final review.", "Review", "warning-badge")


def ceo_dashboard() -> None:
    page_header("CEO / Executive Dashboard", "Company health, profit, risk, strategic insight, and AI recommendations.", "Role Workspace")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Revenue", "$12.4M", "+12.8%")
    c2.metric("Profit", "$3.1M", "+8.4%")
    c3.metric("Employees", "540", "+24")
    c4.metric("Risk Score", "78", "-6")
    left, right = st.columns([1.35, 0.65])
    with left:
        st.plotly_chart(line_chart(data.monthly_financials(), "Month", ["Revenue", "Profit"], "Revenue and profit trend"), width="stretch")
    with right:
        st.plotly_chart(donut_chart(["Healthy", "Watch", "Critical"], [64, 26, 10], "Company health"), width="stretch")
    section_title("Strategic Risks")
    data_table(data.risk_register())
    section_title("AI Recommendations")
    cols = st.columns(3)
    recommendations = [
        ("Rebalance pipeline exposure", "Shift account coverage toward mid-market to reduce revenue concentration."),
        ("Contain cloud variance", "Pause low-priority batch jobs and renegotiate reserved capacity."),
        ("Protect engineering capacity", "Launch retention check-ins for two high-risk teams."),
    ]
    for col, rec in zip(cols, recommendations):
        with col:
            card(rec[0], rec[1], "AI Priority")


def cfo_dashboard() -> None:
    page_header("CFO / Finance Dashboard", "Expense analysis, cash flow, budget variance, financial risks, and forecasts.", "Role Workspace")
    df = data.monthly_financials()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Cash Flow", "$2.8M", "+5.1%")
    c2.metric("Expense Ratio", "61%", "-2.2%")
    c3.metric("Budget Variance", "$184K", "Over")
    c4.metric("Forecast Confidence", "91%", "+4%")
    left, right = st.columns(2)
    with left:
        st.plotly_chart(bar_chart(df, "Month", "Expenses", title="Expense analysis"), width="stretch")
    with right:
        st.plotly_chart(line_chart(df, "Month", ["Revenue", "Expenses"], "Budget vs actual"), width="stretch")
    data_table([row for row in data.risk_register() if row["Owner"] in ["Finance", "Sales"]])


def hr_dashboard() -> None:
    page_header("HR Manager Dashboard", "Attendance, payroll, hiring, attrition, and performance review signals.", "Role Workspace")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Attendance", "94.2%", "+1.3%")
    c2.metric("Payroll Status", "Ready", "540 employees")
    c3.metric("Open Roles", "32", "+5")
    c4.metric("Attrition Risk", "11.8%", "-0.9%")
    left, right = st.columns([1, 1])
    with left:
        st.plotly_chart(donut_chart(["Present", "Remote", "Leave", "Absent"], [62, 24, 10, 4], "Attendance mix"), width="stretch")
    with right:
        st.plotly_chart(
            bar_chart(
                [
                    {"Stage": "Applied", "Candidates": 420},
                    {"Stage": "Screen", "Candidates": 128},
                    {"Stage": "Interview", "Candidates": 46},
                    {"Stage": "Offer", "Candidates": 11},
                ],
                "Stage",
                "Candidates",
                title="Hiring pipeline",
            ),
            width="stretch",
        )
    data_table(data.employee_table())


def manager_dashboard() -> None:
    page_header("Department Manager Dashboard", "Team productivity, tasks, deadlines, resource allocation, and performance.", "Role Workspace")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Team Productivity", "87%", "+6%")
    c2.metric("Open Tasks", "48", "-9")
    c3.metric("At Risk Deadlines", "6", "+2")
    c4.metric("Team Health", "82", "+3")
    left, right = st.columns([1.25, 0.75])
    with left:
        data_table(data.tasks_table())
    with right:
        st.plotly_chart(donut_chart(["Done", "In Progress", "Blocked"], [58, 34, 8], "Task status"), width="stretch")


def employee_dashboard() -> None:
    page_header("Employee Dashboard", "Profile, tasks, attendance, leaves, calendar, payslips, and notifications.", "Role Workspace")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("My Tasks", "9", "3 due today")
    c2.metric("Attendance", "97%", "+2%")
    c3.metric("Leave Balance", "14 days", "-1")
    c4.metric("Performance", "Exceeds", "Q2 review")
    left, right = st.columns([1.2, 0.8])
    with left:
        data_table(data.tasks_table()[:4])
    with right:
        st.markdown("<div class='panel'><h3>Calendar</h3><p>Mon: Forecast review</p><p>Wed: Security training</p><p>Fri: Payroll available</p></div>", unsafe_allow_html=True)


def sales_dashboard() -> None:
    page_header("Sales Manager Dashboard", "Sales overview, team performance, pipeline analysis, target tracking, and forecast.", "Role Workspace")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Pipeline", "$8.6M", "+14%")
    c2.metric("Closed Won", "$1.9M", "+9%")
    c3.metric("Target Attainment", "84%", "+5%")
    c4.metric("Forecast", "$2.4M", "Q3")
    st.plotly_chart(
        bar_chart(
            [
                {"Region": "North", "Revenue": 2.4},
                {"Region": "West", "Revenue": 1.8},
                {"Region": "South", "Revenue": 1.5},
                {"Region": "East", "Revenue": 2.1},
            ],
            "Region",
            "Revenue",
            title="Regional revenue",
        ),
        width="stretch",
    )
    data_table(
        [
            {"Deal": "Acme renewal", "Stage": "Commit", "Value": "$620K", "Risk": "Low"},
            {"Deal": "Zenith expansion", "Stage": "Best case", "Value": "$410K", "Risk": "Medium"},
            {"Deal": "Omni pilot", "Stage": "Pipeline", "Value": "$240K", "Risk": "Medium"},
        ]
    )


def data_upload_page() -> None:
    page_header("Data Upload", "Import enterprise sources into the ingestion and classification agents.", "Data Sources")
    st.markdown("<div class='upload-zone'><h3>Drag and drop files</h3><p>CSV, Excel, PDF reports, database exports, and manual templates.</p></div>", unsafe_allow_html=True)
    uploaded = st.file_uploader("Upload files", type=["csv", "xlsx", "xls", "pdf"], accept_multiple_files=True)
    c1, c2, c3 = st.columns(3)
    c1.metric("Queued Files", len(uploaded) if uploaded else 3)
    c2.metric("Schema Confidence", "92%", "+7%")
    c3.metric("Rows Previewed", "12,480", "sample")
    section_title("Dataset Preview")
    data_table(
        [
            {"Column": "employee_id", "Detected Type": "Identifier", "Quality": "99%"},
            {"Column": "department", "Detected Type": "Category", "Quality": "96%"},
            {"Column": "revenue", "Detected Type": "Currency", "Quality": "91%"},
            {"Column": "risk_flag", "Detected Type": "Boolean", "Quality": "88%"},
        ]
    )


def reports_page() -> None:
    page_header("Reports", "AI reports, analytics reports, export controls, charts, and evidence tables.", "Outputs & Actions")
    c1, c2, c3 = st.columns(3)
    c1.metric("AI Reports", "18", "+4")
    c2.metric("Scheduled Exports", "7", "Weekly")
    c3.metric("Action Plans", "12", "Active")
    st.button("Export report package", width="content")
    left, right = st.columns([1.2, 0.8])
    with left:
        st.plotly_chart(line_chart(data.monthly_financials(), "Month", ["Revenue", "Expenses"], "Operating report"), width="stretch")
    with right:
        data_table(data.risk_register())


def security_page() -> None:
    page_header("Security & Compliance", "Security risks, audit logs, access logs, threat monitoring, and compliance posture.", "Security Layer")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Threats Blocked", "128", "+18")
    c2.metric("Audit Coverage", "99%", "Live")
    c3.metric("Compliance", "97%", "+1%")
    c4.metric("Access Exceptions", "4", "-2")
    st.plotly_chart(bar_chart(data.SECURITY_CONTROLS, "control", "coverage", "status", "Control coverage"), width="stretch")
    data_table(data.audit_logs())


def notifications_page() -> None:
    page_header("Notification Center", "Alerts, notifications, AI alerts, and event routing from the orchestration layer.", "Advanced Agent")
    alerts = [
        ("Risk Agent", "Revenue concentration crossed high-risk threshold.", "High"),
        ("Security Agent", "Privileged access review due in 48 hours.", "Medium"),
        ("Forecast Agent", "Q3 revenue forecast improved by 4.2%.", "Info"),
        ("Alert Agent", "Payroll approval window closes today.", "Medium"),
    ]
    for source, body, level in alerts:
        card(source, body, level, _status_tone(level))


def ai_command_center() -> None:
    page_header("AI Command Center", "Ask natural-language questions, run prompts, inspect insights, and orchestrate agents.", "Flagship AI")
    left, right = st.columns([1.1, 0.9])
    with left:
        st.text_area("Ask the enterprise intelligence layer", value="Why are sales down in the West region?", height=120)
        cols = st.columns(3)
        for col, prompt in zip(cols, ["Why are sales down?", "Show top risks", "Forecast revenue"]):
            with col:
                st.button(prompt, width="stretch")
        st.markdown("<div class='panel'><h3>AI Response</h3><p>Sales softness is concentrated in late-stage enterprise deals. The main drivers are delayed legal review, two budget holds, and lower West-region conversion from demo to proposal. Recommended action: prioritize executive sponsorship for three at-risk renewals.</p></div>", unsafe_allow_html=True)
    with right:
        st.plotly_chart(line_chart(data.monthly_financials(), "Month", ["Revenue", "Profit"], "Agent-derived signals"), width="stretch")
        section_title("Insights Panel")
        card("Top risk", "Revenue concentration in three accounts.", "High", "warning-badge")
        card("Suggested action", "Create renewal playbook for strategic accounts.", "Recommendation")


def agent_monitoring_page() -> None:
    page_header("Agent Monitoring", "Agent status, live workflow, performance metrics, and pipeline visualization.", "Flagship AI")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Active Agents", "9", "+2")
    c2.metric("Workflow Runs", "1,248", "+14%")
    c3.metric("Warnings", "3", "-1")
    c4.metric("Latency", "420 ms", "-36 ms")
    section_title("Live Agent Pipeline")
    st.markdown("<div class='flow-row'>", unsafe_allow_html=True)
    for agent in ["Ingestion Agent", "Analytics Agent", "Risk Agent", "Forecast Agent", "Recommendation Agent", "Executive Decision Agent"]:
        st.markdown(f"<div class='flow-step'>{agent}</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)
    section_title("Agent Status")
    data_table(data.CORE_AGENTS)
    fig = go.Figure()
    fig.add_trace(go.Bar(x=[a["agent"] for a in data.CORE_AGENTS], y=[a["load"] for a in data.CORE_AGENTS], marker_color=COLORS["primary"]))
    fig.update_layout(title="Agent load", template="plotly_white", margin=dict(l=10, r=10, t=44, b=10))
    st.plotly_chart(fig, width="stretch")

