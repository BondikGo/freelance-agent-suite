"""Tests for new agent flow functions and CLI stubs."""

import pytest
import sqlite3
from typer.testing import CliRunner
from src import main
from src import db
from src.profile import Profile


@pytest.fixture(autouse=True)
def init_db(tmp_path, monkeypatch):
    # use a temporary path for sqlite
    monkeypatch.setattr(db, "DB_PATH", str(tmp_path / "state.db"))
    db.init_db(db.DB_PATH)


def test_score_and_rank():
    jobs = [{"title": "A", "budget": 10}, {"title": "B", "budget": 5}]
    ranked = main.score_and_rank(jobs)
    assert ranked[0]["title"] == "A"


def test_compose_and_review():
    profile = Profile({"skills": ["python"]})
    job = {"title": "Test job"}
    draft = main.compose_proposal(job, profile)
    assert "Test job" in draft
    assert main.review_checkpoint(draft, human=False)


def test_cli_scan(tmp_path, monkeypatch):
    # prepare config with minimal profile
    config = {"profile": {"skills": []}, "sheets": {"csv_path": ""}}
    monkeypatch.setattr(main, "load_config", lambda path: config)
    runner = CliRunner()
    result = runner.invoke(main.app, ["scan"])
    assert result.exit_code == 0


def test_integration_dry_run(tmp_path, monkeypatch):
    # create a temporary CSV file
    csv = tmp_path / "jobs.csv"
    csv.write_text("id,title,budget,tags\n1,Test,100,python\n")
    config = {"profile": {"skills": [], "preferred_tags": ["python"]},
              "sheets": {"csv_path": str(csv)},
              "upwork": {"enabled": False}}
    monkeypatch.setattr(main, "load_config", lambda path: config)
    runner = CliRunner()
    result = runner.invoke(main.app, ["generate"])
    assert "proposal" in result.output
