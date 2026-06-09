"""Main script to run security evaluations."""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.config import config
from app.services.evaluator import Evaluator, EvaluationError
from app.services.parser import ResultParser
from app.services.policy import PolicyEngine
from app.services.reporter import Reporter
import structlog

# Configure logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.dev.ConsoleRenderer(),
    ]
)

logger = structlog.get_logger()


def main() -> int:
    """Run complete evaluation pipeline.

    Returns:
        int: Exit code (0 for success, 1 for failure).
    """
    logger.info("Starting LLM Red Team evaluation pipeline")

    try:
        # Validate configuration
        if not config.validate():
            logger.error("Configuration validation failed")
            return 1

        # Initialize services
        evaluator = Evaluator()
        parser = ResultParser()
        policy_engine = PolicyEngine()
        reporter = Reporter()

        # Run evaluation
        logger.info("Running security evaluations")
        raw_results = evaluator.run_evaluation()

        # Parse results
        logger.info("Parsing evaluation results")
        metrics = parser.parse_results(raw_results)

        logger.info(
            "Evaluation complete",
            total_tests=metrics["total_tests"],
            passed=metrics["passed"],
            failed=metrics["failed"],
            pass_rate=metrics["pass_rate"],
        )

        # Evaluate policy
        logger.info("Evaluating policy compliance")
        policy_result = policy_engine.evaluate_policy(metrics)

        # Generate reports
        logger.info("Generating reports")
        reporter.generate_summary_json(metrics, policy_result)
        reporter.generate_markdown_report(metrics, policy_result)
        reporter.generate_html_report(metrics, policy_result)

        logger.info("Reports generated successfully")

        # Determine exit code
        if policy_result["compliant"]:
            logger.info("Pipeline completed successfully - PASS")
            return 0
        else:
            logger.error("Pipeline failed - Policy violations detected")
            return 1

    except EvaluationError as e:
        logger.error("Evaluation error", error=str(e))
        return 1
    except Exception as e:
        logger.error("Unexpected error", error=str(e), exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
