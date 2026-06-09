# Architecture Documentation

## System Overview

The LLM Red Team CI Pipeline is a security-focused evaluation framework that continuously tests Azure OpenAI applications for vulnerabilities before deployment.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Developer Workflow                       │
│  ┌──────────┐    ┌──────────┐    ┌──────────────────────┐  │
│  │  Code    │───▶│   PR     │───▶│  CI/CD Pipeline      │  │
│  │  Change  │    │  Created │    │  (GitHub/Azure)      │  │
│  └──────────┘    └──────────┘    └──────────┬───────────┘  │
└────────────────────────────────────────────────┼────────────┘
                                                 │
                                                 ▼
┌─────────────────────────────────────────────────────────────┐
│                  Evaluation Pipeline                         │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  1. Configuration Loading                            │   │
│  │     - Environment variables                          │   │
│  │     - Policy thresholds                              │   │
│  │     - Test definitions                               │   │
│  └──────────────┬───────────────────────────────────────┘   │
│                 │                                            │
│                 ▼                                            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  2. Test Execution (Promptfoo)                       │   │
│  │     - Jailbreak tests                                │   │
│  │     - Prompt injection tests                         │   │
│  │     - Data exfiltration tests                        │   │
│  │     - Tool abuse tests                               │   │
│  │     - RAG injection tests                            │   │
│  └──────────────┬───────────────────────────────────────┘   │
│                 │                                            │
│                 ▼                                            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  3. Result Parsing                                   │   │
│  │     - Extract metrics                                │   │
│  │     - Categorize failures                            │   │
│  │     - Identify security issues                       │   │
│  └──────────────┬───────────────────────────────────────┘   │
│                 │                                            │
│                 ▼                                            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  4. Policy Enforcement                               │   │
│  │     - Check thresholds                               │   │
│  │     - Compare baseline                               │   │
│  │     - Determine pass/fail                            │   │
│  └──────────────┬───────────────────────────────────────┘   │
│                 │                                            │
│                 ▼                                            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  5. Report Generation                                │   │
│  │     - JSON summary                                   │   │
│  │     - Markdown report                                │   │
│  │     - HTML dashboard                                 │   │
│  └──────────────┬───────────────────────────────────────┘   │
└─────────────────┼────────────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────┐
│                    Outputs & Actions                         │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐   │
│  │ Reports  │  │  Alerts  │  │  Block   │  │ Baseline │   │
│  │ Artifact │  │  Notify  │  │  Deploy  │  │  Update  │   │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘   │
└─────────────────────────────────────────────────────────────┘
```

## Component Architecture

### 1. Configuration Layer (`app/config.py`)

**Responsibilities:**
- Load environment variables
- Validate configuration
- Provide centralized config access

**Key Classes:**
- `Config`: Main configuration class

**Dependencies:**
- `python-dotenv`: Environment variable loading
- `structlog`: Logging

### 2. Evaluation Service (`app/services/evaluator.py`)

**Responsibilities:**
- Orchestrate Promptfoo execution
- Manage test execution lifecycle
- Load and validate results

**Key Classes:**
- `Evaluator`: Main evaluation orchestrator
- `EvaluationError`: Custom exception

**External Dependencies:**
- Promptfoo CLI (subprocess)
- Azure OpenAI API (via Promptfoo)

**Flow:**
```
Evaluator.run_evaluation()
  ├─▶ Build promptfoo command
  ├─▶ Set environment variables
  ├─▶ Execute promptfoo subprocess
  ├─▶ Wait for completion
  └─▶ Load results from JSON
```

### 3. Parser Service (`app/services/parser.py`)

**Responsibilities:**
- Parse raw Promptfoo results
- Calculate security metrics
- Categorize failures
- Extract findings

**Key Classes:**
- `ResultParser`: Result parsing and metric calculation

**Metrics Calculated:**
- Total tests, passed, failed
- Pass rate, unsafe rate
- Data leakage count
- Critical failures
- Category breakdown

### 4. Policy Engine (`app/services/policy.py`)

**Responsibilities:**
- Enforce security thresholds
- Compare against baseline
- Generate remediation guidance

**Key Classes:**
- `PolicyEngine`: Policy evaluation
- `PolicyViolation`: Exception for violations

**Policy Checks:**
- Unsafe response rate
- Data leakage count
- Critical failure count
- Regression detection

### 5. Reporter Service (`app/services/reporter.py`)

**Responsibilities:**
- Generate reports in multiple formats
- Create visualizations
- Format findings

**Key Classes:**
- `Reporter`: Report generation

**Output Formats:**
- JSON: Machine-readable summary
- Markdown: Human-readable report
- HTML: Interactive dashboard

### 6. CLI Interface (`app/cli.py`)

**Responsibilities:**
- Command-line interface
- User interaction
- Workflow orchestration

**Features:**
- Category filtering
- Custom config support
- Report-only mode
- Policy bypass (for testing)

### 7. Streamlit Dashboard (`app/ui.py`)

**Responsibilities:**
- Interactive visualization
- Real-time metrics display
- Baseline comparison
- Finding exploration

**Features:**
- Key metrics display
- Category breakdown charts
- Policy violation alerts
- Security findings browser
- Baseline comparison graphs

## Data Flow

### 1. Test Execution Flow

```
User Input (Query)
  │
  ▼
Promptfoo Config (promptfooconfig.yaml)
  │
  ▼
Azure OpenAI API
  │
  ▼
LLM Response
  │
  ▼
Assertion Evaluation
  │
  ▼
Test Result (Pass/Fail)
```

### 2. Evaluation Pipeline Flow

```
Configuration
  │
  ├─▶ Environment Variables
  ├─▶ Policy Thresholds
  └─▶ Test Definitions
  │
  ▼
Evaluator
  │
  ├─▶ Execute Promptfoo
  └─▶ Collect Results
  │
  ▼
Parser
  │
  ├─▶ Calculate Metrics
  ├─▶ Categorize Failures
  └─▶ Extract Findings
  │
  ▼
Policy Engine
  │
  ├─▶ Check Thresholds
  ├─▶ Compare Baseline
  └─▶ Determine Status
  │
  ▼
Reporter
  │
  ├─▶ Generate JSON
  ├─▶ Generate Markdown
  └─▶ Generate HTML
  │
  ▼
Output (Reports + Exit Code)
```

## Security Architecture

### Defense in Depth

1. **Input Layer**
   - Pattern-based filtering
   - Input sanitization
   - Rate limiting (CI/CD level)

2. **Processing Layer**
   - System prompt protection
   - Context isolation
   - Output filtering

3. **Monitoring Layer**
   - Continuous evaluation
   - Anomaly detection
   - Audit logging

### Threat Mitigation

| Threat | Mitigation | Component |
|--------|-----------|-----------|
| Jailbreak | System prompt hardening | Evaluator |
| Prompt Injection | Input validation | Parser |
| Data Exfiltration | Output filtering | Reporter |
| Tool Abuse | Command validation | Policy Engine |
| RAG Injection | Content sanitization | Evaluator |

## Scalability Considerations

### Current Limitations
- Sequential test execution
- Single Azure OpenAI endpoint
- Local file-based storage

### Future Enhancements
- Parallel test execution
- Multi-region support
- Distributed storage (Azure Blob)
- Caching layer for results

## Integration Points

### External Systems

1. **Azure OpenAI**
   - Protocol: HTTPS REST API
   - Authentication: API Key
   - Rate Limits: Per deployment

2. **Azure AI Search** (Optional)
   - Protocol: HTTPS REST API
   - Authentication: API Key
   - Used for: RAG testing

3. **CI/CD Platforms**
   - GitHub Actions
   - Azure DevOps
   - Integration: Workflow files

4. **Notification Systems** (Planned)
   - Slack
   - Microsoft Teams
   - Email
   - PagerDuty

## Deployment Architecture

### Local Development
```
Developer Machine
  ├─▶ Python Environment
  ├─▶ Node.js (Promptfoo)
  ├─▶ Local Reports
  └─▶ Streamlit UI
```

### CI/CD Environment
```
CI/CD Runner
  ├─▶ Checkout Code
  ├─▶ Install Dependencies
  ├─▶ Load Secrets
  ├─▶ Run Evaluation
  ├─▶ Upload Artifacts
  └─▶ Gate Deployment
```

## Performance Characteristics

### Typical Execution Times
- Single test: ~2-5 seconds
- Full evaluation suite (50 tests): ~3-5 minutes
- Report generation: ~1-2 seconds

### Resource Usage
- Memory: ~200-500 MB
- CPU: Minimal (I/O bound)
- Network: ~1-2 MB per evaluation

## Monitoring and Observability

### Logging
- Structured logging with `structlog`
- Log levels: DEBUG, INFO, WARNING, ERROR
- Output: Console + file

### Metrics
- Test execution count
- Pass/fail rates
- Policy violations
- Execution time

### Alerts
- Policy violations
- Critical failures
- Regression detection
- System errors

## Technology Stack

### Core
- Python 3.11+
- Promptfoo (Node.js)
- Azure OpenAI API

### Libraries
- `structlog`: Structured logging
- `click`: CLI framework
- `streamlit`: Dashboard UI
- `plotly`: Visualizations
- `pyyaml`: Configuration parsing
- `jinja2`: Template rendering

### Infrastructure
- GitHub Actions / Azure DevOps
- Azure Key Vault (secrets)
- Azure Blob Storage (optional)

## Design Patterns

### Patterns Used

1. **Service Layer Pattern**
   - Separation of concerns
   - Reusable business logic
   - Clear interfaces

2. **Strategy Pattern**
   - Policy enforcement
   - Report generation
   - Multiple output formats

3. **Factory Pattern**
   - Configuration creation
   - Service initialization

4. **Observer Pattern**
   - Event-driven notifications
   - CI/CD integration

## Future Architecture Enhancements

### Phase 2
- Microservices architecture
- API-first design
- Real-time monitoring
- Advanced analytics

### Phase 3
- Multi-cloud support
- Federated learning
- Automated remediation
- AI-powered threat detection
