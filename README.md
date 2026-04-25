<p align="center">
  <img src="https://raw.githubusercontent.com/izag8216/bizpulse/main/docs/bizpulse-header.svg" alt="bizpulse — Personal Business Health Dashboard" width="100%">
</p>

<p align="center">
  <a href="https://pypi.org/project/bizpulse/"><img src="https://img.shields.io/badge/pypi-v0.1.0-blue?style=flat-square" alt="PyPI version"></a>
  <a href="https://github.com/izag8216/bizpulse/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-green?style=flat-square" alt="License"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/python-3.9%2B-cyan?style=flat-square" alt="Python"></a>
</p>

---

**bizpulse** is a terminal-based business health dashboard for solopreneurs and freelancers. Track revenue, expenses, burn rate, cash flow forecasts, and per-project ROI — all in one local TUI.

> Never discover cash flow problems at month-end again.

## Features

- **TUI Dashboard** — Built with Rich. Revenue, expenses, burn rate, runway, forecasts at a glance
- **Transaction Recording** — Log revenue and expenses from the CLI with categories and projects
- **Burn Rate Tracking** — Auto-calculated from historical expense data
- **Cash Flow Forecast** — 6-month projection based on trends
- **Project ROI** — Per-project revenue vs expense breakdown
- **Alert Thresholds** — Configurable YAML warnings for burn rate, runway, cash balance
- **100% Local** — SQLite database, no accounts, no cloud, no tracking
- **Zero External APIs** — Everything runs offline

## Installation

```bash
pip install bizpulse
```

Or from source:

```bash
git clone https://github.com/izag8216/bizpulse.git
cd bizpulse
pip install -e .
```

## Quick Start

```bash
# Record your first transactions
bizpulse record revenue 300000 --project "Web制作A" --note "Initial payment"
bizpulse record expense 50000 --category software --note "Cursor Pro"
bizpulse record expense 15000 --category hosting --note "VPS"

# Add a project
bizpulse project add "Web制作A" --rate 5000

# Open the dashboard
bizpulse dashboard

# Quick health check
bizpulse health

# See cash flow forecast
bizpulse forecast --months 6
```

## Usage

```bash
# Show TUI dashboard
bizpulse dashboard                          # This month
bizpulse dashboard --period quarter         # This quarter
bizpulse dashboard --period year            # This year

# Record transactions
bizpulse record revenue 300000 --project "Web制作A" --note "Payment"
bizpulse record expense 50000 --category software --note "Cursor Pro"

# List transactions
bizpulse list                                # All
bizpulse list --type revenue                 # Revenue only
bizpulse list --start 2026-04-01 --end 2026-04-30  # Date range

# Projects
bizpulse project add "New Project" --rate 5000
bizpulse projects                            # List all active

# Health check
bizpulse health                              # Quick metrics + alerts

# Forecast
bizpulse forecast --months 12

# Delete a transaction
bizpulse delete 42
```

## Configuration

All data stored in `~/.bizpulse/`. Create `~/.bizpulse/config.yaml` to customize:

```yaml
thresholds:
  burn_rate_warning: 300000    # Monthly burn rate warning
  burn_rate_critical: 500000   # Monthly burn rate critical
  runway_warning_months: 6     # Runway warning threshold
  runway_critical_months: 3    # Runway critical threshold
  utilization_low_pct: 50.0    # Low utilization warning %

display:
  currency_symbol: "¥"
  date_format: "%Y-%m-%d"
```

Reset to defaults: `rm ~/.bizpulse/config.yaml`

## Dashboard Metrics

| Metric | Description |
|--------|-------------|
| **Revenue** | Total income for the period |
| **Expenses** | Total costs for the period |
| **Net Income** | Revenue minus expenses |
| **Cash Balance** | Cumulative net across all transactions |
| **Burn Rate** | Average monthly expense (trailing 3 months) |
| **Runway** | How many months cash balance covers burn rate |
| **Project ROI** | Revenue - expenses per project |
| **Forecast** | 6-month cash flow projection |

## Requirements

- Python 3.9+
- No external API dependencies
- Dependencies: `click`, `rich`, `pyyaml`

## License

MIT License. See [LICENSE](./LICENSE) for details.
