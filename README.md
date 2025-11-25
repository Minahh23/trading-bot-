<<<<<<< HEAD
# trading-bot-
A repository for my bot
=======
# Trading Agent

Lightweight multi-broker trading agent scaffold. Supports adapters for brokers (Deriv, Exness etc.), a simple signal generator (moving-average crossover), a dry-run/simulate mode, and a CLI to run the agent.

Features
- Broker adapter interface to add new brokers.
- Example `Deriv` adapter implementation (simulation-first).
- Signal generator: simple moving-average crossover that works across symbols.
- Execution engine supports dry-run (signals only) and live mode (places orders via adapter when adapter supports it).

Quickstart
1. Create and activate a virtual environment and install dependencies:

```powershell
python -m venv venv; .\venv\Scripts\Activate.ps1; pip install -r requirements.txt
```

2. Copy `config.yaml.example` to `config.yaml` and add your credentials.
3. Run in dry-run mode (safe):

```powershell
python cli.py --config config.yaml --mode dryrun
```

Run live only after reviewing adapter implementations and using a test account:

```powershell
python cli.py --config config.yaml --mode live
```

Security: store API keys securely. This scaffold reads keys from `config.yaml` for convenience but consider using environment variables or secret managers.

This repo is a starting point — adapt adapters to each broker's API and add risk management before trading live.

CI/CD
- A GitHub Actions CI workflow is provided at `.github/workflows/ci.yml` to run tests.
- A Docker build/push workflow template is at `.github/workflows/deploy.yml` which pushes to GitHub Container Registry. Configure repository settings and secrets before enabling deploy.

>>>>>>> 020c97a (Initial commit: trading-agent with multi-broker support)
