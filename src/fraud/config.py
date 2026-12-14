"""Load project settings from YAML."""

import os
from pathlib import Path
from typing import Any

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CONFIG = PROJECT_ROOT / "config" / "config.yaml"
CONFIG_ENV_VAR = "FRAUD_CONFIG"


def load_config(path: str | Path | None = None) -> dict[str, Any]:
    """Read the project config.

    Uses ``path`` if given, else the file named by ``FRAUD_CONFIG``, else
    ``config/config.yaml`` in the repo.
    """
    config_path = Path(path or os.environ.get(CONFIG_ENV_VAR) or DEFAULT_CONFIG)
    if not config_path.is_file():
        raise FileNotFoundError(f"Config file not found: {config_path}")
    with config_path.open() as f:
        return yaml.safe_load(f) or {}


def resolve_path(path: str | Path) -> Path:
    """Return ``path`` as absolute, treating relative paths as relative to the repo root."""
    path = Path(path)
    return path if path.is_absolute() else PROJECT_ROOT / path
