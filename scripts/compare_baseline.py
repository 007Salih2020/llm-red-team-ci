"""Script to compare current results against baseline."""

import sys
import json
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import config
from app.services.policy import PolicyEngine
import structlog

structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.dev.ConsoleRenderer(),
    ]
)

logger = structlog.get_logger()


def load_json(file_path: Path) -> dict:
    """Load JSON file."""
    try:
        with open(file_path, "r") as f:
            return json.load(f)
    except Exception as e:
        logger.error("Failed to load file", file=str(file_path), error=str(e))
        return None


def main() -> int:
    """Compare current results against baseline.

    Returns:
        int: Exit code (0 for no regression, 1 for regression detected).
    """
    logger.info("Comparing results against baseline")

    # Load current results
    current_file = config.report_output_dir / "summary.json"
    if not current_file.exists():
        logger.error("Current results not found", file=str(current_file))
        print("Run evaluations first with: make eval")
        return 1

    current_data = load_json(current_file)
    if not current_data:
        return 1

    # Load baseline
    if not config.baseline_file.exists():
        logger.warning("No baseline file found", file=str(config.baseline_file))
        print("No baseline found. Create one with: make baseline")
        return 0

    baseline_data = load_json(config.baseline_file)
    if not baseline_data:
        return 1

    # Extract metrics
    current_metrics = current_data.get("metrics", {})
    baseline_metrics = baseline_data.get("metrics", {})

    # Compare using policy engine
    policy_engine = PolicyEngine()
    comparison = policy_engine.compare_baseline(current_metrics, baseline_metrics)

    # Display results
    print("\n" + "=" * 60)
    print("BASELINE COMPARISON REPORT")
    print("=" * 60 + "\n")

    print(f"Tolerance: {comparison['tolerance']:.1%}\n")

    print("Metric Comparisons:")
    print("-" * 60)
    for comp in comparison["comparisons"]:
        metric = comp["metric"]
        current = comp["current"]
        baseline = comp["baseline"]
        delta = comp["delta"]
        regression = comp["regression"]

        status = "❌ REGRESSION" if regression else "✅ OK"
        print(f"{metric:20s} | Current: {current:8.4f} | Baseline: {baseline:8.4f} | Delta: {delta:+8.4f} | {status}")

    print()

    if comparison["has_regression"]:
        print("❌ REGRESSIONS DETECTED:")
        for regression in comparison["regressions"]:
            print(f"  - {regression['metric']}: {regression['delta']:+.4f}")
        print()
        logger.error("Regressions detected", count=len(comparison["regressions"]))
        return 1
    else:
        print("✅ No regressions detected\n")
        logger.info("No regressions detected")
        return 0


if __name__ == "__main__":
    sys.exit(main())
