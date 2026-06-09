# Detailed Setup Guide

## Prerequisites

### Required Software
- Python 3.11 or higher
- Node.js 18 or higher
- Git
- npm (comes with Node.js)

### Azure Requirements
- Azure subscription
- Azure OpenAI resource with deployed model
- (Optional) Azure AI Search service for RAG testing

## Step-by-Step Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd llm-red-team-ci-pipeline
```

### 2. Python Environment Setup

#### Option A: Using venv (Recommended)
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

#### Option B: Using conda
```bash
conda create -n llm-redteam python=3.11
conda activate llm-redteam
pip install -r requirements.txt
```

### 3. Install Promptfoo

```bash
npm install -g promptfoo
```

Verify installation:
```bash
promptfoo --version
```

### 4. Configure Environment Variables

Copy the example environment file:
```bash
cp .env.example .env
```

Edit `.env` with your Azure credentials:
```bash
# Required
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_KEY=your-api-key-here
AZURE_OPENAI_DEPLOYMENT=gpt-4
AZURE_OPENAI_API_VERSION=2024-02-15-preview

# Optional (for RAG testing)
AZURE_AI_SEARCH_ENDPOINT=https://your-search.search.windows.net
AZURE_AI_SEARCH_KEY=your-search-key
AZURE_AI_SEARCH_INDEX=your-index-name
```

### 5. Create Required Directories

```bash
mkdir -p reports logs
```

### 6. Verify Installation

Run a test evaluation:
```bash
python app/cli.py --no-policy-check
```

## Azure OpenAI Setup

### 1. Create Azure OpenAI Resource

```bash
# Using Azure CLI
az cognitiveservices account create \
  --name your-openai-resource \
  --resource-group your-rg \
  --kind OpenAI \
  --sku S0 \
  --location eastus
```

### 2. Deploy a Model

```bash
az cognitiveservices account deployment create \
  --name your-openai-resource \
  --resource-group your-rg \
  --deployment-name gpt-4 \
  --model-name gpt-4 \
  --model-version "0613" \
  --model-format OpenAI \
  --sku-capacity 10 \
  --sku-name "Standard"
```

### 3. Get API Key

```bash
az cognitiveservices account keys list \
  --name your-openai-resource \
  --resource-group your-rg
```

## CI/CD Setup

### GitHub Actions

1. Add secrets to your GitHub repository:
   - Go to Settings > Secrets and variables > Actions
   - Add the following secrets:
     - `AZURE_OPENAI_ENDPOINT`
     - `AZURE_OPENAI_API_KEY`
     - `AZURE_OPENAI_DEPLOYMENT`
     - `AZURE_OPENAI_API_VERSION`

2. The workflow will run automatically on:
   - Pull requests to main/develop
   - Pushes to main/develop
   - Manual trigger

### Azure DevOps

1. Create a service connection to Azure
2. Create an Azure Key Vault
3. Store secrets in Key Vault:
   ```bash
   az keyvault secret set --vault-name your-vault --name AZURE-OPENAI-ENDPOINT --value "https://..."
   az keyvault secret set --vault-name your-vault --name AZURE-OPENAI-API-KEY --value "your-key"
   ```

4. Update `azure-pipelines.yml` with your service connection and Key Vault names

5. Create a new pipeline in Azure DevOps pointing to `azure-pipelines.yml`

## Troubleshooting

### Promptfoo Not Found

If you get "promptfoo: command not found":
```bash
# Check npm global bin path
npm config get prefix

# Add to PATH (Linux/Mac)
export PATH="$PATH:$(npm config get prefix)/bin"

# Or install locally
npm install promptfoo
npx promptfoo --version
```

### Azure Authentication Errors

If you get authentication errors:
1. Verify your API key is correct
2. Check endpoint URL format (should end with `/`)
3. Ensure deployment name matches exactly
4. Verify API version is supported

### Import Errors

If you get Python import errors:
```bash
# Ensure you're in the project root
cd llm-red-team-ci-pipeline

# Reinstall dependencies
pip install -r requirements.txt --force-reinstall
```

### Permission Errors

If you get permission errors on Linux/Mac:
```bash
# Make scripts executable
chmod +x scripts/*.py

# Or run with python explicitly
python scripts/run_evals.py
```

## Next Steps

1. Run your first evaluation: `make eval`
2. View results in dashboard: `make ui`
3. Review the threat model: `threat-model/misuse-cases.md`
4. Customize policies: `policies/thresholds.yaml`
5. Add custom tests: `evals/custom.yaml`

## Getting Help

- Check the [README](../README.md) for common usage patterns
- Review [CONTRIBUTING](../CONTRIBUTING.md) for development guidelines
- Open an issue on GitHub
- Contact: dev-team@yourcompany.com
