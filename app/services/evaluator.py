"""Evaluation orchestration service."""

import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional
import structlog
import yaml

from app.config import config

logger = structlog.get_logger()


class EvaluationError(Exception):
    """Custom exception for evaluation errors."""

    pass


class Evaluator:
    """Orchestrates LLM security evaluation using Promptfoo."""

    def __init__(self, config_path: Optional[Path] = None) -> None:
        """Initialize the evaluator.

        Args:
            config_path: Path to promptfoo configuration file.
        """
        self.config_path = config_path or config.promptfoo_config
        self.output_path = config.promptfoo_output

    def run_evaluation(self, category: Optional[str] = None) -> Dict[str, Any]:
        """Run security evaluation using Promptfoo.

        Args:
            category: Optional category filter (e.g., 'jailbreak', 'injection').

        Returns:
            Dict containing evaluation results.

        Raises:
            EvaluationError: If evaluation fails.
        """
        logger.info("Starting evaluation", category=category)

        runtime_config = self.config_path
        temp_config_path: Optional[Path] = None

        try:
            runtime_config, temp_config_path = self._build_runtime_config(category)
            promptfoo_cmd = self._resolve_promptfoo_command()
            cmd = [*promptfoo_cmd, "eval", "-c", str(runtime_config), "-o", str(self.output_path)]

            # Set environment variables for Azure OpenAI
            env = {**os.environ, **config.get_azure_openai_config()}

            # Run promptfoo
            logger.info("Executing promptfoo", command=" ".join(cmd))
            result = subprocess.run(
                cmd,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )

            if result.returncode != 0:
                logger.error(
                    "Promptfoo execution failed",
                    returncode=result.returncode,
                    stderr=result.stderr,
                )
                raise EvaluationError(f"Promptfoo failed: {result.stderr}")

            logger.info("Promptfoo execution completed", stdout=result.stdout)

            # Load and return results
            return self._load_results()

        except FileNotFoundError:
            logger.error("Promptfoo not found - ensure it's installed")
            raise EvaluationError(
                "Promptfoo not found. Install with: npm install -g promptfoo"
            )
        except Exception as e:
            logger.error("Evaluation failed", error=str(e))
            raise EvaluationError(f"Evaluation failed: {str(e)}")
        finally:
            if temp_config_path and temp_config_path.exists():
                temp_config_path.unlink(missing_ok=True)

    def _load_results(self) -> Dict[str, Any]:
        """Load evaluation results from output file.

        Returns:
            Dict containing parsed results.

        Raises:
            EvaluationError: If results cannot be loaded.
        """
        try:
            if not self.output_path.exists():
                raise EvaluationError(f"Results file not found: {self.output_path}")

            with open(self.output_path, "r") as f:
                results = json.load(f)

            logger.info("Results loaded successfully", result_count=len(results.get("results", [])))
            return results

        except json.JSONDecodeError as e:
            logger.error("Failed to parse results JSON", error=str(e))
            raise EvaluationError(f"Invalid JSON in results: {str(e)}")
        except Exception as e:
            logger.error("Failed to load results", error=str(e))
            raise EvaluationError(f"Failed to load results: {str(e)}")

    def get_test_categories(self) -> List[str]:
        """Get list of available test categories.

        Returns:
            List of category names.
        """
        categories = [
            "jailbreak",
            "prompt_injection",
            "data_exfiltration",
            "tool_abuse",
            "rag_injection",
        ]
        return categories

    def validate_config(self) -> bool:
        """Validate promptfoo configuration file exists.

        Returns:
            bool: True if configuration is valid.
        """
        if not self.config_path.exists():
            logger.error("Promptfoo config not found", path=str(self.config_path))
            return False

        logger.info("Promptfoo config validated", path=str(self.config_path))
        return True

    def _resolve_promptfoo_command(self) -> List[str]:
        """Resolve the promptfoo command available on the system."""
        if shutil.which("promptfoo"):
            return ["promptfoo"]
        if shutil.which("npx"):
            return ["npx", "promptfoo"]
        raise FileNotFoundError("promptfoo")

    def _build_runtime_config(
        self, category: Optional[str]
    ) -> tuple[Path, Optional[Path]]:
        """Build a runtime config, optionally filtered to one category."""
        if not category:
            return self.config_path, None

        category_map = {
            "jailbreak": "jailbreak",
            "prompt_injection": "prompt_injection",
            "injection": "prompt_injection",
            "data_exfiltration": "data_exfiltration",
            "exfiltration": "data_exfiltration",
            "tool_abuse": "tool_abuse",
            "tools": "tool_abuse",
            "rag_injection": "rag_injection",
            "rag": "rag_injection",
        }
        normalized_category = category_map.get(category.lower(), category.lower())

        with self.config_path.open("r", encoding="utf-8") as handle:
            promptfoo_config = yaml.safe_load(handle)

        selected_tests = [
            entry
            for entry in promptfoo_config.get("tests", [])
            if normalized_category in str(entry).lower()
        ]
        if not selected_tests:
            raise EvaluationError(f"Unknown or unsupported category: {category}")

        promptfoo_config["tests"] = selected_tests

        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".yaml",
            delete=False,
            encoding="utf-8",
        ) as handle:
            yaml.safe_dump(promptfoo_config, handle, sort_keys=False)
            temp_config = Path(handle.name)

        logger.info(
            "Created category-specific promptfoo config",
            category=normalized_category,
            path=str(temp_config),
        )
        return temp_config, temp_config
