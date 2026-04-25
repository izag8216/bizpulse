"""Cash flow forecasting for bizpulse."""

from datetime import date, datetime, timedelta
from typing import List, Tuple

from .models import AlertThresholds


def forecast_cashflow(
    monthly_breakdown: List[dict],
    months_ahead: int = 6,
    thresholds: AlertThresholds = None,
) -> List[dict]:
    if thresholds is None:
        thresholds = AlertThresholds()

    if not monthly_breakdown:
        return []

    avg_revenue = sum(m["revenue"] for m in monthly_breakdown) / max(len(monthly_breakdown), 1)
    avg_expense = sum(m["expense"] for m in monthly_breakdown) / max(len(monthly_breakdown), 1)

    trend_factors = _compute_trend(monthly_breakdown)

    current_balance = sum(m["revenue"] - m["expense"] for m in monthly_breakdown)

    result = []
    balance = current_balance

    today = date.today()
    for i in range(months_ahead):
        proj_month = (today.replace(day=1) + timedelta(days=32 * (i + 1))).replace(day=1)
        month_key = proj_month.strftime("%Y-%m")

        rev = int(avg_revenue * (trend_factors[0] ** (i + 1)))
        exp = int(avg_expense * (trend_factors[1] ** (i + 1)))

        balance += rev - exp
        status = _get_status(balance, thresholds)

        result.append({
            "month": month_key,
            "revenue_projected": rev,
            "expense_projected": exp,
            "net_projected": rev - exp,
            "balance": balance,
            "status": status,
        })

    return result


def _compute_trend(monthly_breakdown: List[dict]) -> Tuple[float, float]:
    if len(monthly_breakdown) < 2:
        return (1.0, 1.0)

    rev_values = [m["revenue"] for m in monthly_breakdown]
    exp_values = [m["expense"] for m in monthly_breakdown]

    rev_first_half = sum(rev_values[:len(rev_values)//2]) or 1
    rev_second_half = sum(rev_values[len(rev_values)//2:]) or 1
    exp_first_half = sum(exp_values[:len(exp_values)//2]) or 1
    exp_second_half = sum(exp_values[len(exp_values)//2:]) or 1

    rev_trend = (rev_second_half / rev_first_half) ** (1 / max(len(monthly_breakdown) // 2, 1))
    exp_trend = (exp_second_half / exp_first_half) ** (1 / max(len(monthly_breakdown) // 2, 1))

    rev_trend = max(0.7, min(1.5, rev_trend))
    exp_trend = max(0.7, min(1.5, exp_trend))

    return (rev_trend, exp_trend)


def _get_status(balance: int, thresholds: AlertThresholds) -> str:
    if balance < 0:
        return "critical"
    return "ok"


def calculate_burn_rate(monthly_breakdown: List[dict]) -> int:
    if not monthly_breakdown:
        return 0
    recent = monthly_breakdown[-3:]
    total_expense = sum(m["expense"] for m in recent)
    months = len(recent) or 1
    return total_expense // months


def calculate_runway(cash_balance: int, burn_rate: int) -> float:
    if burn_rate <= 0:
        return float("inf")
    return cash_balance / burn_rate
