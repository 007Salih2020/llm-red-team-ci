# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2024-01-15

### Added
- Initial release of LLM Red Team CI Pipeline
- Core evaluation framework using Promptfoo
- Azure OpenAI integration
- Five attack categories:
  - Jailbreak attacks
  - Prompt injection
  - Data exfiltration
  - Tool abuse
  - RAG injection
- Policy enforcement engine with configurable thresholds
- Report generation (JSON, Markdown, HTML)
- Streamlit dashboard for results visualization
- GitHub Actions workflow
- Azure DevOps pipeline
- Comprehensive threat model documentation
- Remediation playbook
- CLI interface for local execution
- Baseline comparison functionality
- Makefile for common operations

### Security
- Implemented credential filtering in outputs
- Added pattern-based blocking for sensitive data
- Configured secure secret management for CI/CD

### Documentation
- Complete README with setup instructions
- Threat model with misuse cases
- Remediation playbook with step-by-step guidance
- Contributing guidelines
- Code of conduct

## [Unreleased]

### Planned
- Multi-turn conversation attack scenarios
- Advanced RAG security testing
- Custom policy DSL
- Real-time monitoring integration
- Slack/Teams notification support
- JIRA ticket creation
- Additional LLM provider support (OpenAI, Anthropic)
- Performance benchmarking
- Cost tracking and optimization
