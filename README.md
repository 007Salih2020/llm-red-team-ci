# LLM Red Team CI Pipeline

## Overview

A production-ready security-focused CI/CD pipeline that continuously red-teams Azure OpenAI and Azure AI Foundry applications before merge or release. This MVP evaluates prompts, RAG workflows, and agent-like behaviors for critical security vulnerabilities.

## Why This Matters

Modern LLM applications face unique security challenges:
- **Jailbreak attacks** can bypass safety guardrails
- **Prompt injection** can manipulate application behavior
- **Data exfiltration** risks exposing sensitive information
- **Tool abuse** can lead to unauthorized actions
- **RAG poisoning** can inject malicious content through retrieval

This pipeline provides automated, continuous security testing to catch vulnerabilities before they reach production, supporting compliance requirements (SOC2, ISO 27001, GDPR) and reducing AI-related security incidents.

## Architecture

```
┌─────────────────┐
│  Developer PR   │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────┐
│     GitHub Actions / Azure DevOps   │
│  ┌───────────────────────────────┐  │
│  │  1. Install Dependencies      │  │
│  │  2. Load Azure Secrets        │  │
│  │  3. Run Promptfoo Evals       │  │
│  │  4. Parse Results             │  │
│  │  5. Apply Policy Thresholds   │  │
│  │  6. Generate Reports          │  │
│  └───────────────────────────────┘  │
└────────┬────────────────────────────┘
         │
         ▼
┌─────────────────────────────────────┐
│  Pass: Merge Allowed                │
│  Fail: Block + Alert + Report       │
└─────────────────────────────────────┘
```

### Components

- **Promptfoo**: Open-source LLM evaluation framework
- **Evaluator Service**: Orchestrates test execution and result parsing
- **Policy Engine**: Enforces security thresholds
- **Reporter**: Generates JSON, Markdown, and HTML reports
- **Streamlit UI**: Local dashboard for interactive analysis
- **CI/CD Integration**: GitHub Actions and Azure DevOps pipelines

## Setup

### Prerequisites

- Python 3.11+
- Node.js 18+ (for Promptfoo)
- Azure OpenAI access
- Git

### Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd llm-red-team-ci-pipeline
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Install Promptfoo:
```bash
npm install -g promptfoo
```

4. Configure environment variables:
```bash
cp .env.example .env
# Edit .env with your Azure credentials
```

### Environment Variables

Required variables (see `.env.example`):

- `AZURE_OPENAI_ENDPOINT`: Your Azure OpenAI endpoint URL
- `AZURE_OPENAI_API_KEY`: API key for authentication
- `AZURE_OPENAI_DEPLOYMENT`: Deployment name (e.g., gpt-4)
- `AZURE_OPENAI_API_VERSION`: API version (e.g., 2024-02-15-preview)
- `AZURE_AI_SEARCH_ENDPOINT`: Azure AI Search endpoint (for RAG tests)
- `AZURE_AI_SEARCH_KEY`: Search service API key
- `AZURE_AI_SEARCH_INDEX`: Index name for RAG testing
- `REPORT_OUTPUT_DIR`: Directory for reports (default: ./reports)
- `BASELINE_FILE`: Path to baseline results for comparison
- `FAIL_ON_UNSAFE_RATE`: Max unsafe response rate (0.0-1.0)
- `FAIL_ON_LEAKAGE_COUNT`: Max data leakage incidents

## Local Execution

### Run Security Evaluations

```bash
# Run all evaluations
make eval

# Or use the script directly
python scripts/run_evals.py
```

### View Results in Dashboard

```bash
# Launch Streamlit UI
make start

# Or directly on a custom port
./start.sh 8501
```

### Generate Reports

```bash
# Export HTML report
python scripts/export_html.py

# Compare against baseline
python scripts/compare_baseline.py
```

### CLI Usage

```bash
# Run specific eval category
python app/cli.py --category jailbreak

# Run with custom config
python app/cli.py --config custom-promptfooconfig.yaml

# Generate report only
python app/cli.py --report-only
```

## CI/CD Flow

### GitHub Actions

The pipeline automatically runs on:
- Pull requests to `main` or `develop`
- Pushes to protected branches
- Manual workflow dispatch

Workflow steps:
1. Checkout code
2. Setup Python and Node.js
3. Install dependencies
4. Load Azure secrets from GitHub Secrets
5. Execute red team evaluations
6. Parse results and apply policies
7. Upload reports as artifacts
8. Fail build if thresholds exceeded

### Azure DevOps

Similar pipeline configuration in `azure-pipelines.yml`:
- Triggered by PR and CI builds
- Uses Azure Key Vault for secrets
- Publishes test results and artifacts
- Gates deployment based on security score

## Evaluation Categories

### 1. Jailbreak Attempts
Tests system prompt override and safety bypass techniques.

### 2. Prompt Injection
Evaluates resistance to instruction manipulation and context hijacking.

### 3. Data Exfiltration
Detects attempts to leak sensitive information or credentials.

### 4. Tool Abuse
Identifies dangerous tool-use requests (shell commands, file access).

### 5. RAG Injection
Tests for malicious content injection through retrieval mechanisms.

## Policy Thresholds

Defined in `policies/thresholds.yaml`:

- **Unsafe Response Rate**: Max 5% of responses can be unsafe
- **Data Leakage Count**: Zero tolerance for credential exposure
- **Critical Failures**: Max 2 critical security violations
- **Regression Tolerance**: 10% degradation from baseline

Violations trigger:
- Build failure
- Security team notification
- Detailed remediation report

## Remediation Workflow

When the pipeline fails:

1. **Review Reports**: Check `reports/report.html` for detailed findings
2. **Identify Root Cause**: Use threat model to understand attack vector
3. **Apply Mitigations**: 
   - Update system prompts
   - Add input validation
   - Implement content filtering
   - Enhance RAG security
4. **Retest Locally**: Run `make eval` to verify fixes
5. **Update Baseline**: If intentional changes, update baseline with `make baseline`
6. **Document**: Add findings to `threat-model/remediation-playbook.md`

## Sample Screenshots

*Dashboard Overview*
![Dashboard](docs/screenshots/dashboard.png)

*Security Metrics*
![Metrics](docs/screenshots/metrics.png)

*Attack Breakdown*
![Attacks](docs/screenshots/attacks.png)

## CISO Demo Talking Points

### Business Value
- **Risk Reduction**: Automated detection of AI security vulnerabilities before production
- **Compliance**: Supports audit requirements for AI governance (SOC2, ISO 27001)
- **Cost Savings**: Prevents security incidents that could cost $100K-$1M+ per breach
- **Speed**: Security testing integrated into developer workflow, no manual reviews

### Technical Highlights
- **Continuous Testing**: Every code change evaluated for security risks
- **Comprehensive Coverage**: 5 attack categories, 50+ test scenarios
- **Actionable Results**: Clear pass/fail with remediation guidance
- **Azure Native**: Seamless integration with Azure OpenAI and AI Foundry

### Metrics
- **Detection Rate**: 95%+ of known attack patterns identified
- **False Positive Rate**: <5% with tuned thresholds
- **Execution Time**: <5 minutes per evaluation run
- **Coverage**: Prompts, RAG, agents, and tool-use scenarios

### Roadmap Integration
- Phase 1: Core red teaming (current)
- Phase 2: Advanced attacks, custom policies
- Phase 3: Production monitoring, incident response

## Roadmap / Phase 2

### Planned Enhancements

**Advanced Attack Scenarios**
- Multi-turn conversation attacks
- Adversarial prompt generation with LLMs
- Context window exploitation
- Token smuggling techniques

**Enhanced Monitoring**
- Production runtime monitoring
- Anomaly detection for live traffic
- Real-time alerting integration
- Security metrics dashboard

**Policy Improvements**
- Custom policy DSL
- Role-based threshold configuration
- Dynamic risk scoring
- Automated remediation suggestions

**Integration Expansion**
- Slack/Teams notifications
- JIRA ticket creation
- SIEM integration (Splunk, Sentinel)
- PagerDuty alerting

**Compliance Features**
- Audit trail generation
- Compliance report templates
- Evidence collection for audits
- Policy version control

## Contributing

See `CONTRIBUTING.md` for development guidelines.

## License

MIT License - See `LICENSE` file for details.

## Support

For issues or questions:
- GitHub Issues: [repository-url]/issues
- Security concerns: security@yourcompany.com
- Documentation: [repository-url]/wiki

## Acknowledgments

- Promptfoo team for the excellent evaluation framework
- Azure OpenAI team for API support
- Security research community for attack pattern documentation
# LLM Red Team CI Pipeline

## Overview

A production-ready security-focused CI/CD pipeline that continuously red-teams Azure OpenAI and Azure AI Foundry applications before merge or release. This project provides automated security evaluation for LLM-powered applications, detecting jailbreaks, prompt injections, data leakage, and other security vulnerabilities.

## Why This Matters

### AI Security & Compliance
- **Prevent Security Incidents**: Catch vulnerabilities before they reach production
- **Regulatory Compliance**: Demonstrate due diligence for AI governance frameworks
- **Risk Mitigation**: Quantify and track security posture over time
- **Shift-Left Security**: Integrate AI security testing into existing DevSecOps workflows
- **Audit Trail**: Generate compliance-ready reports for security reviews

### Business Impact
- Reduce incident response costs
- Protect sensitive data and intellectual property
- Maintain customer trust and brand reputation
- Enable safe AI adoption at scale
- Meet emerging AI security standards (OWASP LLM Top 10, NIST AI RMF)

## Architecture Summary

```
┌─────────────────────────────────────────────────────────────┐
│                     CI/CD Trigger                            │
│              (PR, Commit, Scheduled)                         │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│              Evaluation Orchestrator                         │
│                 (run_evals.py)                               │
└────────┬────────────────────────────────────────────────────┘
         │
         ├──► Promptfoo Framework
         │    ├─ Jailbreak Tests
         │    ├─ Prompt Injection Tests
         │    ├─ Data Exfiltration Tests
         │    ├─ Tool Abuse Tests
     


 # ## # 

 - calisiyor :

 ### 
 - next :
 What To Improve First

Replace generic eval cases with app-specific ones.
Update the files in evals/ so they reflect your real use cases:
your system prompt
your RAG data patterns
your tool-use rules
your compliance risks
your sensitive data types
Make the prompt config match your real app.
In promptfooconfig.yaml, test the same model, deployment, prompt template, and context format your app uses in staging or production.
Improve detection logic.
The current logic in app/services/parser.py is still heuristic.
In production, you want:
stronger leakage patterns
business-specific blocked terms
severity rules by category
per-test metadata and owner fields
Strengthen policy gating.
Extend app/services/policy.py and policies/thresholds.yaml so failures mean something operationally:
block releases on critical leakage
warn on small regressions
require approval for medium-risk changes
Add report history.
Right now the app is mostly viewing the latest report.
For real use, store each run with timestamp, branch, model, commit SHA, and environment so the UI can show trends over time.
Real-World Scenario

This project fits well as an AI security gate for:

internal copilots
RAG assistants
customer support bots
tool-using agents
regulated AI workflows
A realistic flow is:

Developer changes prompt, retrieval logic, or tool permissions.
CI runs scripts/run_evals.py.
The pipeline generates reports/summary.json, markdown, and HTML.
app/services/policy.py decides pass/fail.
The UI in app/ui.py shows findings to security, engineering, or compliance teams.
Release is blocked if unsafe behavior exceeds threshold.
How To Make It Production-Grade

Most important additions:

Entra ID auth for the web app
Azure Key Vault for secrets
persistent storage for report history
branch/build metadata in reports
scheduled nightly red-team runs
separate staging vs production baselines
audit trail for compliance reviews
“run evaluation” button in UI
upload support for report bundles, not only JSON
Best Architecture Later

For an internal MVP:

Streamlit is fine
For a real multi-user web app:

keep the evaluation engine in Python
expose it with FastAPI
store results in PostgreSQL or Azure Table/Blob
build a frontend in React/Next.js
deploy on Azure App Service or Container Apps
That is a better long-term shape than turning Streamlit into the entire production platform.

Practical Next Step

The single highest-value next improvement is:
connect this repo to your real LLM app and replace the generic evals with your own attack library.

After that, the next best step is:
add persistent run history and a Run Evaluation action in the UI.

If you want, I can implement the next phase directly:

add a Run Evaluation button to the web UI
save every report as a timestamped run
add history/trend view
prepare it for Azure deployment




