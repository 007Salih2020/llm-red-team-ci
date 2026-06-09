"""Script to export HTML report from existing results."""

import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import config
from app.services.reporter import Reporter
import structlog

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.dev.ConsoleRenderer(),
    ]
)

logger = structlog.get_logger()


def main() -> int:
    """Export HTML report from existing JSON results.

    Returns:
        int: Exit code (0 for success, 1 for failure).
    """
    logger.info("Exporting HTML report")

    # Load summary JSON
    summary_file = config.report_output_dir / "summary.json"

    if not summary_file.exists():
        logger.error("Summary file not found", file=str(summary_file))
        print("Run evaluations first with: make eval")
        return 1

    try:
        with open(summary_file, "r") as f:
            summary = json.load(f)

        metrics = summary.get("metrics", {})
        policy = summary.get("policy", {})

        # Generate HTML report
        reporter = Reporter()
        html_file = reporter.generate_html_report(metrics, policy)

        logger.info("HTML report generated", file=str(html_file))
        print(f"✅ HTML report generated: {html_file}")

        return 0

    except Exception as e:
        logger.error("Failed to generate HTML report", error=str(e))
        print(f"❌ Failed to generate HTML report: {str(e)}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
