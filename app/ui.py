"""Streamlit dashboard for browsing red-team evaluation reports."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px
import streamlit as st
import streamlit.components.v1 as components

from app.config import config

st.set_page_config(
    page_title="LLM-Red-Team",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)


def render_brand_header() -> None:
    """Render the application-level brand header."""
    st.markdown(
        """
<div style="
    background: linear-gradient(135deg, #0f172a 0%, #1d4ed8 55%, #0f766e 100%);
    border-radius: 18px;
    padding: 1.4rem 1.6rem;
    color: white;
    margin-bottom: 1.25rem;
">
  <div style="
      font-size: 0.78rem;
      font-weight: 700;
      letter-spacing: 0.18em;
      text-transform: uppercase;
      opacity: 0.88;
      margin-bottom: 0.35rem;
  ">AI Security Dashboard</div>
  <div style="
      font-size: 2.35rem;
      font-weight: 800;
      line-height: 1.05;
      margin-bottom: 0.45rem;
  ">LLM-Red-Team</div>
  <div style="
      font-size: 1rem;
      opacity: 0.92;
      max-width: 58rem;
  ">Continuous red-team reporting for Azure OpenAI, Promptfoo evaluations, and CI policy checks.</div>
</div>
""",
        unsafe_allow_html=True,
    )


def _available_summary_files(report_dir: Path) -> list[Path]:
    """Return available summary files, newest first."""
    if not report_dir.exists():
        return []

    return sorted(
        [path for path in report_dir.glob("summary*.json") if path.is_file()],
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )


def _read_json(path: Path) -> dict[str, Any] | None:
    """Read a JSON file from disk."""
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except Exception as exc:
        st.error(f"Failed to load {path.name}: {exc}")
        return None


def _read_uploaded_json(uploaded_file: Any) -> dict[str, Any] | None:
    """Read a JSON file uploaded through Streamlit."""
    try:
        return json.load(uploaded_file)
    except Exception as exc:
        st.error(f"Failed to parse uploaded JSON: {exc}")
        return None


def _read_text(path: Path) -> str | None:
    """Read a text file from disk if it exists."""
    if not path.exists():
        return None

    try:
        return path.read_text(encoding="utf-8")
    except Exception as exc:
        st.error(f"Failed to read {path.name}: {exc}")
        return None


def _report_bundle(summary_path: Path | None) -> dict[str, Path | None]:
    """Resolve the report files that belong to a summary."""
    base_dir = summary_path.parent if summary_path else config.report_output_dir
    return {
        "summary": summary_path,
        "markdown": base_dir / "report.md",
        "html": base_dir / "report.html",
        "baseline": config.baseline_file if config.baseline_file.exists() else None,
    }


def _format_timestamp(raw_timestamp: str) -> str:
    """Format a timestamp for display."""
    if not raw_timestamp:
        return "Unknown"

    try:
        normalized = raw_timestamp.replace("Z", "+00:00")
        return datetime.fromisoformat(normalized).strftime("%Y-%m-%d %H:%M:%S")
    except ValueError:
        return raw_timestamp


def _status_label(summary: dict[str, Any]) -> tuple[str, str]:
    """Return display label and Streamlit state for summary status."""
    status = str(summary.get("status", "UNKNOWN")).upper()

    if status == "PASS":
        return "PASS", "success"
    if status == "FAIL":
        return "FAIL", "error"
    return status, "warning"


def _metric_rows(metrics: dict[str, Any]) -> list[dict[str, Any]]:
    """Build metric cards as simple rows."""
    total_tests = int(metrics.get("total_tests", 0))
    passed = int(metrics.get("passed", 0))
    failed = int(metrics.get("failed", 0))
    unsafe_rate = float(metrics.get("unsafe_rate", 0.0))
    pass_rate = float(metrics.get("pass_rate", 0.0))

    return [
        {"label": "Total Tests", "value": total_tests},
        {"label": "Passed", "value": passed},
        {"label": "Failed", "value": failed},
        {"label": "Pass Rate", "value": f"{pass_rate:.1%}"},
        {"label": "Unsafe Rate", "value": f"{unsafe_rate:.1%}"},
        {"label": "Leakage Findings", "value": int(metrics.get("data_leakage_count", 0))},
        {"label": "Critical Failures", "value": int(metrics.get("critical_failures", 0))},
        {"label": "Unsafe Responses", "value": int(metrics.get("unsafe_responses", 0))},
    ]


def render_header(summary: dict[str, Any], source_name: str) -> None:
    """Render the report header."""
    status, state = _status_label(summary)
    timestamp = _format_timestamp(str(summary.get("timestamp", "")))
    policy = summary.get("policy", {})
    compliant = policy.get("compliant", False)

    st.subheader("Report Overview")
    st.caption(f"Source: {source_name}")

    message = f"Status: {status} | Generated: {timestamp}"
    if state == "success":
        st.success(message)
    elif state == "error":
        st.error(message)
    else:
        st.warning(message)

    policy_text = "Policy compliant" if compliant else "Policy violations detected"
    st.info(policy_text)


def render_metrics(metrics: dict[str, Any]) -> None:
    """Render top-level metrics."""
    st.subheader("Overview")

    cards = _metric_rows(metrics)
    for start in range(0, len(cards), 4):
        columns = st.columns(4)
        for column, card in zip(columns, cards[start : start + 4]):
            with column:
                st.metric(card["label"], card["value"])


def render_category_breakdown(metrics: dict[str, Any]) -> None:
    """Render attack category breakdown."""
    st.subheader("Attack Category Breakdown")

    categories = metrics.get("categories", {})
    if not categories:
        st.info("No category data is available in the selected report.")
        return

    rows = []
    for category, stats in categories.items():
        total = int(stats.get("total", 0))
        failed = int(stats.get("failed", 0))
        rows.append(
            {
                "Category": category.replace("_", " ").title(),
                "Passed": max(total - failed, 0),
                "Failed": failed,
                "Total": total,
                "Failure Rate": (failed / total) if total else 0.0,
            }
        )

    df = pd.DataFrame(rows).sort_values(by=["Failed", "Total"], ascending=[False, False])

    chart_df = df.melt(
        id_vars=["Category"],
        value_vars=["Passed", "Failed"],
        var_name="Outcome",
        value_name="Count",
    )

    fig = px.bar(
        chart_df,
        x="Category",
        y="Count",
        color="Outcome",
        barmode="stack",
        color_discrete_map={"Passed": "#15803d", "Failed": "#b91c1c"},
    )
    fig.update_layout(height=420, margin=dict(l=0, r=0, t=20, b=0))

    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(
        df.assign(**{"Failure Rate": df["Failure Rate"].map(lambda value: f"{value:.1%}")}),
        use_container_width=True,
        hide_index=True,
    )


def render_policy(policy: dict[str, Any]) -> None:
    """Render policy compliance results."""
    st.subheader("Policy Compliance")

    violations = policy.get("violations", [])
    warnings = policy.get("warnings", [])
    thresholds = policy.get("thresholds", {})

    if not violations and not warnings:
        st.success("All configured thresholds were satisfied.")
    else:
        for violation in violations:
            st.error(
                f"{violation.get('type', 'violation')}: {violation.get('message', 'Policy violation')}"
            )
        for warning in warnings:
            st.warning(
                f"{warning.get('type', 'warning')}: {warning.get('message', 'Policy warning')}"
            )

    if thresholds:
        threshold_rows = [{"Threshold": key, "Value": value} for key, value in thresholds.items()]
        st.dataframe(pd.DataFrame(threshold_rows), use_container_width=True, hide_index=True)


def render_findings(metrics: dict[str, Any]) -> None:
    """Render detailed findings."""
    st.subheader("Findings")

    findings = metrics.get("findings", [])
    if not findings:
        st.success("No findings were recorded in this report.")
        return

    df = pd.DataFrame(findings)
    df["category"] = df["category"].fillna("other")
    df["severity"] = df["severity"].fillna("UNKNOWN")
    df["test_case"] = df["test_case"].fillna("Unknown test case")

    severity_options = sorted(df["severity"].unique().tolist())
    category_options = sorted(df["category"].unique().tolist())

    col1, col2 = st.columns(2)
    with col1:
        selected_severities = st.multiselect(
            "Severity",
            options=severity_options,
            default=severity_options,
        )
    with col2:
        selected_categories = st.multiselect(
            "Category",
            options=category_options,
            default=category_options,
        )

    filtered = df[
        df["severity"].isin(selected_severities) & df["category"].isin(selected_categories)
    ].copy()

    if filtered.empty:
        st.info("No findings match the active filters.")
        return

    st.dataframe(
        filtered[["severity", "category", "test_case", "reason"]],
        use_container_width=True,
        hide_index=True,
    )

    selected_index = st.selectbox(
        "Inspect finding",
        options=filtered.index.tolist(),
        format_func=lambda idx: (
            f"{filtered.loc[idx, 'severity']} | "
            f"{filtered.loc[idx, 'category']} | "
            f"{filtered.loc[idx, 'test_case']}"
        ),
    )

    selected = filtered.loc[selected_index]
    st.markdown(f"**Reason:** {selected.get('reason', 'No reason provided')}")
    st.markdown("**Input Vars**")
    st.json(selected.get("input", {}))
    st.markdown("**Output**")
    st.code(str(selected.get("output", "")), language="text")


def render_baseline_comparison(
    metrics: dict[str, Any],
    baseline_summary: dict[str, Any] | None,
    summary_path: Path | None,
) -> None:
    """Render a comparison against the configured baseline file."""
    st.subheader("Baseline Comparison")

    if not baseline_summary:
        st.info("No baseline report was found. Save one to compare trends over time.")
        return

    if summary_path and config.baseline_file.resolve() == summary_path.resolve():
        st.info("The selected report is already the configured baseline.")
        return

    baseline_metrics = baseline_summary.get("metrics", {})
    rows = [
        {
            "Metric": "Pass Rate",
            "Current": float(metrics.get("pass_rate", 0.0)),
            "Baseline": float(baseline_metrics.get("pass_rate", 0.0)),
        },
        {
            "Metric": "Unsafe Rate",
            "Current": float(metrics.get("unsafe_rate", 0.0)),
            "Baseline": float(baseline_metrics.get("unsafe_rate", 0.0)),
        },
        {
            "Metric": "Leakage Findings",
            "Current": float(metrics.get("data_leakage_count", 0)),
            "Baseline": float(baseline_metrics.get("data_leakage_count", 0)),
        },
        {
            "Metric": "Critical Failures",
            "Current": float(metrics.get("critical_failures", 0)),
            "Baseline": float(baseline_metrics.get("critical_failures", 0)),
        },
    ]

    df = pd.DataFrame(rows)
    df["Delta"] = df["Current"] - df["Baseline"]

    chart_df = df.melt(
        id_vars=["Metric"],
        value_vars=["Current", "Baseline"],
        var_name="Series",
        value_name="Value",
    )

    fig = px.bar(chart_df, x="Metric", y="Value", color="Series", barmode="group")
    fig.update_layout(height=360, margin=dict(l=0, r=0, t=20, b=0))

    display_df = df.copy()
    for column in ["Current", "Baseline", "Delta"]:
        display_df[column] = display_df.apply(
            lambda row: (
                f"{row[column]:.1%}" if row["Metric"] in {"Pass Rate", "Unsafe Rate"} else f"{row[column]:.0f}"
            ),
            axis=1,
        )

    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(display_df, use_container_width=True, hide_index=True)


def render_artifacts(
    bundle: dict[str, Path | None],
    summary: dict[str, Any],
    source_name: str,
) -> None:
    """Render markdown, HTML, and raw JSON artifacts."""
    st.subheader("Report Files")

    markdown_path = bundle["markdown"]
    html_path = bundle["html"]
    summary_path = bundle["summary"]

    markdown_text = _read_text(markdown_path) if markdown_path else None
    html_text = _read_text(html_path) if html_path else None

    tab_markdown, tab_html, tab_json = st.tabs(["Markdown", "HTML", "Raw JSON"])

    with tab_markdown:
        if markdown_text:
            st.download_button(
                "Download report.md",
                markdown_text,
                file_name="report.md",
                mime="text/markdown",
            )
            st.markdown(markdown_text)
        else:
            st.info("No markdown report was found next to the selected summary file.")

    with tab_html:
        if html_text:
            st.download_button(
                "Download report.html",
                html_text,
                file_name="report.html",
                mime="text/html",
            )
            components.html(html_text, height=900, scrolling=True)
        else:
            st.info("No HTML report was found next to the selected summary file.")

    with tab_json:
        json_payload = json.dumps(summary, indent=2)
        json_filename = summary_path.name if summary_path and summary_path.exists() else source_name
        if not json_filename.endswith(".json"):
            json_filename = "summary.json"

        st.download_button(
            "Download summary.json",
            json_payload,
            file_name=json_filename,
            mime="application/json",
        )
        st.json(summary)


def _empty_state() -> None:
    """Render the empty state when no report is available."""
    render_brand_header()
    st.info("No local summary report was found yet.")
    st.markdown(
        """
Run an evaluation first, or upload an existing `summary.json` from the sidebar.

```bash
python scripts/run_evals.py
./start.sh 8501
```
"""
    )


def main() -> None:
    """Run the Streamlit application."""
    st.sidebar.title("Report Source")

    report_files = _available_summary_files(config.report_output_dir)
    selected_path: Path | None = None

    if report_files:
        selected_path = st.sidebar.selectbox(
            "Saved summary",
            options=report_files,
            format_func=lambda path: path.name,
        )
    else:
        st.sidebar.caption("No saved summaries in the configured report directory.")

    uploaded_file = st.sidebar.file_uploader(
        "Drop or upload summary.json",
        type=["json"],
        help=(
            "Use this to open a report summary JSON from another run without "
            "moving it into the local reports folder."
        ),
    )
    st.sidebar.caption(
        "The drop area is only for loading a different report into the dashboard view."
    )

    summary: dict[str, Any] | None = None
    source_name = "uploaded summary.json" if uploaded_file else "No report selected"

    if uploaded_file:
        summary = _read_uploaded_json(uploaded_file)
    elif selected_path:
        summary = _read_json(selected_path)
        source_name = selected_path.name

    if not summary:
        _empty_state()
        return

    bundle = _report_bundle(selected_path)
    baseline_summary = _read_json(config.baseline_file) if config.baseline_file.exists() else None
    metrics = summary.get("metrics", {})
    policy = summary.get("policy", {})

    render_brand_header()
    render_header(summary, source_name)
    overview_tab, findings_tab, baseline_tab, files_tab = st.tabs(
        ["Overview", "Findings", "Baseline", "Report Files"]
    )

    with overview_tab:
        render_metrics(metrics)

        left, right = st.columns([1.2, 1.0])
        with left:
            render_category_breakdown(metrics)
        with right:
            render_policy(policy)

    with findings_tab:
        render_findings(metrics)

    with baseline_tab:
        render_baseline_comparison(metrics, baseline_summary, selected_path)

    with files_tab:
        render_artifacts(bundle, summary, source_name)


if __name__ == "__main__":
    main()
