# Freelance Agent Suite

This repository contains scaffolding for an AI-powered freelance agent designed to help clients manage leads and communications by integrating with services like Gmail, Upwork, and Google Sheets.

## Features

- Scan multiple freelance marketplaces (Upwork, Fiverr, Telegram, CSV)
- Match jobs to a user profile and rank by score
- Generate personalized proposals using an LLM
- Review drafts with optional human-in-the-loop checkpoints
- Send via Gmail or save as draft
- Log activity in SQLite for state and analytics
- Mountable as a CLI or microservice (FastAPI stub)

## Architecture

```mermaid
flowchart LR
    A[Job Sources] -->|fetch_jobs| B[Agent Core]
    B --> C{Filter & Scoring}
    C --> D[Proposal Composer]
    D --> E[Human Review]
    E --> F[Gmail API] --> G[User Inbox]
    E --> H[Draft Storage]
    B --> I[SQLite DB]
    subgraph Integrations
        A
        F
        H
    end
```

The core resides in `src/main.py` and helper modules:

- `src/config.py` – load YAML and env variables
- `src/db.py` – SQLite state tracking
- `src/llm.py` – LLM wrapper (OpenAI placeholder)
- `src/profile.py` – user profile and matching logic
- `src/integrations` – Gmail, Upwork scraper, CSV importer

Other files include configuration, tests, and deployment helpers (Procfile, `.env.example`).

## File structure

```
.
├── agent_config.yaml        # example config
├── .env.example             # environment variables template
├── src
│   ├── main.py              # CLI entry point with agent flow
│   ├── config.py
│   ├── db.py
│   ├── llm.py
│   ├── profile.py
│   ├── integrations
│   │   ├── gmail_api.py
│   │   ├── upwork_scraper.py
│   │   └── sheets_import.py
│   └── __init__.py
├── tests                    # unit and integration tests
└── requirements.txt
```

## Pricing / Monetization Notes

This project is freemium-friendly:

1. **Free tier**: local CSV scanning, manual proposals, limited LLM calls.
2. **Paid tier**: real marketplace APIs (Upwork/Fiverr), automated scheduling,
   quota for LLM usage, and multi-user management.

Consider tracking usage in the database to enforce limits and offering
subscription-based API keys.

## Setup

1. Clone the repository:

   ```bash
   git clone https://github.com/BondikGo/freelance-agent-suite.git
   cd freelance-agent-suite
   ```

2. Create a virtual environment and install dependencies:

   ```bash
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. Configure the agent via `agent_config.yaml`:

   ```yaml
   # see agent_config.yaml for details
   ```

4. Run the agent:

   ```bash
   python -m src.main
   ```

## Deployment

See [Deployment Guide](#deployment) below.

---

## Human-in-the-loop & Security

- All drafts go through manual approval if `workflow.human_review` is true.
- OAuth tokens and sensitive data should never be committed; store them encrypted or in environment variables.
- When `security.store_tokens` is false, tokens are kept in memory only.
- Logging avoids printing full messages or credentials in production.

## Deployment

You can deploy to platforms like Heroku or Vercel easily:

1. Create a `Procfile` (Heroku) or configure a Python runtime for Vercel.
2. Ensure `agent_config.yaml` and credentials are provided via environment or secure storage.
3. Add a start command such as:

   ```bash
   web: python -m src.main
   ```

4. Push to the remote repo and monitor logs for health.

> **Note:** keep API keys in platform config, not in the repository.

## Development

Run tests:

```bash
pytest
```
