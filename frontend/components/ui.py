from __future__ import annotations

from html import escape

import plotly.graph_objects as go
import streamlit as st


COLORS = {
    "bg": "#F5F7FB",
    "ink": "#0B1020",
    "muted": "#667085",
    "line": "#E6EAF2",
    "card": "#FFFFFF",
    "sidebar": "#111827",
    "primary": "#2257E5",
    "secondary": "#7C3AED",
    "success": "#16A34A",
    "warning": "#F59E0B",
    "danger": "#EF4444",
}


def configure_page() -> None:
    st.set_page_config(
        page_title="Agentic Enterprise Operating System",
        page_icon="EI",
        layout="wide",
        initial_sidebar_state="expanded",
    )


def inject_css() -> None:
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        html, body, [class*="css"] {{
            font-family: 'Inter', sans-serif;
        }}

        .stApp {{
            background: {COLORS["bg"]};
            color: {COLORS["ink"]};
        }}

        section[data-testid="stSidebar"] {{
            background: linear-gradient(180deg, #0B1020 0%, #111827 58%, #161B31 100%);
            border-right: 1px solid rgba(255, 255, 255, 0.08);
        }}

        section[data-testid="stSidebar"] * {{
            color: #E5E7EB;
        }}

        section[data-testid="stSidebar"] [data-testid="stSelectbox"] label,
        section[data-testid="stSidebar"] [data-testid="stRadio"] label {{
            color: #AAB2C5 !important;
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.08em;
        }}

        .main .block-container {{
            padding: 1.4rem 2rem 2.5rem;
            max-width: 1500px;
        }}

        h1, h2, h3 {{
            letter-spacing: 0;
        }}

        div[data-testid="stMetric"] {{
            background: {COLORS["card"]};
            border: 1px solid {COLORS["line"]};
            border-radius: 8px;
            padding: 1rem;
            box-shadow: 0 10px 28px rgba(15, 23, 42, 0.06);
        }}

        div[data-testid="stMetricValue"] {{
            color: {COLORS["ink"]};
            font-weight: 800;
        }}

        .topbar {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
            padding: 0.95rem 1.05rem;
            margin-bottom: 1rem;
            background: rgba(255, 255, 255, 0.9);
            border: 1px solid {COLORS["line"]};
            border-radius: 8px;
            box-shadow: 0 14px 32px rgba(15, 23, 42, 0.06);
        }}

        .search-pill {{
            flex: 1;
            min-width: 220px;
            color: #6B7280;
            background: #F3F6FB;
            border: 1px solid #E3E8F2;
            border-radius: 8px;
            padding: 0.7rem 0.9rem;
        }}

        .profile-chip, .status-chip {{
            border: 1px solid {COLORS["line"]};
            border-radius: 8px;
            padding: 0.62rem 0.8rem;
            color: {COLORS["ink"]};
            background: #FFFFFF;
            white-space: nowrap;
            font-weight: 600;
        }}

        .hero-panel {{
            background: radial-gradient(circle at 20% 0%, rgba(34, 87, 229, 0.32), transparent 28%),
                        linear-gradient(135deg, #0B1020 0%, #121A33 52%, #1C1437 100%);
            border: 1px solid rgba(255, 255, 255, 0.12);
            border-radius: 8px;
            padding: 1.4rem;
            color: #FFFFFF;
            box-shadow: 0 20px 50px rgba(11, 16, 32, 0.22);
        }}

        .hero-panel p {{
            color: #B8C4DD;
            margin: 0.35rem 0 0;
        }}

        .section-title {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin: 1.3rem 0 0.7rem;
        }}

        .section-title h3 {{
            margin: 0;
            font-size: 1.05rem;
            color: {COLORS["ink"]};
        }}

        .panel {{
            background: {COLORS["card"]};
            border: 1px solid {COLORS["line"]};
            border-radius: 8px;
            padding: 1rem;
            box-shadow: 0 10px 28px rgba(15, 23, 42, 0.06);
            min-height: 100%;
        }}

        .mini-card {{
            background: #FFFFFF;
            border: 1px solid {COLORS["line"]};
            border-radius: 8px;
            padding: 0.9rem;
            min-height: 112px;
        }}

        .mini-card h4 {{
            font-size: 0.92rem;
            margin: 0 0 0.35rem;
        }}

        .mini-card p {{
            color: {COLORS["muted"]};
            font-size: 0.82rem;
            margin: 0;
            line-height: 1.35;
        }}

        .agent-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
            gap: 0.75rem;
        }}

        .flow-row {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(145px, 1fr));
            gap: 0.65rem;
        }}

        .flow-step {{
            border: 1px solid #D8E2F5;
            background: #F8FAFF;
            border-radius: 8px;
            padding: 0.75rem;
            text-align: center;
            font-weight: 700;
            color: #223047;
        }}

        .badge {{
            display: inline-flex;
            border-radius: 999px;
            padding: 0.22rem 0.55rem;
            font-size: 0.73rem;
            font-weight: 700;
            background: #EEF4FF;
            color: {COLORS["primary"]};
        }}

        .danger-badge {{ background: #FEF2F2; color: {COLORS["danger"]}; }}
        .success-badge {{ background: #ECFDF3; color: {COLORS["success"]}; }}
        .warning-badge {{ background: #FFFAEB; color: {COLORS["warning"]}; }}

        .auth-shell {{
            min-height: 78vh;
            display: grid;
            grid-template-columns: 1.05fr 0.95fr;
            gap: 1rem;
            align-items: stretch;
        }}

        .auth-brand {{
            background: linear-gradient(145deg, #0B1020, #14204A 55%, #361F67);
            color: white;
            border-radius: 8px;
            padding: 2rem;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }}

        .upload-zone {{
            border: 1.5px dashed #9EB6EE;
            background: #F7FAFF;
            border-radius: 8px;
            padding: 2rem;
            text-align: center;
        }}

        .data-table {{
            width: 100%;
            border-collapse: collapse;
            overflow: hidden;
            border-radius: 8px;
            background: #FFFFFF;
            border: 1px solid {COLORS["line"]};
            box-shadow: 0 10px 28px rgba(15, 23, 42, 0.05);
        }}

        .data-table th {{
            text-align: left;
            padding: 0.72rem 0.8rem;
            color: #475467;
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            background: #F7F9FD;
            border-bottom: 1px solid {COLORS["line"]};
        }}

        .data-table td {{
            padding: 0.78rem 0.8rem;
            color: #1F2937;
            border-bottom: 1px solid #EEF2F7;
            font-size: 0.9rem;
        }}

        .data-table tr:last-child td {{
            border-bottom: none;
        }}

        @media (max-width: 900px) {{
            .main .block-container {{ padding: 1rem; }}
            .topbar, .auth-shell {{ display: block; }}
            .profile-chip {{ margin-top: 0.7rem; display: inline-block; }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def top_nav(workspace: str) -> None:
    st.markdown(
        f"""
        <div class="topbar">
            <div class="search-pill">Search dashboards, agents, reports, people...</div>
            <div class="status-chip">Workspace: {workspace}</div>
            <div class="profile-chip">Notifications 12</div>
            <div class="profile-chip">Avery Stone</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def page_header(title: str, subtitle: str, tag: str = "Agentic Enterprise Operating System") -> None:
    st.markdown(
        f"""
        <div class="hero-panel">
            <span class="badge">{tag}</span>
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def section_title(title: str, action: str | None = None) -> None:
    action_html = f"<span class='badge'>{action}</span>" if action else ""
    st.markdown(
        f"<div class='section-title'><h3>{title}</h3>{action_html}</div>",
        unsafe_allow_html=True,
    )


def card(title: str, body: str, badge: str | None = None, tone: str = "") -> None:
    badge_html = f"<span class='badge {tone}'>{badge}</span>" if badge else ""
    st.markdown(
        f"""
        <div class="mini-card">
            {badge_html}
            <h4>{title}</h4>
            <p>{body}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def data_table(records: list[dict], empty_message: str = "No records") -> None:
    if not records:
        st.markdown(f"<div class='panel'>{escape(empty_message)}</div>", unsafe_allow_html=True)
        return

    columns = list(records[0].keys())
    header = "".join(f"<th>{escape(str(column))}</th>" for column in columns)
    rows = []
    for record in records:
        cells = "".join(f"<td>{escape(str(record.get(column, '')))}</td>" for column in columns)
        rows.append(f"<tr>{cells}</tr>")

    st.markdown(
        f"""
        <table class="data-table">
            <thead><tr>{header}</tr></thead>
            <tbody>{''.join(rows)}</tbody>
        </table>
        """,
        unsafe_allow_html=True,
    )


def panel_open() -> None:
    st.markdown("<div class='panel'>", unsafe_allow_html=True)


def panel_close() -> None:
    st.markdown("</div>", unsafe_allow_html=True)


def line_chart(df, x: str, y: list[str] | str, title: str = "") -> go.Figure:
    fig = go.Figure()
    series = y if isinstance(y, list) else [y]
    palette = [COLORS["primary"], COLORS["secondary"], COLORS["success"], COLORS["warning"]]
    x_values = _column(df, x)
    for index, column in enumerate(series):
        fig.add_trace(
            go.Scatter(
                x=x_values,
                y=_column(df, column),
                mode="lines+markers",
                name=column,
                line=dict(color=palette[index % len(palette)], width=3),
                marker=dict(size=7),
            )
        )
    fig.update_layout(title=title)
    return style_figure(fig)


def bar_chart(df, x: str, y: str, color: str | None = None, title: str = "") -> go.Figure:
    columns = _columns(df)
    if color and color in columns:
        palette = [COLORS["primary"], COLORS["secondary"], COLORS["success"], COLORS["warning"], COLORS["danger"]]
        color_values = _column(df, color)
        categories = list(dict.fromkeys(color_values))
        color_map = {category: palette[index % len(palette)] for index, category in enumerate(categories)}
        marker_color = [color_map[value] for value in color_values]
    else:
        marker_color = COLORS["primary"]
    fig = go.Figure(data=[go.Bar(x=_column(df, x), y=_column(df, y), marker_color=marker_color)])
    fig.update_layout(title=title)
    return style_figure(fig)


def _column(records, name: str) -> list:
    if isinstance(records, list):
        return [row[name] for row in records]
    return records[name]


def _columns(records) -> set[str]:
    if isinstance(records, list):
        return set(records[0].keys()) if records else set()
    return set(records.columns)


def donut_chart(labels: list[str], values: list[int], title: str = "") -> go.Figure:
    fig = go.Figure(data=[go.Pie(labels=labels, values=values, hole=0.62)])
    fig.update_layout(title=title)
    return style_figure(fig)


def style_figure(fig: go.Figure) -> go.Figure:
    fig.update_layout(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=44, b=10),
        font=dict(family="Inter, sans-serif", color=COLORS["ink"]),
        title_font=dict(size=15, color=COLORS["ink"]),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    fig.update_xaxes(showgrid=False, zeroline=False)
    fig.update_yaxes(gridcolor="#EDF1F7", zeroline=False)
    return fig
