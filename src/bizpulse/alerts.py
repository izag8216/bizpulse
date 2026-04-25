"""Alert threshold checking for bizpulse."""

from typing import List

from .models import AlertThresholds


def check_alerts(
    burn_rate: int,
    runway_months: float,
    balance: int,
    thresholds: AlertThresholds = None,
) -> List[dict]:
    if thresholds is None:
        thresholds = AlertThresholds()

    alerts = []

    if burn_rate >= thresholds.burn_rate_critical:
        alerts.append({
            "level": "critical",
            "message": f"Burn rate {burn_rate:,} exceeds critical threshold {thresholds.burn_rate_critical:,}",
            "metric": "burn_rate",
        })
    elif burn_rate >= thresholds.burn_rate_warning:
        alerts.append({
            "level": "warning",
            "message": f"Burn rate {burn_rate:,} exceeds warning threshold {thresholds.burn_rate_warning:,}",
            "metric": "burn_rate",
        })

    if runway_months != float("inf"):
        if runway_months <= thresholds.runway_critical_months:
            alerts.append({
                "level": "critical",
                "message": f"Runway {runway_months:.1f} months below critical threshold {thresholds.runway_critical_months}",
                "metric": "runway",
            })
        elif runway_months <= thresholds.runway_warning_months:
            alerts.append({
                "level": "warning",
                "message": f"Runway {runway_months:.1f} months below warning threshold {thresholds.runway_warning_months}",
                "metric": "runway",
            })

    if balance < 0:
        alerts.append({
            "level": "critical",
            "message": f"Negative cash balance: {balance:,}",
            "metric": "balance",
        })

    return alerts
