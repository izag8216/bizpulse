"""Tests for bizpulse database layer."""

import os
import tempfile

import pytest

from bizpulse.db import (
    init_db,
    add_transaction,
    add_project,
    get_transactions,
    get_projects,
    get_revenue_total,
    get_expense_total,
    get_monthly_breakdown,
    get_project_revenue,
    get_project_expenses,
    get_category_breakdown,
    delete_transaction,
    get_cash_balance,
)
from bizpulse.models import Transaction, TransactionType, Project


@pytest.fixture(autouse=True)
def setup_db(monkeypatch):
    tmpdir = tempfile.mkdtemp()
    monkeypatch.setenv("BIZPULSE_HOME", tmpdir)
    init_db()
    yield
    import shutil
    shutil.rmtree(tmpdir, ignore_errors=True)


def test_add_and_get_transaction():
    txn = Transaction(
        type=TransactionType.REVENUE,
        amount=300000,
        project="Test Project",
        note="First payment",
        date="2026-04-01",
    )
    txn_id = add_transaction(txn)
    assert txn_id > 0

    txns = get_transactions()
    assert len(txns) == 1
    assert txns[0].type == TransactionType.REVENUE
    assert txns[0].amount == 300000
    assert txns[0].project == "Test Project"


def test_add_expense_transaction():
    txn = Transaction(
        type=TransactionType.EXPENSE,
        amount=50000,
        category="software",
        note="Cursor Pro",
        date="2026-04-15",
    )
    txn_id = add_transaction(txn)
    assert txn_id > 0

    txns = get_transactions(txn_type=TransactionType.EXPENSE)
    assert len(txns) == 1
    assert txns[0].amount == 50000


def test_filter_by_date_range():
    add_transaction(Transaction(
        type=TransactionType.REVENUE, amount=100000, date="2026-04-01"))
    add_transaction(Transaction(
        type=TransactionType.REVENUE, amount=200000, date="2026-05-15"))
    add_transaction(Transaction(
        type=TransactionType.REVENUE, amount=300000, date="2026-06-01"))

    txns = get_transactions(start_date="2026-04-01", end_date="2026-05-31")
    assert len(txns) == 2


def test_revenue_total():
    add_transaction(Transaction(
        type=TransactionType.REVENUE, amount=100000, date="2026-04-10"))
    add_transaction(Transaction(
        type=TransactionType.REVENUE, amount=200000, date="2026-04-20"))
    add_transaction(Transaction(
        type=TransactionType.EXPENSE, amount=50000, date="2026-04-15"))

    total = get_revenue_total("2026-04-01", "2026-04-30")
    assert total == 300000


def test_expense_total():
    add_transaction(Transaction(
        type=TransactionType.REVENUE, amount=100000, date="2026-04-10"))
    add_transaction(Transaction(
        type=TransactionType.EXPENSE, amount=40000, date="2026-04-12"))
    add_transaction(Transaction(
        type=TransactionType.EXPENSE, amount=60000, date="2026-04-20"))

    total = get_expense_total("2026-04-01", "2026-04-30")
    assert total == 100000


def test_cash_balance():
    add_transaction(Transaction(
        type=TransactionType.REVENUE, amount=500000, date="2026-01-01"))
    add_transaction(Transaction(
        type=TransactionType.EXPENSE, amount=200000, date="2026-01-15"))
    add_transaction(Transaction(
        type=TransactionType.REVENUE, amount=100000, date="2026-02-01"))

    balance = get_cash_balance()
    assert balance == 400000


def test_delete_transaction():
    txn_id = add_transaction(Transaction(
        type=TransactionType.REVENUE, amount=100000, date="2026-04-01"))

    assert delete_transaction(txn_id) is True
    assert len(get_transactions()) == 0
    assert delete_transaction(99999) is False


def test_add_project():
    proj = Project(name="Test Project", rate=5000, status="active")
    proj_id = add_project(proj)
    assert proj_id > 0

    projects = get_projects()
    assert len(projects) == 1
    assert projects[0].name == "Test Project"
    assert projects[0].rate == 5000


def test_get_projects_filter_status():
    add_project(Project(name="Active Project", status="active"))
    add_project(Project(name="Completed Project", status="completed"))

    active = get_projects(status="active")
    assert len(active) == 1
    assert active[0].name == "Active Project"

    all_projects = get_projects(status=None)
    assert len(all_projects) == 2


def test_monthly_breakdown():
    add_transaction(Transaction(
        type=TransactionType.REVENUE, amount=100000, date="2026-01-15"))
    add_transaction(Transaction(
        type=TransactionType.EXPENSE, amount=30000, date="2026-01-20"))
    add_transaction(Transaction(
        type=TransactionType.REVENUE, amount=200000, date="2026-02-10"))

    breakdown = get_monthly_breakdown(12)
    assert len(breakdown) >= 2

    jan = [b for b in breakdown if b["month"] == "2026-01"][0]
    assert jan["revenue"] == 100000
    assert jan["expense"] == 30000


def test_project_revenue():
    add_transaction(Transaction(
        type=TransactionType.REVENUE, amount=300000, project="Project A", date="2026-04-01"))
    add_transaction(Transaction(
        type=TransactionType.REVENUE, amount=100000, project="Project B", date="2026-04-05"))

    revenues = get_project_revenue("2026-04-01", "2026-04-30")
    assert len(revenues) == 2
    assert ("Project A", 300000) in revenues


def test_project_expenses():
    add_transaction(Transaction(
        type=TransactionType.EXPENSE, amount=50000, project="Project A", date="2026-04-01"))

    expenses = get_project_expenses("2026-04-01", "2026-04-30")
    assert len(expenses) == 1
    assert ("Project A", 50000) in expenses


def test_category_breakdown():
    add_transaction(Transaction(
        type=TransactionType.EXPENSE, amount=50000, category="software", date="2026-04-01"))
    add_transaction(Transaction(
        type=TransactionType.EXPENSE, amount=15000, category="hosting", date="2026-04-05"))

    cats = get_category_breakdown("2026-04-01", "2026-04-30")
    assert len(cats) == 2
    assert ("software", 50000) in cats
