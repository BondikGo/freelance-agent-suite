"""CLI-driven agent for scanning and bidding on freelance jobs.

The agent flow:
  - fetch_jobs: gather from marketplaces or CSV
  - filter_by_profile: apply user preferences
  - score_and_rank: order results using heuristic or model
  - compose_proposal: generate text using LLM
  - review_checkpoint: optional human approval
  - send_or_schedule: interface with Gmail or save draft
  - log_result: persist to SQLite

Commands:
  scan     - retrieve and list matching job postings
  generate - create proposals for jobs
  preview  - show a draft without sending
  send     - actually send or schedule an email

This module also provides helper functions used by tests.
"""

import logging
import yaml
import typer
from typing import List, Dict

from src.config import load_config
from src.integrations.upwork_scraper import UpworkScraper
from src.integrations.sheets_import import SheetsImporter
from src.integrations.gmail_api import GmailClient
from src.profile import Profile, match
from src.llm import generate_proposal
from src.db import init_db, log_job

app = typer.Typer(help="Freelance Agent CLI")

CONFIG_PATH = "agent_config.yaml"


# --- core workflow functions ------------------------------------------------

def fetch_jobs(source: str, config: Dict) -> List[Dict]:
    jobs = []
    if source == "csv":
        importer = SheetsImporter(config.get("sheets", {}))
        jobs = importer.import_csv()
        for j in jobs:
            j["source"] = "csv"
    elif source == "upwork" and config.get("upwork", {}).get("enabled"):
        scraper = UpworkScraper(config.get("upwork", {}))
        jobs = scraper.fetch_listings()
        for j in jobs:
            j["source"] = "upwork"
    # additional sources like "fiverr" or telegram could be added here
    return jobs


def filter_by_profile(jobs: List[Dict], profile: Profile) -> List[Dict]:
    return [job for job in jobs if match(job, profile)]


def score_and_rank(jobs: List[Dict]) -> List[Dict]:
    # stub scoring: use budget or keyword match
    for job in jobs:
        job["score"] = job.get("budget", 0)
    return sorted(jobs, key=lambda j: j["score"], reverse=True)


def compose_proposal(job: Dict, profile: Profile, templates: Dict = None) -> str:
    prompt = f"Write a proposal for job '{job.get('title', '')}' using profile skills {profile.skills}."
    if templates and templates.get("opening"):
        prompt = templates["opening"] + "\n" + prompt
    return generate_proposal(prompt)


def review_checkpoint(draft: str, human: bool = True) -> bool:
    if human:
        typer.echo("--- DRAFT ---")
        typer.echo(draft)
        chosen = typer.prompt("Approve and send? (y/n)")
        return chosen.strip().lower().startswith("y")
    return True


def send_or_schedule(draft: str, config: Dict, to_address: str = None) -> bool:
    client = GmailClient(config.get("gmail", {}))
    if not client:
        return False
    if to_address:
        draft = f"To: {to_address}\n\n" + draft
    client.send(draft)
    return True


def log_result(job: Dict, score: float, status: str):
    log_job(job, score, status)


# --- CLI commands -----------------------------------------------------------

@app.command()
def scan(source: str = typer.Option("csv", help="Source to scan")):
    """Fetch and display jobs from a source."""
    config = load_config(CONFIG_PATH)
    init_db()
    profile = Profile(config.get("profile", {}))
    jobs = fetch_jobs(source, config)
    jobs = filter_by_profile(jobs, profile)
    jobs = score_and_rank(jobs)
    for job in jobs:
        typer.echo(f"[{job['score']}] {job.get('title')} ({job['source']})")


@app.command()
def generate(source: str = typer.Option("csv", help="Source to scan")):
    """Generate proposals for matching jobs but don't send."""
    config = load_config(CONFIG_PATH)
    profile = Profile(config.get("profile", {}))
    jobs = fetch_jobs(source, config)
    jobs = filter_by_profile(jobs, profile)
    jobs = score_and_rank(jobs)
    for job in jobs:
        draft = compose_proposal(job, profile, config.get("templates"))
        typer.echo(f"--- proposal for {job.get('title')} ---")
        typer.echo(draft)


@app.command()
def preview(job_id: str, source: str = typer.Option("csv")):
    """Create a proposal for a single job and show the draft."""
    config = load_config(CONFIG_PATH)
    profile = Profile(config.get("profile", {}))
    jobs = fetch_jobs(source, config)
    selected = [j for j in jobs if str(j.get("id")) == job_id]
    if not selected:
        typer.echo("job not found")
        raise typer.Exit(code=1)
    draft = compose_proposal(selected[0], profile, config.get("templates"))
    typer.echo(draft)


@app.command()
def send(job_id: str,
         source: str = typer.Option("csv"),
         human: bool = typer.Option(True, help="require manual review")):
    """Generate and optionally send proposal for a single job."""
    config = load_config(CONFIG_PATH)
    init_db()
    profile = Profile(config.get("profile", {}))
    jobs = fetch_jobs(source, config)
    selected = [j for j in jobs if str(j.get("id")) == job_id]
    if not selected:
        typer.echo("job not found")
        raise typer.Exit(code=1)
    job = selected[0]
    draft = compose_proposal(job, profile, config.get("templates"))
    if review_checkpoint(draft, human):
        success = send_or_schedule(draft, config, to_address=job.get("contact_email"))
        status = "sent" if success else "failed"
        log_result(job, job.get("score", 0), status)
        typer.echo(f"Result: {status}")
    else:
        typer.echo("Aborted by user")


if __name__ == "__main__":
    app()
