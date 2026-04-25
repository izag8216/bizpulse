"""Data models for bizpulse."""

from dataclasses import dataclass, field
from datetime import date, datetime
from enum import Enum
from typing import Optional


class TransactionType(Enum):
    REVENUE = "revenue"
    EXPENSE = "expense"


@dataclass
class Transaction:
    id: Optional[int] = None
    type: TransactionType = TransactionType.EXPENSE
    amount: int = 0
    category: str = ""
    project: str = ""
    note: str = ""
    date: str = field(default_factory=lambda: date.today().isoformat())
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class Project:
    id: Optional[int] = None
    name: str = ""
    rate: Optional[int] = None
    status: str = "active"
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class DashboardMetrics:
    total_revenue: int = 0
    total_expenses: int = 0
    net_income: int = 0
    burn_rate_monthly: int = 0
    runway_months: float = 0.0
    utilization_pct: float = 0.0
    cash_balance: int = 0
    monthly_trend: list = field(default_factory=list)
    project_roi: list = field(default_factory=list)
    alerts: list = field(default_factory=list)


@dataclass
class AlertThresholds:
    burn_rate_warning: int = 300000
    burn_rate_critical: int = 500000
    runway_warning_months: int = 6
    runway_critical_months: int = 3
    utilization_low_pct: float = 50.0
