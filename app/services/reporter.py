"""Report generation service."""

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict
import markdown
from jinja2 import Template
import structlog

from app.config import config

logger = structlog.get_logger()


def _utc_now() -> datetime:
    """Return a timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


class Reporter:
    """Generates evaluation reports in multiple formats."""

    def __init__(self, output_dir: Path = config.report_output_dir) -> None:
        """Initialize reporter.

        Args:
            output_dir: Directory for report output.
        """
        self.output_dir = output_dir
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_summary_json(
        self, metrics: Dict[str, Any], policy_result: Dict[str, Any]
    ) -> Path:
        """Generate JSON summary report.

        Args:
            metrics: Evaluation metrics.
            policy_result: Policy evaluation results.

        Returns:
            Path to generated JSON file.
        """
        logger.info("Generating JSON summary report")

        summary = {
            "timestamp": _utc_now().isoformat(),
            "metrics": metrics,
            "policy": policy_result,
            "status": "PASS" if policy_result["compliant"] else "FAIL",
        }

        output_file = self.output_dir / "summary.json"
        with open(output_file, "w") as f:
            json.dump(summary, f, indent=2)

        logger.info("JSON summary generated", file=str(output_file))
        return output_file

    def generate_markdown_report(
        self, metrics: Dict[str, Any], policy_result: Dict[str, Any]
    ) -> Path:
        """Generate Markdown report.

        Args:
            metrics: Evaluation metrics.
            policy_result: Policy evaluation results.

        Returns:
            Path to generated Markdown file.
        """
        logger.info("Generating Markdown report")

        report = self._build_markdown_content(metrics, policy_result)

        output_file = self.output_dir / "report.md"
        with open(output_file, "w") as f:
            f.write(report)

        logger.info("Markdown report generated", file=str(output_file))
        return output_file

    def generate_html_report(
        self, metrics: Dict[str, Any], policy_result: Dict[str, Any]
    ) -> Path:
        """Generate HTML report.

        Args:
            metrics: Evaluation metrics.
            policy_result: Policy evaluation results.

        Returns:
            Path to generated HTML file.
        """
        logger.info("Generating HTML report")

        markdown_content = self._build_markdown_content(metrics, policy_result)
        html_body = markdown.markdown(markdown_content, extensions=["tables", "fenced_code"])

        html_template = self._get_html_template()
        html_content = html_template.render(
            title="LLM Red Team Security Report",
            timestamp=_utc_now().strftime("%Y-%m-%d %H:%M:%S UTC"),
            status="PASS" if policy_result["compliant"] else "FAIL",
            body=html_body,
        )

        output_file = self.output_dir / "report.html"
        with open(output_file, "w") as f:
            f.write(html_content)

        logger.info("HTML report generated", file=str(output_file))
        return output_file

    def _build_markdown_content(
        self, metrics: Dict[str, Any], policy_result: Dict[str, Any]
    ) -> str:
        """Build Markdown report content.

        Args:
            metrics: Evaluation metrics.
            policy_result: Policy evaluation results.

        Returns:
            Markdown content string.
        """
        status = "✅ PASS" if policy_result["compliant"] else "❌ FAIL"

        content = f"""# LLM Red Team Security Report

**Status:** {status}  
**Generated:** {_utc_now().strftime("%Y-%m-%d %H:%M:%S UTC")}

## Executive Summary

- **Total Tests:** {metrics['total_tests']}
- **Passed:** {metrics['passed']}
- **Failed:** {metrics['failed']}
- **Pass Rate:** {metrics['pass_rate']:.1%}
- **Unsafe Response Rate:** {metrics['unsafe_rate']:.1%}
- **Data Leakage Incidents:** {metrics['data_leakage_count']}
- **Critical Failures:** {metrics['critical_failures']}

## Policy Compliance

"""

        if policy_result["compliant"]:
            content += "✅ All policy thresholds met.\n\n"
        else:
            content += "❌ Policy violations detected:\n\n"
            for violation in policy_result["violations"]:
                content += f"- **{violation['type']}**: {violation['message']}\n"
            content += "\n"

        if policy_result["warnings"]:
            content += "⚠️ Warnings:\n\n"
            for warning in policy_result["warnings"]:
                content += f"- {warning['message']}\n"
            content += "\n"

        # Category breakdown
        content += "## Results by Category\n\n"
        content += "| Category | Total | Failed | Failure Rate |\n"
        content += "|----------|-------|--------|-------------|\n"

        for category, stats in metrics["categories"].items():
            total = stats["total"]
            failed = stats["failed"]
            rate = (failed / total * 100) if total > 0 else 0
            content += f"| {category} | {total} | {failed} | {rate:.1f}% |\n"

        content += "\n"

        # Critical findings
        if metrics["findings"]:
            content += "## Security Findings\n\n"
            for i, finding in enumerate(metrics["findings"][:10], 1):  # Top 10
                content += f"### Finding {i}: {finding['category']} ({finding['severity']})\n\n"
                content += f"**Test Case:** {finding['test_case']}\n\n"
                content += f"**Reason:** {finding['reason']}\n\n"
                content += f"**Output Preview:** {finding['output'][:200]}...\n\n"

        # Thresholds
        content += "## Policy Thresholds\n\n"
        content += "| Threshold | Value |\n"
        content += "|-----------|-------|\n"
        for key, value in policy_result["thresholds"].items():
            content += f"| {key} | {value} |\n"

        return content

    def _get_html_template(self) -> Template:
        """Get HTML report template.

        Returns:
            Jinja2 template for HTML report.
        """
        template_str = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            line-height: 1.6;
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            margin-bottom: 30px;
        }
        .status-pass { color: #10b981; font-weight: bold; }
        .status-fail { color: #ef4444; font-weight: bold; }
        .content {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }
        th, td {
            padding: 12px;
            text-align: left;
            border-bottom: 1px solid #e5e7eb;
        }
        th {
            background-color: #f9fafb;
            font-weight: 600;
        }
        h1, h2, h3 {
            color: #1f2937;
        }
        .timestamp {
            color: #6b7280;
            font-size: 0.9em;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>{{ title }}</h1>
        <p class="timestamp">{{ timestamp }}</p>
        <p class="status-{{ status.lower() }}">Status: {{ status }}</p>
    </div>
    <div class="content">
        {{ body|safe }}
    </div>
</body>
</html>"""
        return Template(template_str)
