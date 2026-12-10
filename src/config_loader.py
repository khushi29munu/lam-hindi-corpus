import json
from pathlib import Path


def load_config(config_path="config/config.json"):
    """Load pipeline settings from a JSON configuration file."""

    config_path = Path(config_path)

    with open(config_path, "r", encoding="utf-8") as file:
        config = json.load(file)

    return config
