"""Rich TUI dashboard for bizpulse."""

from datetime import date, timedelta
from typing import List

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.layout import Layout
from rich.text import Text
from rich import box
from rich.align import Align

from .db import (
    get_revenue_total,
    get_expense_total,
    get_monthly_breakdown,
    get_project_revenue,
    get_project_expenses,
    get_category_breakdown,
    get_cash_balance,
)
from .forecast import forecast_cashflow, calculate_burn_rate, calculate_runway
from .alerts import check_alerts
from .config import get_thresholds

console = Console()


def show_dashboard(period: str = "month") -> None:
    today = date.today()

    if period == "month":
        start = today.replace(day=1).isoformat()
        end = today.isoformat()
        prev_start = (today.replace(day=1) - timedelta(days=1)).replace(day=1).isoformat()
        prev_end = (today.replace(day=1) - timedelta(days=1)).isoformat()
    elif period == "quarter":
        quarter_month = ((today.month - 1) // 3) * 3 + 1
        start = today.replace(month=quarter_month, day=1).isoformat()
        end = today.isoformat()
        prev_start = (today.replace(day=1) - timedelta(days=1)).replace(month=quarter_month - 3, day=1).isoformat()
        prev_end = (today.replace(day=1) - timedelta(days=1)).isoformat()
    else:
        start = today.replace(month=1, day=1).isoformat()
        end = today.isoformat()
        prev_start = today.replace(year=today.year - 1, month=1, day=1).isoformat()
        prev_end = today.replace(year=today.year - 1, month=12, day=31).isoformat()

    revenue = get_revenue_total(start, end)
    expenses = get_expense_total(start, end)
    net = revenue - expenses

    prev_revenue = get_revenue_total(prev_start, prev_end)
    prev_expenses = get_expense_total(prev_start, prev_end)
    prev_net = prev_revenue - prev_expenses

    monthly_breakdown = get_monthly_breakdown(12)
    burn_rate = calculate_burn_rate(monthly_breakdown)
    cash_balance = get_cash_balance()
    runway = calculate_runway(cash_balance, burn_rate)

    thresholds = get_thresholds()
    alerts = check_alerts(burn_rate, runway, cash_balance, thresholds)

    forecast_data = forecast_cashflow(monthly_breakdown, months_ahead=6, thresholds=thresholds)

    proj_revenue = get_project_revenue(start, end)
    proj_expenses = get_project_expenses(start, end)
    proj_expense_map = {p: e for p, e in proj_expenses}

    project_roi = []
    for proj_name, rev in proj_revenue:
        exp = proj_expense_map.get(proj_name, 0)
        project_roi.append({
            "project": proj_name,
            "revenue": rev,
            "expense": exp,
            "roi": rev - exp,
        })

    cat_breakdown = get_category_breakdown(start, end)

    layout = Layout()
    layout.split(
        Layout(name="header", size=3),
        Layout(name="body"),
        Layout(name="footer", size=3),
    )
    layout["body"].split_row(
        Layout(name="left"),
        Layout(name="right"),
    )
    layout["left"].split(
        Layout(name="kpi", ratio=1),
        Layout(name="trend", ratio=1),
    )
    layout["right"].split(
        Layout(name="forecast", ratio=1),
        Layout(name="details", ratio=1),
    )

    layout["header"].update(_render_header(period))
    layout["kpi"].update(_render_kpi(revenue, expenses, net, prev_revenue, prev_expenses,
                                      prev_net, burn_rate, runway, cash_balance))
    layout["trend"].update(_render_monthly_trend(monthly_breakdown))
    layout["forecast"].update(_render_forecast(forecast_data))
    layout["details"].update(_render_project_roi(project_roi, cat_breakdown))
    layout["footer"].update(_render_footer(alerts))

    console.clear()
    console.print(layout)


def _render_header(period: str) -> Panel:
    period_label = {"month": "This Month", "quarter": "This Quarter", "year": "This Year"}
    title = Text(f"bizpulse — Business Health Dashboard  [{period_label.get(period, period)}]", style="bold white on dark_blue")
    return Panel(title, box=box.HEAVY, border_style="bright_blue")


def _render_kpi(
    revenue: int, expenses: int, net: int,
    prev_revenue: int, prev_expenses: int, prev_net: int,
    burn_rate: int, runway: float, cash_balance: int,
) -> Panel:
    table = Table(box=box.SIMPLE, show_header=False, padding=(0, 1))
    table.add_column("metric", style="dim", width=14)
    table.add_column("value", style="bold", justify="right", width=16)
    table.add_column("delta", style="dim", justify="right", width=12)

    rev_delta = _delta_str(revenue, prev_revenue)
    exp_delta = _delta_str(prev_expenses - expenses, -prev_expenses, invert=True)
    net_delta = _delta_str(net, prev_net)

    table.add_row("Revenue", f"¥{revenue:,}", rev_delta)
    table.add_row("Expenses", f"¥{expenses:,}", exp_delta)
    table.add_row("Net Income", _color_net(net), net_delta)
    table.add_row("", "", "")
    table.add_row("Cash Balance", f"¥{cash_balance:,}", "")
    table.add_row("Burn Rate/mo", f"¥{burn_rate:,}", "")
    table.add_row("Runway", _runway_str(runway), "")

    return Panel(table, title="Key Metrics", border_style="blue")


def _render_monthly_trend(breakdown: List[dict]) -> Panel:
    if not breakdown:
        return Panel("No data yet", title="Monthly Trend", border_style="blue")

    table = Table(box=box.SIMPLE, show_header=True, padding=(0, 1))
    table.add_column("Month", style="dim")
    table.add_column("Revenue", justify="right")
    table.add_column("Expense", justify="right")
    table.add_column("Net", justify="right")

    for m in breakdown[-6:]:
        net = m["revenue"] - m["expense"]
        net_style = "green" if net >= 0 else "red"
        table.add_row(
            m["month"],
            f"¥{m['revenue']:,}",
            f"¥{m['expense']:,}",
            f"[{net_style}]¥{net:,}[/{net_style}]",
        )

    return Panel(table, title="Monthly Trend", border_style="blue")


def _render_forecast(forecast_data: List[dict]) -> Panel:
    if not forecast_data:
        return Panel("Insufficient data for forecast", title="6-Month Forecast", border_style="yellow")

    table = Table(box=box.SIMPLE, show_header=True, padding=(0, 1))
    table.add_column("Month", style="dim")
    table.add_column("Rev (est)", justify="right")
    table.add_column("Exp (est)", justify="right")
    table.add_column("Balance", justify="right")

    for f in forecast_data:
        bal_style = "green" if f["balance"] >= 0 else "red"
        table.add_row(
            f["month"],
            f"¥{f['revenue_projected']:,}",
            f"¥{f['expense_projected']:,}",
            f"[{bal_style}]¥{f['balance']:,}[/{bal_style}]",
        )

    return Panel(table, title="6-Month Forecast", border_style="yellow")


def _render_project_roi(project_roi: List[dict], cat_breakdown: List[tuple]) -> Panel:
    inner = Layout()
    inner.split(
        Layout(name="projects", ratio=1),
        Layout(name="categories", ratio=1),
    )

    proj_table = Table(box=box.SIMPLE, show_header=True, padding=(0, 1))
    proj_table.add_column("Project", style="dim")
    proj_table.add_column("Revenue", justify="right")
    proj_table.add_column("Cost", justify="right")
    proj_table.add_column("ROI", justify="right")

    for p in project_roi[:5]:
        roi_style = "green" if p["roi"] >= 0 else "red"
        proj_table.add_row(
            p["project"],
            f"¥{p['revenue']:,}",
            f"¥{p['expense']:,}",
            f"[{roi_style}]¥{p['roi']:,}[/{roi_style}]",
        )

    if not project_roi:
        proj_table.add_row("—", "—", "—", "—")

    cat_table = Table(box=box.SIMPLE, show_header=True, padding=(0, 1))
    cat_table.add_column("Category", style="dim")
    cat_table.add_column("Amount", justify="right")

    for cat, amt in cat_breakdown[:5]:
        cat_table.add_row(cat, f"¥{amt:,}")

    if not cat_breakdown:
        cat_table.add_row("—", "—")

    inner["projects"].update(Panel(proj_table, title="Project ROI", border_style="blue"))
    inner["categories"].update(Panel(cat_table, title="Expense Categories", border_style="blue"))

    return Panel(inner, title="Breakdowns", border_style="blue")


def _render_footer(alerts: List[dict]) -> Panel:
    if not alerts:
        return Panel(Text("All systems nominal", style="green"), border_style="green")

    text = Text()
    for a in alerts:
        symbol = "■" if a["level"] == "critical" else "▲"
        style = "bold red" if a["level"] == "critical" else "yellow"
        text.append(f"{symbol} {a['message']}  ", style=style)

    return Panel(text, title="Alerts", border_style="red" if any(a["level"] == "critical" for a in alerts) else "yellow")


def _delta_str(current: int, previous: int, invert: bool = False) -> str:
    if previous == 0:
        return ""
    pct = ((current - previous) / abs(previous)) * 100
    if invert:
        pct = -pct
    if pct > 0:
        return f"[green]▲{pct:+.1f}%[/green]"
    elif pct < 0:
        return f"[red]▼{pct:+.1f}%[/red]"
    return "[dim]—[/dim]"


def _color_net(value: int) -> str:
    if value >= 0:
        return f"[green]¥{value:,}[/green]"
    return f"[red]¥{value:,}[/red]"


def _runway_str(months: float) -> str:
    if months == float("inf"):
        return "[green]∞ (no burn)[/green]"
    if months < 0:
        return f"[red]{months:.1f} mo[/red]"
    if months < 3:
        return f"[red]{months:.1f} months[/red]"
    if months < 6:
        return f"[yellow]{months:.1f} months[/yellow]"
    return f"[green]{months:.1f} months[/green]"
