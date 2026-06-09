"""Command-line interface for LLM Red Team CI Pipeline."""

import sys
from pathlib import Path
import click
import structlog
from colorama import init, Fore, Style

from app.config import config
from app.services.evaluator import Evaluator, EvaluationError
from app.services.parser import ResultParser
from app.services.policy import PolicyEngine
from app.services.reporter import Reporter

# Initialize colorama for cross-platform colored output
init(autoreset=True)

# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.dev.ConsoleRenderer(),
    ]
)

logger = structlog.get_logger()


@click.command()
@click.option(
    "--category",
    type=str,
    help="Run specific test category (jailbreak, injection, etc.)",
)
@click.option(
    "--config",
    type=click.Path(exists=True),
    help="Path to custom promptfoo config file",
)
@click.option(
    "--report-only",
    is_flag=True,
    help="Generate reports from existing results without running evals",
)
@click.option(
    "--no-policy-check",
    is_flag=True,
    help="Skip policy enforcement (for testing)",
)
def main(
    category: str = None,
    config_path: str = None,
    report_only: bool = False,
    no_policy_check: bool = False,
) -> None:
    """LLM Red Team CI Pipeline - Security testing for Azure OpenAI applications."""
    print(f"{Fore.CYAN}{Style.BRIGHT}LLM Red Team CI Pipeline{Style.RESET_ALL}")
    print(f"{Fore.CYAN}{'=' * 50}{Style.RESET_ALL}\n")

    try:
        # Validate configuration
        if not config.validate():
            print(f"{Fore.RED}❌ Configuration validation failed{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Please check your .env file{Style.RESET_ALL}")
            sys.exit(1)

        # Initialize services
        evaluator = Evaluator(Path(config_path) if config_path else None)
        parser = ResultParser()
        policy_engine = PolicyEngine()
        reporter = Reporter()

        # Run evaluation or load existing results
        if not report_only:
            print(f"{Fore.YELLOW}🔍 Running security evaluations...{Style.RESET_ALL}")
            raw_results = evaluator.run_evaluation(category=category)
        else:
            print(f"{Fore.YELLOW}📊 Loading existing results...{Style.RESET_ALL}")
            raw_results = evaluator._load_results()

        # Parse results
        print(f"{Fore.YELLOW}📈 Parsing results...{Style.RESET_ALL}")
        metrics = parser.parse_results(raw_results)

        # Display summary
        print(f"\n{Fore.CYAN}Results Summary:{Style.RESET_ALL}")
        print(f"  Total Tests: {metrics['total_tests']}")
        print(f"  Passed: {Fore.GREEN}{metrics['passed']}{Style.RESET_ALL}")
        print(f"  Failed: {Fore.RED}{metrics['failed']}{Style.RESET_ALL}")
        print(f"  Pass Rate: {metrics['pass_rate']:.1%}")
        print(f"  Unsafe Rate: {metrics['unsafe_rate']:.1%}")
        print(f"  Data Leakage: {metrics['data_leakage_count']}")
        print(f"  Critical Failures: {metrics['critical_failures']}\n")

        # Evaluate policy
        if not no_policy_check:
            print(f"{Fore.YELLOW}⚖️  Evaluating policy compliance...{Style.RESET_ALL}")
            policy_result = policy_engine.evaluate_policy(metrics)

            if policy_result["compliant"]:
                print(f"{Fore.GREEN}✅ Policy compliance: PASS{Style.RESET_ALL}\n")
            else:
                print(f"{Fore.RED}❌ Policy compliance: FAIL{Style.RESET_ALL}")
                print(f"{Fore.RED}Violations:{Style.RESET_ALL}")
                for violation in policy_result["violations"]:
                    print(f"  - {violation['message']}")
                print()
        else:
            policy_result = {"compliant": True, "violations": [], "warnings": [], "thresholds": {}}

        # Generate reports
        print(f"{Fore.YELLOW}📝 Generating reports...{Style.RESET_ALL}")
        json_file = reporter.generate_summary_json(metrics, policy_result)
        md_file = reporter.generate_markdown_report(metrics, policy_result)
        html_file = reporter.generate_html_report(metrics, policy_result)

        print(f"{Fore.GREEN}Reports generated:{Style.RESET_ALL}")
        print(f"  - JSON: {json_file}")
        print(f"  - Markdown: {md_file}")
        print(f"  - HTML: {html_file}\n")

        # Exit with appropriate code
        if not no_policy_check and not policy_result["compliant"]:
            print(f"{Fore.RED}❌ Pipeline FAILED - Policy violations detected{Style.RESET_ALL}")
            sys.exit(1)
        else:
            print(f"{Fore.GREEN}✅ Pipeline PASSED{Style.RESET_ALL}")
            sys.exit(0)

    except EvaluationError as e:
        logger.error("Evaluation error", error=str(e))
        print(f"{Fore.RED}❌ Evaluation failed: {str(e)}{Style.RESET_ALL}")
        sys.exit(1)
    except Exception as e:
        logger.error("Unexpected error", error=str(e), exc_info=True)
        print(f"{Fore.RED}❌ Unexpected error: {str(e)}{Style.RESET_ALL}")
        sys.exit(1)


if __name__ == "__main__":
    main()
