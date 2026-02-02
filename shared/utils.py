"""Shared utilities for MCP servers."""

import json
from pathlib import Path
from typing import Any, Dict


def load_json_data(file_path: Path) -> Dict[str, Any]:
    """Load JSON data from file."""
    with open(file_path, 'r') as f:
        return json.load(f)


def save_json_data(file_path: Path, data: Dict[str, Any]) -> None:
    """Save data to JSON file."""
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, 'w') as f:
        json.dump(data, f, indent=2)
