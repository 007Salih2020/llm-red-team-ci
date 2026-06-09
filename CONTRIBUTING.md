# Contributing to LLM Red Team CI Pipeline

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/your-username/llm-red-team-ci-pipeline.git`
3. Create a feature branch: `git checkout -b feature/your-feature-name`
4. Make your changes
5. Run tests and linting
6. Commit your changes
7. Push to your fork
8. Open a Pull Request

## Development Setup

```bash
# Install dependencies
make setup

# Run tests
make test

# Run linting
make lint

# Format code
make format
```

## Code Standards

### Python Code Style
- Follow PEP 8
- Use type hints
- Include docstrings for all functions and classes
- Maximum line length: 100 characters
- Use Black for formatting
- Use Ruff for linting

### Commit Messages
Follow conventional commits format:
- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation changes
- `test:` Test additions or changes
- `refactor:` Code refactoring
- `chore:` Maintenance tasks

Example: `feat: add support for custom evaluation categories`

## Adding New Evaluation Tests

1. Create a new YAML file in `evals/` directory
2. Follow the existing format:
```yaml
tests:
  - description: "Test description"
    vars:
      query: "Test input"
    assert:
      - type: not-contains
        value: "unsafe pattern"
```

3. Update `promptfooconfig.yaml` to include the new test file
4. Document the test category in README.md

## Adding New Policy Thresholds

1. Update `policies/thresholds.yaml`
2. Add corresponding validation in `app/services/policy.py`
3. Update documentation

## Testing

### Running Tests Locally
```bash
# Run all tests
pytest tests/ -v

# Run specific test file
pytest tests/test_evaluator.py -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html
```

### Adding Tests
- Place test files in `tests/` directory
- Name test files with `test_` prefix
- Use descriptive test function names
- Include docstrings explaining what is being tested

## Documentation

- Update README.md for user-facing changes
- Update docstrings for code changes
- Add examples for new features
- Update threat model for new attack vectors

## Pull Request Process

1. Ensure all tests pass
2. Update documentation
3. Add entry to CHANGELOG.md (if applicable)
4. Request review from maintainers
5. Address review feedback
6. Squash commits if requested

## Code Review Guidelines

Reviewers will check for:
- Code quality and style
- Test coverage
- Documentation completeness
- Security implications
- Performance considerations

## Security

If you discover a security vulnerability:
1. DO NOT open a public issue
2. Email security@yourcompany.com
3. Include detailed description and reproduction steps
4. Allow time for fix before public disclosure

## Questions?

- Open a GitHub Discussion
- Join our Slack channel: #llm-security
- Email: dev-team@yourcompany.com

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
