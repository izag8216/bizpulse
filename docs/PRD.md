# bizpulse PRD

## Overview

**bizpulse** is a terminal-based business health dashboard for solopreneurs. It aggregates revenue, expenses, and time data from a local SQLite database into a Rich TUI dashboard showing utilization rate, burn rate, cash flow forecast, and per-project ROI.

## Problem

Solopreneurs track revenue, expenses, and project hours across separate tools. There is no unified local dashboard to assess business health at a glance. Cash flow problems are often discovered too late.

## Solution

A Rich-powered TUI dashboard backed by SQLite. Enter transactions via CLI commands, then view health metrics in an interactive terminal dashboard.

## Target Users

- Freelancers and solo entrepreneurs
- Small business owners (1-5 people)
- Anyone managing multiple projects with variable income

## Core Features

| Feature | Priority | Description |
|---------|----------|-------------|
| Record revenue | P0 | `bizpulse record revenue <amount> --project <name>` |
| Record expense | P0 | `bizpulse record expense <amount> --category <name>` |
| Dashboard TUI | P0 | Interactive Rich dashboard: utilization, burn rate, forecast, ROI |
| Burn rate calc | P0 | Monthly expense average vs cash reserves |
| Cash flow forecast | P1 | 6-month projection based on historical data |
| Project ROI | P1 | Revenue - expenses per project |
| Alert thresholds | P1 | YAML-configurable warning levels |
| Data export | P2 | CSV/JSON export of reports |

## Architecture

```
bizpulse/
  src/bizpulse/
    __init__.py
    __main__.py          # Entry point
    cli.py               # Click CLI commands
    db.py                # SQLite database layer
    dashboard.py         # Rich TUI dashboard
    models.py            # Data models (dataclasses)
    forecast.py          # Cash flow forecasting
    alerts.py            # Threshold checking
    config.py            # YAML config handling
  tests/
    test_db.py
    test_models.py
    test_forecast.py
    test_cli.py
  pyproject.toml
  README.md
  README.ja.md
```

## Tech Stack

- **Python 3.9+** (stdlib-heavy, minimal deps)
- **Rich** for TUI dashboard rendering
- **Click** for CLI commands
- **SQLite3** (stdlib) for data storage
- **PyYAML** for config files

## Success Criteria

- [ ] CLI: record revenue, expense, projects
- [ ] TUI dashboard with live Rich rendering
- [ ] Utilization rate calculation
- [ ] Burn rate with month-over-month trend
- [ ] 6-month cash flow forecast
- [ ] Project ROI breakdown
- [ ] Configurable alert thresholds
- [ ] Test coverage >= 80%
- [ ] README with original SVG header (ECG + bar chart, dark blue)

## Project Type

TUI (Terminal User Interface)
