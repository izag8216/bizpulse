"""Tests for bizpulse alert system."""

from bizpulse.alerts import check_alerts
from bizpulse.models import AlertThresholds


def test_no_alerts():
    alerts = check_alerts(
        burn_rate=100000,
        runway_months=12.0,
        balance=500000,
    )
    assert len(alerts) == 0


def test_burn_rate_warning():
    alerts = check_alerts(
        burn_rate=350000,
        runway_months=12.0,
        balance=1000000,
        thresholds=AlertThresholds(burn_rate_warning=300000),
    )
    assert len(alerts) == 1
    assert alerts[0]["level"] == "warning"
    assert alerts[0]["metric"] == "burn_rate"


def test_burn_rate_critical():
    alerts = check_alerts(
        burn_rate=600000,
        runway_months=12.0,
        balance=1000000,
        thresholds=AlertThresholds(burn_rate_critical=500000),
    )
    assert len(alerts) == 1
    assert alerts[0]["level"] == "critical"
    assert alerts[0]["metric"] == "burn_rate"


def test_runway_warning():
    alerts = check_alerts(
        burn_rate=100000,
        runway_months=4.0,
        balance=400000,
        thresholds=AlertThresholds(runway_warning_months=6),
    )
    assert len(alerts) == 1
    assert alerts[0]["level"] == "warning"
    assert alerts[0]["metric"] == "runway"


def test_runway_critical():
    alerts = check_alerts(
        burn_rate=100000,
        runway_months=2.0,
        balance=200000,
        thresholds=AlertThresholds(runway_critical_months=3),
    )
    assert len(alerts) == 1
    assert alerts[0]["level"] == "critical"
    assert alerts[0]["metric"] == "runway"


def test_negative_balance():
    alerts = check_alerts(
        burn_rate=100000,
        runway_months=12.0,
        balance=-50000,
    )
    assert len(alerts) == 1
    assert alerts[0]["level"] == "critical"
    assert alerts[0]["metric"] == "balance"


def test_multiple_alerts():
    alerts = check_alerts(
        burn_rate=600000,
        runway_months=2.0,
        balance=-100000,
        thresholds=AlertThresholds(
            burn_rate_critical=500000,
            runway_critical_months=3,
        ),
    )
    assert len(alerts) >= 2


def test_infinite_runway_no_alert():
    alerts = check_alerts(
        burn_rate=0,
        runway_months=float("inf"),
        balance=500000,
        thresholds=AlertThresholds(runway_warning_months=6),
    )
    if alerts:
        for a in alerts:
            assert a["metric"] != "runway"
