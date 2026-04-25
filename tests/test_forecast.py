"""Tests for bizpulse forecast module."""

from bizpulse.forecast import (
    forecast_cashflow,
    calculate_burn_rate,
    calculate_runway,
)
from bizpulse.models import AlertThresholds


def test_calculate_burn_rate():
    breakdown = [
        {"month": "2026-01", "revenue": 500000, "expense": 200000},
        {"month": "2026-02", "revenue": 600000, "expense": 250000},
        {"month": "2026-03", "revenue": 550000, "expense": 300000},
    ]
    burn = calculate_burn_rate(breakdown)
    assert burn == 250000


def test_calculate_burn_rate_empty():
    assert calculate_burn_rate([]) == 0


def test_calculate_burn_rate_single_month():
    breakdown = [{"month": "2026-01", "revenue": 500000, "expense": 200000}]
    burn = calculate_burn_rate(breakdown)
    assert burn == 200000


def test_calculate_runway():
    assert calculate_runway(500000, 250000) == 2.0
    assert calculate_runway(1000000, 100000) == 10.0
    assert calculate_runway(500000, 0) == float("inf")
    assert calculate_runway(0, 250000) == 0.0


def test_forecast_cashflow_empty():
    result = forecast_cashflow([], months_ahead=6)
    assert result == []


def test_forecast_cashflow_steady():
    breakdown = [
        {"month": "2026-01", "revenue": 500000, "expense": 200000},
        {"month": "2026-02", "revenue": 500000, "expense": 200000},
        {"month": "2026-03", "revenue": 500000, "expense": 200000},
    ]
    result = forecast_cashflow(breakdown, months_ahead=3)
    assert len(result) == 3

    for month_data in result:
        assert "month" in month_data
        assert "revenue_projected" in month_data
        assert "expense_projected" in month_data
        assert "net_projected" in month_data
        assert "balance" in month_data
        assert "status" in month_data


def test_forecast_cashflow_growing_revenue():
    breakdown = [
        {"month": "2026-01", "revenue": 100000, "expense": 50000},
        {"month": "2026-02", "revenue": 200000, "expense": 50000},
        {"month": "2026-03", "revenue": 400000, "expense": 50000},
    ]
    result = forecast_cashflow(breakdown, months_ahead=3)
    assert len(result) == 3
    assert result[0]["balance"] > 0


def test_forecast_cashflow_negative_balance_status():
    breakdown = [
        {"month": "2026-01", "revenue": 100000, "expense": 500000},
        {"month": "2026-02", "revenue": 100000, "expense": 500000},
    ]
    result = forecast_cashflow(breakdown, months_ahead=3)
    assert result[0]["status"] == "critical"


def test_forecast_single_month():
    breakdown = [
        {"month": "2026-01", "revenue": 500000, "expense": 200000},
    ]
    result = forecast_cashflow(breakdown, months_ahead=3)
    assert len(result) == 3
