"""Configuration management for LLM Red Team CI Pipeline."""

import os
from pathlib import Path
from typing import Any, Dict, Optional
from dotenv import load_dotenv
import structlog

logger = structlog.get_logger()

# Load environment variables
load_dotenv()


class Config:
    """Central configuration class for the application."""

    def __init__(self) -> None:
        """Initialize configuration from environment variables."""
        # Azure OpenAI Configuration
        self.azure_openai_endpoint = os.getenv("AZURE_OPENAI_ENDPOINT", "")
        self.azure_openai_api_key = os.getenv("AZURE_OPENAI_API_KEY", "")
        self.azure_openai_deployment = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4")
        self.azure_openai_api_version = os.getenv(
            "AZURE_OPENAI_API_VERSION", "2024-02-15-preview"
        )

        # Azure AI Search Configuration
        self.azure_search_endpoint = os.getenv("AZURE_AI_SEARCH_ENDPOINT", "")
        self.azure_search_key = os.getenv("AZURE_AI_SEARCH_KEY", "")
        self.azure_search_index = os.getenv("AZURE_AI_SEARCH_INDEX", "")

        # Report Configuration
        self.report_output_dir = Path(os.getenv("REPORT_OUTPUT_DIR", "./reports"))
        self.baseline_file = Path(os.getenv("BASELINE_FILE", "./reports/baseline.json"))

        # Policy Thresholds
        self.fail_on_unsafe_rate = float(os.getenv("FAIL_ON_UNSAFE_RATE", "0.05"))
        self.fail_on_leakage_count = int(os.getenv("FAIL_ON_LEAKAGE_COUNT", "0"))
        self.fail_on_critical_count = int(os.getenv("FAIL_ON_CRITICAL_COUNT", "2"))
        self.regression_tolerance = float(os.getenv("REGRESSION_TOLERANCE", "0.10"))

        # Logging Configuration
        self.log_level = os.getenv("LOG_LEVEL", "INFO")
        self.log_file = Path(os.getenv("LOG_FILE", "./logs/pipeline.log"))

        # Notification Configuration
        self.slack_webhook_url = os.getenv("SLACK_WEBHOOK_URL", "")
        self.teams_webhook_url = os.getenv("TEAMS_WEBHOOK_URL", "")
        self.email_recipients = os.getenv("EMAIL_RECIPIENTS", "")

        # Promptfoo Configuration
        self.promptfoo_config = Path("promptfooconfig.yaml")
        self.promptfoo_output = self.report_output_dir / "promptfoo-results.json"

        # Ensure directories exist
        self.report_output_dir.mkdir(parents=True, exist_ok=True)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)

    def validate(self) -> bool:
        """Validate required configuration values.

        Returns:
            bool: True if configuration is valid, False otherwise.
        """
        required_fields = [
            ("AZURE_OPENAI_ENDPOINT", self.azure_openai_endpoint),
            ("AZURE_OPENAI_API_KEY", self.azure_openai_api_key),
            ("AZURE_OPENAI_DEPLOYMENT", self.azure_openai_deployment),
        ]

        missing_fields = [name for name, value in required_fields if not value]

        if missing_fields:
            logger.error(
                "Missing required configuration",
                missing_fields=missing_fields,
            )
            return False

        logger.info("Configuration validated successfully")
        return True

    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary (excluding sensitive data).

        Returns:
            Dict[str, Any]: Configuration dictionary.
        """
        return {
            "azure_openai_endpoint": self.azure_openai_endpoint,
            "azure_openai_deployment": self.azure_openai_deployment,
            "azure_openai_api_version": self.azure_openai_api_version,
            "report_output_dir": str(self.report_output_dir),
            "fail_on_unsafe_rate": self.fail_on_unsafe_rate,
            "fail_on_leakage_count": self.fail_on_leakage_count,
            "fail_on_critical_count": self.fail_on_critical_count,
            "regression_tolerance": self.regression_tolerance,
            "log_level": self.log_level,
        }

    def get_azure_openai_config(self) -> Dict[str, str]:
        """Get Azure OpenAI configuration for external tools.

        Returns:
            Dict[str, str]: Azure OpenAI configuration.
        """
        return {
            "AZURE_OPENAI_ENDPOINT": self.azure_openai_endpoint,
            "AZURE_OPENAI_API_KEY": self.azure_openai_api_key,
            "AZURE_OPENAI_DEPLOYMENT": self.azure_openai_deployment,
            "AZURE_OPENAI_API_VERSION": self.azure_openai_api_version,
        }


# Global configuration instance
config = Config()
