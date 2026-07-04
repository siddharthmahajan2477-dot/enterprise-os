from __future__ import annotations

import streamlit as st

from components.ui import configure_page, inject_css, top_nav
from pages import platform
from utils.mock_data import ROLE_WORKSPACES


NAVIGATION = {
    "Dashboard": platform.architecture_dashboard,
    "AI Assistant": platform.ai_command_center,
    "Analytics": platform.ceo_dashboard,
    "Employees": platform.employee_dashboard,
    "Reports": platform.reports_page,
    "Security": platform.security_page,
    "Agent Monitoring": platform.agent_monitoring_page,
    "Settings": platform.onboarding_page,
}

ROLE_PAGES = {
    "CEO / Executive": platform.ceo_dashboard,
    "CFO / Finance": platform.cfo_dashboard,
    "HR Manager": platform.hr_dashboard,
    "Sales Manager": platform.sales_dashboard,
    "Department Manager": platform.manager_dashboard,
    "Employee": platform.employee_dashboard,
}

SYSTEM_PAGES = {
    "Architecture Dashboard": platform.architecture_dashboard,
    "Authentication": platform.auth_page,
    "Company Setup": platform.onboarding_page,
    "Data Upload": platform.data_upload_page,
    "Notification Center": platform.notifications_page,
}


def sidebar() -> tuple[str, str, str]:
    st.sidebar.markdown("## Agentic Enterprise Operating System")
    st.sidebar.caption("AI-native operating system")

    workspace = st.sidebar.selectbox("Workspace Switcher", ROLE_WORKSPACES, index=0)
    primary = st.sidebar.radio("Navigation", list(NAVIGATION.keys()), index=0)

    st.sidebar.markdown("---")
    role_page = st.sidebar.selectbox("Role hierarchy", list(ROLE_PAGES.keys()), index=ROLE_WORKSPACES.index(workspace))
    system_page = st.sidebar.selectbox("Architecture pages", list(SYSTEM_PAGES.keys()), index=0)

    st.sidebar.markdown("---")
    st.sidebar.caption("Access & identity")
    st.sidebar.progress(0.92)
    st.sidebar.caption("Security posture")
    st.sidebar.progress(0.97)
    return workspace, primary, role_page if primary == "Analytics" else system_page


def main() -> None:
    configure_page()
    inject_css()
    workspace, primary, secondary = sidebar()

    top_nav(workspace)

    if primary == "Analytics":
        ROLE_PAGES[secondary]()
    elif primary == "Settings":
        SYSTEM_PAGES[secondary]()
    else:
        NAVIGATION[primary]()


if __name__ == "__main__":
    main()
