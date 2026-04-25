"""Tests for bizpulse data models."""

from datetime import date

from bizpulse.models import Transaction, TransactionType, Project, DashboardMetrics, AlertThresholds


def test_transaction_revenue():
    txn = Transaction(
        type=TransactionType.REVENUE,
        amount=300000,
        project="Test Project",
        date="2026-04-18",
    )
    assert txn.type == TransactionType.REVENUE
    assert txn.amount == 300000
    assert txn.project == "Test Project"
    assert txn.category == ""
    assert txn.note == ""
    assert isinstance(txn.date, str)


def test_transaction_expense():
    txn = Transaction(
        type=TransactionType.EXPENSE,
        amount=50000,
        category="software",
        date="2026-04-18",
    )
    assert txn.type == TransactionType.EXPENSE
    assert txn.amount == 50000
    assert txn.category == "software"


def test_transaction_default_date():
    txn = Transaction(type=TransactionType.REVENUE, amount=1000)
    assert txn.date == date.today().isoformat()


def test_project():
    proj = Project(name="Web制作A", rate=5000, status="active")
    assert proj.name == "Web制作A"
    assert proj.rate == 5000
    assert proj.status == "active"


def test_project_defaults():
    proj = Project(name="Default")
    assert proj.rate is None
    assert proj.status == "active"


def test_dashboard_metrics():
    metrics = DashboardMetrics(
        total_revenue=500000,
        total_expenses=200000,
        net_income=300000,
        burn_rate_monthly=150000,
        runway_months=2.0,
        utilization_pct=75.0,
        cash_balance=300000,
    )
    assert metrics.total_revenue == 500000
    assert metrics.net_income == 300000
    assert metrics.burn_rate_monthly == 150000
    assert metrics.runway_months == 2.0


def test_alert_thresholds_defaults():
    t = AlertThresholds()
    assert t.burn_rate_warning == 300000
    assert t.burn_rate_critical == 500000
    assert t.runway_warning_months == 6
    assert t.runway_critical_months == 3
    assert t.utilization_low_pct == 50.0


def test_transaction_type_enum():
    assert TransactionType.REVENUE.value == "revenue"
    assert TransactionType.EXPENSE.value == "expense"
    assert TransactionType("revenue") == TransactionType.REVENUE
