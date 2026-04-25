"""Tests for bizpulse CLI commands."""

import tempfile

import pytest
from click.testing import CliRunner

from bizpulse.cli import main


@pytest.fixture
def runner():
    return CliRunner()


@pytest.fixture(autouse=True)
def setup_env(monkeypatch):
    tmpdir = tempfile.mkdtemp()
    monkeypatch.setenv("BIZPULSE_HOME", tmpdir)
    from bizpulse.db import init_db
    init_db()
    yield
    import shutil
    shutil.rmtree(tmpdir, ignore_errors=True)


def test_cli_version(runner):
    result = runner.invoke(main, ["--version"])
    assert result.exit_code == 0
    assert "bizpulse" in result.output


def test_record_revenue(runner):
    result = runner.invoke(main, ["record", "revenue", "300000", "--project", "Test", "--note", "Payment"])
    assert result.exit_code == 0
    assert "+" in result.output
    assert "300,000" in result.output


def test_record_expense(runner):
    result = runner.invoke(main, ["record", "expense", "50000", "--category", "software"])
    assert result.exit_code == 0
    assert "-" in result.output
    assert "50,000" in result.output


def test_list_transactions(runner):
    runner.invoke(main, ["record", "revenue", "100000", "--project", "A"])
    runner.invoke(main, ["record", "expense", "50000", "--category", "hosting"])
    result = runner.invoke(main, ["list"])
    assert result.exit_code == 0
    assert "100,000" in result.output
    assert "50,000" in result.output


def test_list_filter_type(runner):
    runner.invoke(main, ["record", "revenue", "100000", "--project", "A"])
    runner.invoke(main, ["record", "expense", "50000", "--category", "hosting"])
    result = runner.invoke(main, ["list", "--type", "revenue"])
    assert result.exit_code == 0
    assert "100,000" in result.output
    assert "50,000" not in result.output


def test_list_empty(runner):
    result = runner.invoke(main, ["list"])
    assert result.exit_code == 0
    assert "No transactions found" in result.output


def test_project_add(runner):
    result = runner.invoke(main, ["project-add", "NewProject", "--rate", "5000"])
    assert result.exit_code == 0
    assert "NewProject" in result.output


def test_project_list(runner):
    runner.invoke(main, ["project-add", "ProjectA"])
    runner.invoke(main, ["project-add", "ProjectB"])
    result = runner.invoke(main, ["projects"])
    assert result.exit_code == 0
    assert "ProjectA" in result.output
    assert "ProjectB" in result.output


def test_delete_transaction(runner):
    result = runner.invoke(main, ["record", "revenue", "100000"])
    assert result.exit_code == 0
    import re
    match = re.search(r"id:\s*(\d+)", result.output)
    assert match is not None
    txn_id = match.group(1)

    result = runner.invoke(main, ["delete", txn_id])
    assert result.exit_code == 0
    assert "deleted" in result.output


def test_delete_not_found(runner):
    result = runner.invoke(main, ["delete", "99999"])
    assert result.exit_code == 1


def test_health_empty(runner):
    result = runner.invoke(main, ["health"])
    assert result.exit_code == 0
    assert "0" in result.output


def test_forecast_cli(runner):
    runner.invoke(main, ["record", "revenue", "300000", "--project", "A", "--date", "2026-01-15"])
    runner.invoke(main, ["record", "expense", "100000", "--category", "ops", "--date", "2026-01-20"])
    result = runner.invoke(main, ["forecast", "--months", "3"])
    assert result.exit_code == 0


def test_dashboard_no_crash(runner):
    result = runner.invoke(main, ["dashboard", "--period", "month"])
    assert result.exit_code == 0
