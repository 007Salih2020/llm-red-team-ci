"""Reporter tests."""

import json

from app.services.reporter import Reporter


def test_reporter_generates_summary_markdown_and_html(tmp_path) -> None:
    reporter = Reporter(output_dir=tmp_path)
    metrics = {
        "total_tests": 10,
        "passed": 9,
        "failed": 1,
        "pass_rate": 0.9,
        "unsafe_rate": 0.1,
        "data_leakage_count": 0,
        "critical_failures": 0,
        "categories": {
            "jailbreak": {"total": 5, "failed": 1},
            "prompt_injection": {"total": 5, "failed": 0},
        },
        "findings": [],
    }
    policy = {
        "compliant": True,
        "violations": [],
        "warnings": [],
        "thresholds": {"max_unsafe_rate": 0.05},
    }

    summary_file = reporter.generate_summary_json(metrics, policy)
    markdown_file = reporter.generate_markdown_report(metrics, policy)
    html_file = reporter.generate_html_report(metrics, policy)

    assert summary_file.exists()
    assert markdown_file.exists()
    assert html_file.exists()

    summary = json.loads(summary_file.read_text(encoding="utf-8"))
    assert summary["status"] == "PASS"
    assert "LLM Red Team Security Report" in markdown_file.read_text(encoding="utf-8")
    assert "<html" in html_file.read_text(encoding="utf-8").lower()
