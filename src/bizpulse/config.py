"""YAML configuration handling for bizpulse."""

import os
import yaml
from typing import Optional

from .models import AlertThresholds

DEFAULT_CONFIG = {
    "thresholds": {
        "burn_rate_warning": 300000,
        "burn_rate_critical": 500000,
        "runway_warning_months": 6,
        "runway_critical_months": 3,
        "utilization_low_pct": 50.0,
    },
    "display": {
        "currency_symbol": "¥",
        "date_format": "%Y-%m-%d",
    },
}


def get_config_path() -> str:
    base = os.environ.get("BIZPULSE_HOME", os.path.join(os.path.expanduser("~"), ".bizpulse"))
    return os.path.join(base, "config.yaml")


def load_config() -> dict:
    path = get_config_path()
    if not os.path.exists(path):
        return DEFAULT_CONFIG.copy()
    with open(path, "r") as f:
        user_config = yaml.safe_load(f) or {}
    merged = DEFAULT_CONFIG.copy()
    if "thresholds" in user_config:
        merged["thresholds"].update(user_config["thresholds"])
    if "display" in user_config:
        merged["display"].update(user_config["display"])
    return merged


def save_config(config: dict) -> None:
    path = get_config_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        yaml.dump(config, f, default_flow_style=False, allow_unicode=True)


def get_thresholds() -> AlertThresholds:
    config = load_config()
    t = config["thresholds"]
    return AlertThresholds(
        burn_rate_warning=t["burn_rate_warning"],
        burn_rate_critical=t["burn_rate_critical"],
        runway_warning_months=t["runway_warning_months"],
        runway_critical_months=t["runway_critical_months"],
        utilization_low_pct=t["utilization_low_pct"],
    )
