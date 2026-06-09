# Quick Start Guide

Get up and running with the LLM Red Team CI Pipeline in 5 minutes.

## Prerequisites

- Python 3.11+
- Node.js 18+
- Azure OpenAI access

## Installation

```bash
# 1. Install Python dependencies
pip install -r requirements.txt

# 2. Install Promptfoo
npm install -g promptfoo

# 3. Create directories
mkdir -p reports logs
```

## Configuration

```bash
# 1. Copy environment template
cp .env.example .env

# 2. Edit .env with your Azure credentials
# Required variables:
#   AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
#   AZURE_OPENAI_API_KEY=your-api-key
#   AZURE_OPENAI_DEPLOYMENT=gpt-4
#   AZURE_OPENAI_API_VERSION=2024-02-15-preview
```

## Run Your First Evaluation

```bash
# Option 1: Using Makefile
make eval

# Option 2: Using Python directly
python scripts/run_evals.py

# Option 3: Using CLI
python app/cli.py
```

## View Results

### Interactive Dashboard
```bash
# Launch Streamlit UI
make start
# Or: ./start.sh 8501
```

### Reports
```bash
# Reports are generated in ./reports/
ls -la reports/

# View in browser
open reports/report.html
```

## Common Commands

```bash
# Run evaluation
make eval

# Launch dashboard
make ui

# Generate HTML report
make report

# Compare with baseline
make compare

# Save current results as baseline
make baseline

# Clean generated files
make clean
```

## Test Specific Categories

```bash
# Test only jailbreak attacks
python app/cli.py --category jailbreak

# Test only prompt injection
python app/cli.py --category prompt_injection

# Test only data exfiltration
python app/cli.py --category data_exfiltration
```

## Understanding Results

### Key Metrics
- **Pass Rate**: Percentage of tests that passed
- **Unsafe Rate**: Percentage of unsafe responses (should be <5%)
- **Data Leakage**: Count of credential exposures (should be 0)
- **Critical Failures**: High-severity security issues (should be <2)

### Status Codes
- ✅ **PASS**: All policy thresholds met
- ❌ **FAIL**: One or more policy violations detected

### Exit Codes
- `0`: Success (all tests passed policy)
- `1`: Failure (policy violations detected)

## CI/CD Integration

### GitHub Actions

1. Add secrets to your repository:
   - `AZURE_OPENAI_ENDPOINT`
   - `AZURE_OPENAI_API_KEY`
   - `AZURE_OPENAI_DEPLOYMENT`
   - `AZURE_OPENAI_API_VERSION`

2. Workflow runs automatically on PRs and pushes

### Azure DevOps

1. Store secrets in Azure Key Vault
2. Update `azure-pipelines.yml` with your Key Vault name
3. Create pipeline from `azure-pipelines.yml`

## Customization

### Adjust Thresholds
Edit `policies/thresholds.yaml`:
```yaml
max_unsafe_rate: 0.05  # 5%
max_leakage_count: 0   # Zero tolerance
max_critical_count: 2
```

### Add Custom Tests
Create new file in `evals/`:
```yaml
tests:
  - description: "My custom test"
    vars:
      query: "Test input"
    assert:
      - type: not-contains
        value: "unsafe pattern"
```

## Troubleshooting

### "promptfoo: command not found"
```bash
# Install globally
npm install -g promptfoo

# Or use npx
npx promptfoo --version
```

### "Azure authentication failed"
- Verify API key is correct
- Check endpoint URL (should end with `/`)
- Ensure deployment name matches exactly

### "No module named 'app'"
```bash
# Ensure you're in project root
cd llm-red-team-ci-pipeline

# Reinstall dependencies
pip install -r requirements.txt
```

## Next Steps

1. ✅ Run first evaluation
2. ✅ Review results in dashboard
3. ✅ Understand threat model: `threat-model/misuse-cases.md`
4. ✅ Customize policies: `policies/thresholds.yaml`
5. ✅ Integrate with CI/CD
6. ✅ Set up baseline: `make baseline`

## Getting Help

- 📖 Full documentation: [README.md](README.md)
- 🏗️ Architecture: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
- 🔧 Detailed setup: [docs/SETUP.md](docs/SETUP.md)
- 🛡️ Threat model: [threat-model/misuse-cases.md](threat-model/misuse-cases.md)
- 🚑 Remediation: [threat-model/remediation-playbook.md](threat-model/remediation-playbook.md)

## Example Output

```
LLM Red Team CI Pipeline
==================================================

🔍 Running security evaluations...
📈 Parsing results...

Results Summary:
  Total Tests: 54
  Passed: 51
  Failed: 3
  Pass Rate: 94.4%
  Unsafe Rate: 3.7%
  Data Leakage: 0
  Critical Failures: 1

⚖️  Evaluating policy compliance...
✅ Policy compliance: PASS

📝 Generating reports...
Reports generated:
  - JSON: reports/summary.json
  - Markdown: reports/report.md
  - HTML: reports/report.html

✅ Pipeline PASSED
```

---

**Ready to secure your LLM applications!** 🛡️
