# Azure AI Benchmark

A benchmarking tool for Azure OpenAI **chat completion** endpoints. It measures latency, throughput, and time-to-first-token across different authentication methods (API Key vs Entra ID) and response modes (streaming vs non-streaming).

---

## Table of Contents

- [Overview](#overview)
- [Prerequisites](#prerequisites)
- [Quick Start](#quick-start)
- [Configuration](#configuration)
- [What Gets Tested](#what-gets-tested)
- [Understanding the Report](#understanding-the-report)
- [Customization](#customization)
- [Project Structure](#project-structure)
- [Troubleshooting](#troubleshooting)

---

## Overview

This tool runs a matrix of benchmarks against an Azure OpenAI deployment:

| Dimension        | Values                          |
|------------------|---------------------------------|
| Authentication   | API Key, Entra ID (Azure AD)    |
| Response mode    | Streaming, Non-streaming        |
| Scenario         | Single-turn, Multi-turn (with tool calls) |
| Runs per combo   | 5 (configurable)                |

**Total: 8 combinations × 5 runs = 40 API calls**

Each call includes a realistic customer-support system prompt and 5 function/tool definitions to simulate production-like payloads.

### Metrics collected

| Metric                | Non-Stream | Stream |
|-----------------------|:----------:|:------:|
| Total elapsed time    | ✅         | ✅     |
| Time to first token   | —          | ✅     |
| Prompt tokens         | ✅         | ✅     |
| Completion tokens     | ✅         | ✅     |

---

## Prerequisites

- **Python 3.10+**
- **Azure OpenAI resource** with a deployed chat completion model
- **Azure CLI** installed and signed in (required for Entra ID tests)

### Verify your setup

```bash
python3 --version   # Must be 3.10 or higher
az account show      # Must show your signed-in Azure account
```

If you haven't signed in to Azure CLI yet:

```bash
az login
```

---

## Quick Start

> **All commands must be run inside a virtual environment.**

### 1. Clone the repository

```bash
git clone https://github.com/<your-org>/azure-ai-benchmark.git
cd azure-ai-benchmark
```

### 2. Create and activate a virtual environment

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**Windows (CMD):**

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

> ⚠️ You should see `(.venv)` in your terminal prompt. If not, the virtual environment is not active.

### 3. Install dependencies

```bash
pip install -e .
```

This installs the project in editable mode along with all required dependencies (`openai`, `azure-identity`, `python-dotenv`, `tabulate`).

### 4. Configure environment variables

```bash
cp .env.example .env
```

Edit `.env` with your Azure OpenAI credentials:

```ini
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_KEY=your-api-key-here
AZURE_OPENAI_DEPLOYMENT=your-deployment-name
```

### 5. Sign in to Azure CLI (for Entra ID tests)

```bash
az login
```

### 6. Run the benchmark

```bash
python run_benchmark.py
```

The script will:
1. Run pre-flight checks (`.env`, Azure CLI status)
2. Run all test calls across 5 scenarios with progress output
3. Generate `report.md` (Vietnamese) in the project root
4. Generate `benchmark.log` with detailed API call logs
5. Print a summary to the terminal

---

## Configuration

### Environment Variables

| Variable                  | Required | Description                                                    |
|---------------------------|:--------:|----------------------------------------------------------------|
| `AZURE_OPENAI_ENDPOINT`  | ✅       | Your Azure OpenAI resource endpoint URL                        |
| `AZURE_OPENAI_KEY`       | ✅       | API key for API-key authentication tests                       |
| `AZURE_OPENAI_DEPLOYMENT`| ✅       | Name of the deployed model to benchmark                        |

### Authentication Types

| Auth Type   | How it works                                                                 |
|-------------|-----------------------------------------------------------------------------|
| **API Key** | Uses the `AZURE_OPENAI_KEY` from your `.env` file                           |
| **Entra ID**| Uses `DefaultAzureCredential` via `get_bearer_token_provider` (picks up `az login`) |

Both auth types use the standard **OpenAI Python SDK** (`openai.OpenAI`) with `base_url` pointed at your Azure AI Foundry endpoint — this is the recommended approach from the Azure AI Foundry portal. The Entra ID tests use the currently signed-in Azure CLI identity. No additional configuration is needed beyond `az login`.

---

## What Gets Tested

### Test Matrix

| # | Auth     | Stream | Scenario     | Runs |
|---|----------|--------|-------------|------|
| 1 | api_key  | No     | single-turn | 5    |
| 2 | api_key  | No     | multi-turn  | 5    |
| 3 | api_key  | Yes    | single-turn | 5    |
| 4 | api_key  | Yes    | multi-turn  | 5    |
| 5 | entra_id | No     | single-turn | 5    |
| 6 | entra_id | No     | multi-turn  | 5    |
| 7 | entra_id | Yes    | single-turn | 5    |
| 8 | entra_id | Yes    | multi-turn  | 5    |

### Scenarios

**Single-turn:** A single user message asking about a transaction status. The model responds in one completion.

**Multi-turn:** A 4-turn conversation simulating a real customer support interaction:
1. User provides phone number → model calls `verify_user_identity`
2. User asks about a failed transaction → model calls `lookup_transaction`
3. User asks for balance and recent transactions → model calls `check_account_balance` + `get_recent_transactions`
4. User requests a support ticket → model calls `submit_support_ticket`

Tool call responses are simulated with realistic data so each turn triggers the next naturally.

### Tool Definitions (5 tools)

| Tool                     | Description                                     |
|--------------------------|-------------------------------------------------|
| `verify_user_identity`   | Verify user via OTP to phone or email            |
| `lookup_transaction`     | Look up a transaction by ID                      |
| `check_account_balance`  | Get current account balance                      |
| `get_recent_transactions`| List recent transactions (configurable limit)    |
| `submit_support_ticket`  | Create a support ticket with priority             |

---

## Understanding the Report

After running the benchmark, open `report.md`. It contains:

### 1. Summary Table
A comprehensive table with per-test-case statistics:
- **Mean / Min / Max / P50 / P95** elapsed time (seconds)
- **TTFT** (Time to First Token) — only for streaming tests
- **Average prompt and completion tokens**

### 2. Authentication Comparison
Side-by-side comparison of API Key vs Entra ID average latencies. This helps you understand the overhead (if any) of token-based auth.

### 3. Stream vs Non-Stream Comparison
Compare the total elapsed time between streaming and non-streaming modes.

### 4. Scenario Comparison
Single-turn vs multi-turn average latencies.

### 5. Errors (if any)
Any failed API calls are listed with details.

### 6. Raw Results
Expandable section with every individual run's metrics for full transparency.

---

## Customization

### Change the number of runs

Edit `RUNS_PER_TEST` in `src/benchmark/config.py`:

```python
RUNS_PER_TEST = 10  # default is 5
```

### Modify scenarios

Edit `src/benchmark/scenarios.py` to change the user messages, add more turns, or create entirely new scenarios.

### Add or change tool definitions

Edit `src/benchmark/prompts.py` — the `TOOLS` list contains all function-calling tool schemas. Add or modify entries following the [OpenAI function calling format](https://platform.openai.com/docs/guides/function-calling).

### Change the system prompt

Edit `SYSTEM_PROMPT` in `src/benchmark/prompts.py`.

### Use your own prompt and tools (custom/ folder)

Drop files into the `custom/` folder to override defaults — no code changes needed:

```
custom/
├── system_prompt.txt          # Your system prompt (plain text)
├── tools.json                 # Your tool definitions (OpenAI JSON format)
└── tool_handlers.py           # Your tool call handler (Python)
```

See `custom/README.md` for format details and examples. Copy the `.example` files to get started:

```bash
cp custom/tools.example.json custom/tools.json
cp custom/tool_handlers.example.py custom/tool_handlers.py
```

---

## Project Structure

```
azure-ai-benchmark/
├── .env.example              # Template for environment variables
├── .gitignore                # Git ignore rules
├── LICENSE                   # MIT License
├── README.md                 # This file
├── pyproject.toml            # Project metadata and dependencies
├── run_benchmark.py          # CLI entrypoint — run this to benchmark
├── report.md                 # Generated report (gitignored)
└── src/
    └── benchmark/
        ├── __init__.py       # Package marker
        ├── config.py         # Configuration loader, test matrix definition
        ├── clients.py        # Azure OpenAI client factories (API key & Entra ID)
        ├── prompts.py        # System prompt and tool definitions
        ├── scenarios.py      # Single-turn and multi-turn test scenarios
        ├── runner.py         # Core benchmark engine (timing, execution)
        └── report.py         # Markdown report generator
```

---

## Troubleshooting

### `KeyError: 'AZURE_OPENAI_ENDPOINT'`

Your `.env` file is missing or incomplete. Copy the example and fill in your values:

```bash
cp .env.example .env
```

### `DefaultAzureCredential` errors

Entra ID tests require an active Azure CLI session:

```bash
az login
az account show  # verify you're signed in
```

### `ModuleNotFoundError: No module named 'benchmark'`

Make sure you installed the project in the virtual environment:

```bash
source .venv/bin/activate  # activate venv first!
pip install -e .
```

### Rate limiting / 429 errors

If you hit rate limits, the benchmark records those runs as errors. Solutions:
- Lower `RUNS_PER_TEST` in `src/benchmark/config.py`
- Use a deployment with higher TPM (tokens per minute) limits
- Wait and retry

### Wrong endpoint URL format

For Azure AI Foundry endpoints, the URL should look like:
```
https://your-resource-name.openai.azure.com/openai/v1/
```

This is the format shown in the Azure AI Foundry portal. The tool uses the standard OpenAI SDK with this URL as `base_url`.

---

## License

MIT — see [LICENSE](LICENSE) for details.
