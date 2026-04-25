"""CLI entry point for bizpulse."""

import sys
from datetime import date

import click

from . import __version__
from .db import init_db, add_transaction, add_project, get_transactions, get_projects, delete_transaction
from .models import Transaction, TransactionType, Project, DashboardMetrics
from .dashboard import show_dashboard
from .forecast import forecast_cashflow, calculate_burn_rate, calculate_runway
from .alerts import check_alerts
from .config import get_thresholds, load_config


@click.group()
@click.version_option(__version__, prog_name="bizpulse")
def main():
    """bizpulse — Personal business health dashboard for solopreneurs."""
    init_db()


@main.command()
@click.option("--period", "-p", type=click.Choice(["month", "quarter", "year"]), default="month",
              help="Dashboard time period")
def dashboard(period: str):
    """Show the business health dashboard."""
    show_dashboard(period)


@main.command()
@click.argument("txn_type", type=click.Choice(["revenue", "expense"]))
@click.argument("amount", type=int)
@click.option("--category", "-c", default="", help="Category for expense (e.g. software, hosting)")
@click.option("--project", "-p", default="", help="Project name")
@click.option("--note", "-n", default="", help="Note or description")
@click.option("--date", "-d", default=date.today().isoformat(), help="Transaction date (YYYY-MM-DD)")
def record(txn_type: str, amount: int, category: str, project: str, note: str, date: str):
    """Record a revenue or expense transaction.

    \b
    Examples:
      bizpulse record revenue 300000 --project "Web制作A"
      bizpulse record expense 50000 --category software --note "Cursor Pro"
    """
    txn = Transaction(
        type=TransactionType(txn_type),
        amount=amount,
        category=category,
        project=project,
        note=note,
        date=date,
    )
    txn_id = add_transaction(txn)
    symbol = "+" if txn_type == "revenue" else "-"
    click.echo(f"{symbol} ¥{amount:,} [{txn_type}] {category or project or ''} (id: {txn_id})")


@main.command()
@click.argument("name")
@click.option("--rate", "-r", type=int, default=None, help="Hourly rate (optional)")
@click.option("--status", "-s", default="active", help="Project status (active/completed/paused)")
def project_add(name: str, rate: int, status: str):
    """Add a new project."""
    proj = Project(name=name, rate=rate, status=status)
    proj_id = add_project(proj)
    click.echo(f"Project '{name}' added (id: {proj_id})")


@main.command()
def projects():
    """List all projects."""
    all_projects = get_projects()
    if not all_projects:
        click.echo("No projects found.")
        return
    for p in all_projects:
        rate_str = f"¥{p.rate:,}/hr" if p.rate else "—"
        click.echo(f"  [{p.status}] {p.name}  {rate_str}")


@main.command()
@click.option("--start", "-s", default=None, help="Start date (YYYY-MM-DD)")
@click.option("--end", "-e", default=None, help="End date (YYYY-MM-DD)")
@click.option("--type", "-t", "txn_type", default=None, help="Filter by type (revenue/expense)")
def list(start: str, end: str, txn_type: str):
    """List transactions."""
    t = TransactionType(txn_type) if txn_type else None
    txns = get_transactions(start_date=start, end_date=end, txn_type=t)
    if not txns:
        click.echo("No transactions found.")
        return
    for txn in txns:
        sym = "+" if txn.type == TransactionType.REVENUE else "-"
        click.echo(f"  {sym} ¥{txn.amount:>10,}  {txn.date}  "
                   f"{txn.category or txn.project or ''}  {txn.note}")


@main.command()
@click.argument("txn_id", type=int)
def delete(txn_id: int):
    """Delete a transaction by ID."""
    if delete_transaction(txn_id):
        click.echo(f"Transaction {txn_id} deleted.")
    else:
        click.echo(f"Transaction {txn_id} not found.", err=True)
        sys.exit(1)


@main.command()
@click.option("--months", "-m", type=int, default=6, help="Months to forecast")
def forecast(months: int):
    """Show cash flow forecast."""
    from .db import get_monthly_breakdown
    breakdown = get_monthly_breakdown(12)
    data = forecast_cashflow(breakdown, months_ahead=months)
    if not data:
        click.echo("Insufficient data for forecast.")
        return
    for f in data:
        bal_style = "OK" if f["balance"] >= 0 else "!!"
        click.echo(f"  {f['month']}  rev: ¥{f['revenue_projected']:>10,}  "
                   f"exp: ¥{f['expense_projected']:>10,}  "
                   f"net: ¥{f['net_projected']:>10,}  "
                   f"bal: ¥{f['balance']:>10,}  [{bal_style}]")


@main.command()
def health():
    """Quick health check."""
    from .db import get_monthly_breakdown, get_cash_balance
    breakdown = get_monthly_breakdown(12)
    burn_rate = calculate_burn_rate(breakdown)
    cash_balance = get_cash_balance()
    runway = calculate_runway(cash_balance, burn_rate)
    thresholds = get_thresholds()
    alerts = check_alerts(burn_rate, runway, cash_balance, thresholds)

    click.echo(f"Cash Balance: ¥{cash_balance:,}")
    click.echo(f"Burn Rate:    ¥{burn_rate:,}/mo")
    click.echo(f"Runway:       {runway:.1f} months")

    if alerts:
        click.echo("\nAlerts:")
        for a in alerts:
            click.echo(f"  [{a['level'].upper()}] {a['message']}")
    else:
        click.echo("\nAll systems nominal.")


if __name__ == "__main__":
    main()
